"""Shared Pandoc/Typst build pipeline and local resources."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit, urlunsplit


READER = "markdown-smart-raw_tex-raw_html-raw_attribute"
COMMON_FONTS = ("Noto Sans SC", "New Computer Modern Math", "DejaVu Sans Mono")


def tool_cache() -> Path | None:
    local = os.environ.get("LOCALAPPDATA")
    return Path(local) / "md2pdf-tools" if local else None


def executable(name: str) -> str:
    configured = os.environ.get(f"MD2PDF_{name.upper()}")
    if configured:
        return configured
    found = shutil.which(name)
    if found:
        return found
    cache = tool_cache()
    if name == "typst" and cache:
        previous = next((cache / "typst-0.14.2").rglob("typst.exe"), None)
        if previous:
            return str(previous)
    raise ValueError(f"找不到 {name}。请将其加入 PATH，或设置 MD2PDF_{name.upper()}。")


def tool_version(name: str) -> str:
    flag = "--version" if name == "pandoc" else "--version"
    return run([executable(name), flag]).splitlines()[0]


def run(command, *, stdin=None, reject_warnings=False, optional_fonts=()) -> str:
    result = subprocess.run(command, input=stdin, encoding="utf-8", errors="replace", capture_output=True)
    diagnostics = result.stderr.strip()
    if optional_fonts and diagnostics.startswith("warning: "):
        headers = re.findall(r"(?m)^(?:warning|error): .+$", diagnostics)
        expected = {f"warning: unknown font family: {font.casefold()}" for font in optional_fonts}
        if headers and set(headers) <= expected:
            diagnostics = ""
    if result.returncode or (reject_warnings and diagnostics):
        details = result.stderr.strip() or result.stdout.strip()
        raise ValueError(f"{Path(command[0]).name} 构建失败\n{details}")
    if diagnostics:
        print(diagnostics, file=sys.stderr)
    return result.stdout


def font_options(paths: list[Path]) -> list[str]:
    cache = tool_cache()
    configured = [Path(value) for value in os.environ.get("TYPST_FONT_PATHS", "").split(os.pathsep) if value]
    cached = [cache / "fonts"] if cache and (cache / "fonts").is_dir() else []
    locations = configured + cached + paths
    options = []
    for path in locations:
        if not path.is_dir():
            raise ValueError(f"字体目录不存在：{path}")
        options.extend(("--font-path", str(path.resolve())))
    return options


def rebase_link(target: str, source: Path, output: Path) -> str:
    parsed = urlsplit(target)
    path = Path(unquote(parsed.path))
    if parsed.scheme or parsed.netloc or not parsed.path or path.is_absolute():
        return target
    absolute = Path(os.path.abspath(source / path))
    try:
        relative = Path(os.path.relpath(absolute, output))
    except ValueError:  # Windows paths on different drives have no relative form.
        file_url = urlsplit(absolute.as_uri())
        scheme, authority, path_text = file_url.scheme, file_url.netloc, file_url.path
    else:
        scheme, authority, path_text = "", "", quote(relative.as_posix(), safe="/")
    if parsed.path.endswith("/") and not path_text.endswith("/"):
        path_text += "/"
    return urlunsplit((scheme, authority, path_text, parsed.query, parsed.fragment))


def prepare_resources(node, source: Path, output: Path, media: Path, staged: dict[Path, str]) -> None:
    if isinstance(node, dict):
        if node.get("t") == "Image":
            target = node["c"][2]
            original = target[0]
            path = Path(unquote(original))
            if not path.is_absolute():
                parsed = urlsplit(original)
                if parsed.scheme or parsed.netloc:
                    raise ValueError(f"图片须是本地文件：{original}")
                path = source / unquote(parsed.path)
            path = path.resolve()
            if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}:
                raise ValueError(f"图片格式未受支持：{original}")
            if not path.is_file():
                raise ValueError(f"找不到图片：{original}（相对于 {source}）")
            if path not in staged:
                name = f"image-{len(staged) + 1:04}{path.suffix.lower()}"
                shutil.copyfile(path, media / name)
                staged[path] = f"media/{name}"
            target[0] = staged[path]
        elif node.get("t") == "Link":
            target = node["c"][2]
            target[0] = rebase_link(target[0], source, output)
        for item in node.values():
            prepare_resources(item, source, output, media, staged)
    elif isinstance(node, list):
        for item in node:
            prepare_resources(item, source, output, media, staged)


def _meta_text(node) -> str | None:
    if not isinstance(node, dict):
        return None
    tag = node.get("t")
    if tag == "MetaString":
        return node.get("c", "")
    if tag == "MetaInlines":
        parts = []
        for item in node.get("c", []):
            it = item.get("t")
            if it == "Str":
                parts.append(item.get("c", ""))
            elif it == "Space":
                parts.append(" ")
        return "".join(parts)
    return None


def _check_bib_duplicates(path: Path) -> None:
    if path.suffix.lower() not in {".bib", ".bibtex"}:
        return
    text = path.read_text(encoding="utf-8")
    seen: dict[str, str] = {}
    for match in re.finditer(r"(?m)^\s*@([A-Za-z]+)\s*[\{\(]\s*([^,\s\}\)]+)\s*,", text):
        entry_type = match.group(1).lower()
        if entry_type in {"comment", "preamble", "string"}:
            continue
        key = match.group(2)
        lowered = key.lower()
        if lowered in seen:
            raise ValueError(f"参考文献文件 {path.name} 存在重复文献键：{key}")
        seen[lowered] = key


def prepare_bibliography(document: dict, source: Path, work: Path) -> None:
    meta = document.get("meta")
    if not isinstance(meta, dict):
        return
    if "bibliography" not in meta and "csl" not in meta:
        return
    bib_dir = work / "bib"
    staged_bibs: dict[Path, str] = {}

    if "bibliography" in meta:
        node = meta["bibliography"]
        items = node.get("c", []) if isinstance(node, dict) and node.get("t") == "MetaList" else [node]
        rewritten = []
        for entry in items:
            raw_val = _meta_text(entry)
            if raw_val is None or not raw_val.strip():
                raise ValueError("bibliography 配置须为有效的本地文献文件路径。")
            raw_val = raw_val.strip()
            path = Path(unquote(raw_val))
            if not path.is_absolute():
                path = source / path
            path = path.resolve()
            if path.suffix.lower() not in {".bib", ".bibtex", ".yml", ".yaml"}:
                raise ValueError(f"参考文献格式未受支持：{raw_val}")
            if not path.is_file():
                raise ValueError(f"找不到参考文献文件：{raw_val}（相对于 {source}）")
            _check_bib_duplicates(path)
            if path not in staged_bibs:
                bib_dir.mkdir(exist_ok=True)
                name = f"refs-{len(staged_bibs) + 1:04}{path.suffix.lower()}"
                shutil.copyfile(path, bib_dir / name)
                staged_bibs[path] = f"bib/{name}"
            rewritten.append({"t": "MetaString", "c": staged_bibs[path]})
        if isinstance(node, dict) and node.get("t") == "MetaList":
            meta["bibliography"] = {"t": "MetaList", "c": rewritten}
        else:
            meta["bibliography"] = rewritten[0]

    if "csl" in meta:
        raw_csl = _meta_text(meta["csl"])
        if raw_csl is None or not raw_csl.strip():
            raise ValueError("csl 配置须为有效的样式名称或本地 .csl 文件路径。")
        raw_csl = raw_csl.strip()
        looks_like_path = raw_csl.lower().endswith(".csl") or "/" in raw_csl or "\\" in raw_csl
        candidate = Path(unquote(raw_csl))
        if not candidate.is_absolute():
            candidate = source / candidate
        if looks_like_path or candidate.is_file():
            resolved = candidate.resolve()
            if not resolved.is_file():
                raise ValueError(f"找不到 CSL 样式文件：{raw_csl}（相对于 {source}）")
            bib_dir.mkdir(exist_ok=True)
            shutil.copyfile(resolved, bib_dir / "style.csl")
            meta["csl"] = {"t": "MetaString", "c": "bib/style.csl"}


def convert(source: Path, output: Path, *, template: Path, stylesheets: tuple[Path, ...], filters: tuple[Path, ...],
            inputs: dict[str, str], roles: tuple[str, ...], font_paths: list[Path]) -> None:
    source = source.resolve(strict=True)
    output = output.resolve()
    if output.suffix.lower() != ".pdf":
        raise ValueError("输出路径须使用 .pdf 扩展名。")
    if source == output or (output.exists() and source.samefile(output)):
        raise ValueError("输入与输出不能指向同一个文件。")
    pandoc, typst = executable("pandoc"), executable("typst")
    fonts = font_options(font_paths)
    available = set(run([typst, "fonts", *fonts]).splitlines())
    missing = set(COMMON_FONTS + roles) - available
    if missing:
        raise ValueError(f"缺少字体：{'、'.join(sorted(missing))}。请安装字体或传入 --font-path。")

    document = json.loads(run([pandoc, "--from", READER, "--to=json", "--fail-if-warnings",
                               str(source)]))
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".md2pdf-", dir=output.parent, ignore_cleanup_errors=True) as temp:
        work = Path(temp)
        media = work / "media"
        media.mkdir()
        prepare_resources(document, source.parent, output.parent, media, {})
        prepare_bibliography(document, source.parent, work)
        for stylesheet in stylesheets:
            shutil.copyfile(stylesheet, work / stylesheet.name)
        entry = work / "document.typ"
        run([pandoc, "--from=json", "--to=typst", "--standalone", "--wrap=none",
             "--fail-if-warnings", *(f"--lua-filter={item}" for item in filters),
             f"--template={template}", f"--output={entry}"],
            stdin=json.dumps(document, ensure_ascii=False))
        rendered = work / "document.pdf"
        optional_fonts = ("FangSong", "Source Han Serif SC") if template.name == "editorial-entry.typ" else ()
        run([typst, "compile", "--root", str(work), "--creation-timestamp", "0", *fonts,
             *(argument for key, value in inputs.items() for argument in ("--input", f"{key}={value}")), str(entry), str(rendered)],
            reject_warnings=True, optional_fonts=optional_fonts)
        rendered.replace(output)
