"""Public request/result/error contracts and conversion orchestration."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import engine
from .pdf_quality import inspect as inspect_pdf_quality
from .registry import COMMON_FONT_ROLES, PROFILES, Profile, resolve


@dataclass(frozen=True)
class ConversionRequest:
    source: str | Path
    output: str | Path | None = None
    profile: str | None = None
    layout: str | None = None
    paper: str = "tinted"
    sidenotes: str = "right"
    font_paths: tuple[str | Path, ...] = ()
    semantic_mode: str = "preserve"


@dataclass(frozen=True)
class ConversionResult:
    output: str
    profile: str
    layout: str
    pages: int
    sha256: str
    input_bytes: int
    warnings: tuple[str, ...] = ()
    quality: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class ConversionError(Exception):
    def __init__(self, code: str, message: str, *, detail: str = "", hint: str = "") -> None:
        super().__init__(message)
        self.code, self.message, self.detail, self.hint = code, message, detail, hint

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "detail": self.detail, "hint": self.hint}


def _classify_error(exc: Exception) -> ConversionError:
    text = str(exc)
    if text.startswith("PROFILE_UNKNOWN:"):
        return ConversionError("PROFILE_UNKNOWN", text.split(": ", 1)[1], hint="Run 'mdpub profiles'.")
    if text.startswith("LAYOUT_UNSUPPORTED:"):
        return ConversionError("LAYOUT_UNSUPPORTED", text.split(": ", 1)[1], hint="Choose a listed layout for this profile.")
    lowered = text.lower()
    if "找不到 pandoc" in lowered or "找不到 typst" in lowered:
        return ConversionError("TOOL_MISSING", text, hint="Run 'mdpub doctor --format json'.")
    if "缺少字体" in text:
        return ConversionError("FONT_MISSING", text, hint="Install the listed font or pass --font-path.")
    if "找不到图片" in text or "图片须是本地文件" in text:
        return ConversionError("RESOURCE_MISSING", text)
    if "参考文献" in text or "bibliography" in lowered or "csl" in lowered:
        return ConversionError("BIBLIOGRAPHY_INVALID", text)
    if "pandoc" in lowered:
        return ConversionError("PANDOC_FAILED", "Pandoc could not process the Markdown input.", detail=text)
    if "typst" in lowered:
        return ConversionError("TYPST_FAILED", "Typst could not compile the selected profile.", detail=text)
    return ConversionError("INPUT_INVALID", text)


def _font_options(profile: Profile, requested: tuple[str | Path, ...]) -> list[Path]:
    return [*profile.bundled_font_dirs, *(Path(p).expanduser() for p in requested)]


def _check_tools() -> None:
    try:
        pandoc = engine.tool_version("pandoc")
        typst = engine.tool_version("typst")
    except (OSError, ValueError) as exc:
        raise ConversionError("TOOL_MISSING", str(exc), hint="Run 'mdpub doctor --format json'.") from exc
    if not ("pandoc 3.8" in pandoc or "pandoc 3.9" in pandoc) or "typst 0.14.2" not in typst:
        raise ConversionError("TOOL_VERSION_UNSUPPORTED", "Installed Pandoc or Typst version is outside the M5.1 support matrix.",
                              detail=f"Pandoc: {pandoc}; Typst: {typst}", hint="See 'mdpub doctor --format json'.")
    missing = [name for name in ("pdftotext", "pdffonts") if not shutil.which(name)]
    if missing:
        raise ConversionError("TOOL_MISSING", "PDF quality checks require Poppler.", detail=", ".join(missing),
                              hint="Install Poppler and add its bin directory to PATH.")


def convert(request: ConversionRequest) -> ConversionResult:
    source = Path(request.source).expanduser()
    try:
        source = source.resolve(strict=True)
        source_text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ConversionError("INPUT_INVALID", f"Input must be a readable UTF-8 Markdown file: {source}", detail=str(exc)) from exc
    if not source.is_file():
        raise ConversionError("INPUT_INVALID", f"Input is not a file: {source}")
    if request.semantic_mode != "preserve":
        raise ConversionError("SEMANTIC_MODE_UNSUPPORTED", "The engine supports semantic_mode='preserve' only.")
    requested_profile, requested_layout = request.profile, request.layout
    if source_text.startswith("---") and (requested_profile is None or requested_layout is None):
        source_analysis = analyze_markdown(source)
        requested_profile = requested_profile or source_analysis["requested_profile"]
        requested_layout = requested_layout or source_analysis["requested_layout"]
    try:
        profile, layout = resolve(requested_profile, requested_layout)
    except ValueError as exc:
        raise _classify_error(exc) from exc
    if request.paper not in ("white", "tinted") or request.sidenotes not in ("right", "outer"):
        raise ConversionError("INPUT_INVALID", "paper or sidenotes option is invalid.")
    if request.sidenotes != "right" and (profile.id, layout) != ("academic-notes", "annotated"):
        raise ConversionError("LAYOUT_UNSUPPORTED", "outer sidenotes require academic-notes/annotated.")
    _check_tools()
    output = Path(request.output).expanduser() if request.output else source.with_suffix(".pdf")
    output = output.resolve()
    if output.suffix.lower() != ".pdf" or output == source:
        raise ConversionError("INPUT_INVALID", "Output must be a distinct .pdf path.")
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        descriptor, staging_name = tempfile.mkstemp(prefix=f".{output.stem}-", suffix=".pdf", dir=output.parent)
        os.close(descriptor)
    except OSError as exc:
        raise ConversionError("OUTPUT_WRITE_FAILED", f"Cannot create output file: {output}", detail=str(exc)) from exc
    staging = Path(staging_name)
    try:
        engine.convert(
            source, staging, template=profile.template, stylesheets=profile.stylesheets,
            filters=profile.filters,
            inputs={"layout": layout, "paper": request.paper, "sidenotes": request.sidenotes},
            roles=profile.font_roles, font_paths=_font_options(profile, request.font_paths),
        )
    except Exception as exc:
        staging.unlink(missing_ok=True)
        if isinstance(exc, ConversionError):
            raise
        if isinstance(exc, OSError):
            raise ConversionError("OUTPUT_WRITE_FAILED", f"Could not finalize output: {output}", detail=str(exc)) from exc
        if isinstance(exc, ValueError):
            raise _classify_error(exc) from exc
        raise ConversionError("BUILD_FAILED", "The document could not be built.", detail=repr(exc)) from exc
    try:
        quality = inspect_pdf_quality(staging)
    except Exception as exc:
        staging.unlink(missing_ok=True)
        raise ConversionError("PDF_CHECK_FAILED", "The rendered PDF failed quality checks.", detail=str(exc)) from exc
    try:
        os.replace(staging, output)
    except OSError as exc:
        staging.unlink(missing_ok=True)
        raise ConversionError("OUTPUT_WRITE_FAILED", f"Could not finalize output: {output}", detail=str(exc)) from exc
    return ConversionResult(str(output), profile.id, layout, quality["pages"], quality["sha256"],
                            len(source_text.encode("utf-8")), (), quality)


def _plain(node) -> str:
    if isinstance(node, dict):
        tag = node.get("t")
        if tag == "Str": return str(node.get("c", ""))
        if tag in ("Space", "SoftBreak", "LineBreak"): return " "
        return _plain(node.get("c", ""))
    if isinstance(node, list): return "".join(_plain(item) for item in node)
    if isinstance(node, (str, int, float)): return str(node)
    return ""


def _meta_scalar(value) -> str | None:
    return _plain(value.get("c")) if isinstance(value, dict) and value.get("t") in ("MetaString", "MetaInlines") else None


def analyze_markdown(source: str | Path) -> dict:
    path = Path(source).expanduser().resolve(strict=True)
    try:
        text = path.read_text(encoding="utf-8")
        ast = json.loads(engine.run([engine.executable("pandoc"), "--from", engine.READER, "--to=json", str(path)]))
    except (OSError, UnicodeError) as exc:
        raise ConversionError("INPUT_INVALID", f"Input must be readable UTF-8 Markdown: {path}", detail=str(exc)) from exc
    except Exception as exc:
        raise _classify_error(exc) from exc
    counts = {key: 0 for key in ("Header", "CodeBlock", "Table", "Figure", "Math", "Link", "Cite")}
    headers = []
    def walk(value):
        if isinstance(value, dict):
            tag = value.get("t")
            if tag in counts: counts[tag] += 1
            if tag == "Header": headers.append({"level": value["c"][0], "text": _plain(value["c"][2])})
            for child in value.values(): walk(child)
        elif isinstance(value, list):
            for child in value: walk(child)
    walk(ast.get("blocks", []))
    metadata = ast.get("meta", {})
    return {"schema_version": "1", "kind": "markdown-analysis", "source": str(path),
            "bytes": len(text.encode("utf-8")), "lines": text.count("\n") + 1,
            "metadata_keys": sorted(metadata),
            "requested_profile": _meta_scalar(metadata.get("document-type") or metadata.get("profile")),
            "requested_layout": _meta_scalar(metadata.get("layout")),
            "headers": headers, "structure": counts,
            "semantic_enhancement": "reserved; not implemented in M5.1"}


def check_pdf(path: str | Path) -> dict:
    try:
        return {"schema_version": "1", "kind": "pdf-check", **inspect_pdf_quality(Path(path).expanduser().resolve(strict=True))}
    except Exception as exc:
        raise ConversionError("PDF_CHECK_FAILED", f"Could not inspect PDF: {path}", detail=str(exc)) from exc


def doctor(profile: str | None = None, layout: str | None = None) -> dict:
    selected = None
    selected_layout = None
    if profile or layout:
        try:
            selected, selected_layout = resolve(profile, layout)
        except ValueError as exc:
            raise _classify_error(exc) from exc
    tools = []
    for name, required in (("pandoc", ">=3.8,<4"), ("typst", "0.14.2")):
        try:
            version = engine.tool_version(name)
            supported = (("pandoc 3.8" in version or "pandoc 3.9" in version) if name == "pandoc"
                         else "0.14.2" in version)
            tools.append({"id": name, "status": "ok" if supported else "unsupported", "version": version,
                          "required": required})
        except Exception as exc:
            tools.append({"id": name, "status": "missing", "detail": str(exc), "required": required})
    targets = [selected] if selected else list(PROFILES.values())
    fonts = []
    try:
        typst = engine.executable("typst")
        for item in targets:
            required = sorted(set(COMMON_FONT_ROLES + item.font_roles))
            args = engine.font_options(_font_options(item, ()))
            available = set(engine.run([typst, "fonts", *args]).splitlines())
            missing = sorted(set(required) - available)
            fonts.append({"profile": item.id, "layout": selected_layout if item == selected else None,
                          "status": "ok" if not missing else "missing", "required": required, "missing": missing})
    except Exception as exc:
        fonts.append({"status": "error", "detail": str(exc)})
    poppler = []
    for name in ("pdftotext", "pdffonts"):
        path = shutil.which(name)
        poppler.append({"id": name, "status": "ok" if path else "missing", "path": path})
    return {"schema_version": "1", "kind": "doctor", "platform": os.name,
            "support_status": "supported" if os.name == "nt" else "experimental",
            "tools": tools + poppler, "fonts": fonts}


def list_profiles() -> dict:
    return {"schema_version": "1", "kind": "profiles", "default_profile": "academic-notes",
            "profiles": [{"id": p.id, "layouts": list(p.layouts), "default_layout": p.default_layout,
                          "font_roles": list(p.font_roles)} for p in PROFILES.values()]}
