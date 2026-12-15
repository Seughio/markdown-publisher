"""Run the installed engine on all ten Gallery manuscripts from a detached project."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def mdpub(executable, project, *arguments):
    result = subprocess.run([str(executable), *arguments, "--format", "json"], cwd=project,
                            capture_output=True, encoding="utf-8", timeout=180)
    if result.returncode:
        raise RuntimeError(f"mdpub {arguments[0]} failed ({result.returncode}): {result.stdout}\n{result.stderr}")
    return json.loads(result.stdout)


def check(executable, samples, project):
    project.mkdir(parents=True, exist_ok=True)
    cases = json.loads((samples / "samples.json").read_text(encoding="utf-8"))["cases"]
    profiles = mdpub(executable, project, "profiles")["profiles"]
    installed = {(profile["id"], layout) for profile in profiles for layout in profile["layouts"]}
    requested = {(case["profile"], case["layout"]) for case in cases}
    if len(cases) != 10 or requested != installed or len(installed) != 10:
        raise ValueError("Gallery does not cover ten distinct installed layouts")
    doctor = mdpub(executable, project, "doctor")
    records = []
    for case in cases:
        name, profile, layout = (case[key] for key in ("name", "profile", "layout"))
        source = project / f"{name}.md"
        source.write_bytes((samples / case["source"]).read_bytes())
        pdf = project / f"{name}.pdf"
        rendered = mdpub(executable, project, "convert", str(source), "--profile", profile, "--layout", layout,
                         "-o", str(pdf))
        quality = mdpub(executable, project, "check", str(pdf))
        if (rendered["profile"], rendered["layout"]) != (profile, layout):
            raise ValueError(f"Unexpected rendered profile or layout: {name}")
        if digest(source) != case["source_sha256"] or quality["text_free_pages"] or quality["pages"] < 1:
            raise ValueError(f"Input integrity or PDF quality failed: {name}")
        records.append({"name": name, "profile": profile, "layout": layout, "pages": quality["pages"],
                        "pdf_sha256": digest(pdf), "source_sha256": digest(source)})
    return {"tools": [{k: v for k, v in tool.items() if k != "path"} for tool in doctor["tools"]],
            "cases": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mdpub", type=Path, required=True)
    parser.add_argument("--samples", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.mdpub.resolve(strict=True), args.samples.resolve(strict=True), args.project.resolve()),
                     indent=2, ensure_ascii=False))
