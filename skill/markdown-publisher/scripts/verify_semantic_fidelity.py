#!/usr/bin/env python3
"""Check that an authorized semantic Markdown draft preserves source content."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


READER = "markdown-smart-raw_tex-raw_html-raw_attribute"
ATTR_INDEX = {
    "Div": 0, "Span": 0, "Code": 0, "CodeBlock": 0, "Link": 0,
    "Image": 0, "Figure": 0, "Table": 0, "Header": 1,
}
META_STYLE_KEYS = {"document-type", "profile", "layout"}
PROFILE_LAYOUTS = {
    "academic-notes": {"textbook", "annotated", "review"},
    "technical-report": {"engineering-review", "technical-publication"},
    "editorial-essay": {"literary"},
    "consulting-report": {"executive-analysis"},
    "developer-docs": {"field-guide"},
    "research-paper": {"journal", "review"},
}
VISIBLE_METADATA_KEYS = {
    "title", "subtitle", "title-en", "abstract", "abstract-en", "keywords", "keywords-en",
    "author", "authors", "affiliations", "organization", "report-category", "report-id",
    "date", "doi", "article-type", "essay-type", "document-kind", "scope", "citation",
}

ALLOWED_DIV_CLASSES = {
    "academic-notes": {
        ("example",), ("definition",), ("warning",), ("answer",), ("step",),
        ("note",), ("chapter-nav",), ("cards",), ("card",), ("keep",),
        ("table-caption",), ("wide",), ("equation",),
    },
    "technical-report": {
        ("figure",), ("technical-table",), ("equation",), ("measured",),
        ("specification",), ("illustrative",), ("pending",), ("source",),
        ("keep",), ("opener",), ("note",), ("lead",), ("clause",), ("prose",),
        ("analysis",), ("strip",), ("ledger",), ("metric",), ("pair",),
        ("inset-pair",), ("column",), ("columns",), ("wide",),
    },
    "editorial-essay": set(),
    "consulting-report": {
        ("decision",), ("finding",), ("exhibit-note",), ("exhibit",),
        ("kpis",), ("insights",), ("card",),
    },
    "developer-docs": {
        ("note",), ("info",), ("tip",), ("caution",), ("attention",),
        ("warning",), ("danger",),
    },
    "research-paper": {
        ("equation",), ("figure",), ("figure", "wide"), ("figure-note",),
        ("research-table",), ("research-table", "wide"),
        ("matrix",), ("comparison-matrix",), ("source",), ("table-note",),
        ("theorem",), ("lemma",), ("proposition",), ("corollary",),
        ("definition",), ("remark",), ("example",), ("proof",),
        ("appendix",), ("declarations",), ("note",), ("wide",),
        ("key-points",), ("highlights",), ("topic-box",), ("box",),
        ("synthesis",), ("future-issues",), ("summary-points",),
        ("sidenote",), ("margin-note",), ("term-note",), ("glossary",),
        ("key-papers",), ("engineering-note",),
    },
}

DIV_ATTRIBUTES = {
    "example": {"label", "title"}, "definition": {"label", "title"},
    "warning": {"label", "title"}, "answer": {"label", "title"},
    "step": {"label", "title"}, "note": {"label", "title"},
    "chapter-nav": set(), "cards": set(), "card": {"label"},
    "keep": set(), "table-caption": set(), "wide": set(),
    "equation": {"number", "wide"},
    "figure": {"number", "columns", "stripe", "continued", "status", "mono-columns",
               "emphasis-columns", "numeric-columns", "profile", "width", "placement",
               "caption-en", "span", "wide"},
    "technical-table": {"number", "columns", "stripe", "continued", "status", "mono-columns",
                        "emphasis-columns", "numeric-columns", "profile", "title"},
    "measured": {"label"}, "specification": {"label"}, "illustrative": {"label"},
    "pending": {"label"}, "source": set(), "lead": set(), "clause": {"code", "ref"},
    "prose": {"code", "sticky", "summary"}, "analysis": set(), "strip": {"label"},
    "ledger": set(), "metric": {"value", "ref", "status"}, "pair": set(),
    "inset-pair": set(), "column": set(), "columns": set(), "opener": set(),
    "decision": set(), "finding": set(), "exhibit-note": set(), "exhibit": set(),
    "kpis": set(), "insights": set(), "info": {"title"}, "tip": {"title"},
    "caution": {"title"}, "attention": {"title"}, "danger": {"title"},
    "research-table": {"number", "columns", "continued", "mono-columns", "emphasis-columns",
                       "numeric-columns", "profile", "wide", "span", "title", "caption-en"},
    "figure-note": set(),
    "matrix": {"number", "columns", "continued", "mono-columns", "emphasis-columns",
               "numeric-columns", "profile", "wide", "span", "title", "caption-en"},
    "comparison-matrix": {"number", "columns", "continued", "mono-columns", "emphasis-columns",
                          "numeric-columns", "profile", "wide", "span", "title", "caption-en"},
    "theorem": {"number", "title"}, "lemma": {"number", "title"},
    "proposition": {"number", "title"}, "corollary": {"number", "title"},
    "remark": {"number", "title"}, "proof": {"title"}, "appendix": {"wide"},
    "declarations": {"title"}, "key-points": {"title"}, "highlights": {"title"},
    "topic-box": {"label", "title", "wide"}, "box": {"label", "title", "wide"},
    "synthesis": {"label", "title", "wide"},
    "future-issues": {"title", "wide"}, "summary-points": {"title", "wide"},
    "sidenote": {"label", "title", "kind"}, "margin-note": {"label", "title", "kind"},
    "term-note": {"label", "title", "kind"}, "glossary": {"label", "title", "kind"},
    "key-papers": {"label", "title", "kind"}, "engineering-note": {"label", "title", "kind"},
}

NODE_CLASSES = {
    ("technical-report", "Header"): {"chapter"},
    ("research-paper", "CodeBlock"): {"wide", "numbers", "numberLines"},
}
NODE_ATTRIBUTES = {
    ("technical-report", "Header"): {"code", "aux", "deck"},
    ("research-paper", "CodeBlock"): {"wide", "numbers", "title"},
    ("developer-docs", "CodeBlock"): {"title", "kind", "numbers", "header"},
    ("developer-docs", "Table"): {"table-kind", "columns", "continued", "numeric-columns",
                                    "mono-columns", "emphasis-columns"},
    ("technical-report", "Table"): {"number", "columns", "stripe", "continued", "status",
                                     "mono-columns", "emphasis-columns", "numeric-columns", "profile"},
    ("technical-report", "Figure"): {"number", "status", "columns", "stripe", "continued"},
}


class FidelityError(Exception):
    def __init__(self, code: str, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.code, self.message, self.detail = code, message, detail

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message, "detail": self.detail}


@dataclass(frozen=True)
class TransparentBlocks:
    blocks: list[Any]


def pandoc_executable() -> str:
    configured = os.environ.get("MD2PDF_PANDOC")
    found = configured or shutil.which("pandoc")
    if not found:
        raise FidelityError("TOOL_MISSING", "Pandoc was not found. Run the Skill launcher doctor command.")
    return found


def run(command: list[str]) -> str:
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as exc:
        raise FidelityError("TOOL_MISSING", f"Required executable '{command[0]}' was not found.") from exc
    if result.returncode:
        raise FidelityError("PANDOC_FAILED", "Pandoc could not parse one of the Markdown files.",
                            result.stderr.strip() or result.stdout.strip())
    return result.stdout


def parse_markdown(path: Path) -> dict[str, Any]:
    try:
        path = path.resolve(strict=True)
        path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise FidelityError("INPUT_INVALID", f"Markdown must be a readable UTF-8 file: {path}", str(exc)) from exc
    raw = run([pandoc_executable(), "--from", READER, "--to=json", str(path)])
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FidelityError("PANDOC_FAILED", "Pandoc returned invalid JSON AST.", str(exc)) from exc


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def attr_of(node: dict[str, Any]) -> tuple[str, list[str], dict[str, str]] | None:
    tag, content = node.get("t"), node.get("c")
    index = ATTR_INDEX.get(tag)
    if index is None or not isinstance(content, list) or len(content) <= index:
        return None
    attr = content[index]
    if not isinstance(attr, list) or len(attr) != 3:
        return None
    identifier = str(attr[0])
    classes = [str(item) for item in attr[1]]
    attributes = {str(key): str(value) for key, value in attr[2]}
    return identifier, classes, attributes


def without_attr(node: dict[str, Any]) -> dict[str, Any]:
    tag, content = node.get("t"), node.get("c")
    index = ATTR_INDEX.get(tag)
    if index is None or not isinstance(content, list) or len(content) <= index:
        return {"t": tag, "c": content}
    trimmed = list(content)
    trimmed.pop(index)
    return {"t": tag, "c": trimmed}


def normalize(value: Any, wrappers: dict[str, dict[str, Any]] | None = None) -> Any:
    wrappers = wrappers or {}
    if isinstance(value, dict) and "t" in value:
        if value["t"] == "Div":
            attr = attr_of(value)
            if attr:
                identifier, classes, attributes = attr
                approved = wrappers.get(identifier)
                if approved and tuple(classes) == approved["classes"] and attributes == approved["attributes"]:
                    return TransparentBlocks(normalize(value["c"][1], wrappers))
        trimmed = without_attr(value)
        return {"t": trimmed["t"], "c": normalize(trimmed.get("c"), wrappers)}
    if isinstance(value, list):
        normalized = []
        for item in value:
            result = normalize(item, wrappers)
            if isinstance(result, TransparentBlocks):
                normalized.extend(result.blocks)
            else:
                normalized.append(result)
        return normalized
    if isinstance(value, dict):
        return {key: normalize(item, wrappers) for key, item in sorted(value.items())}
    return value


def canonical(value: Any) -> Any:
    result = normalize(value)
    if isinstance(result, TransparentBlocks):
        return result.blocks
    return result


def fingerprint(value: Any) -> str:
    encoded = json.dumps(canonical(value), ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def walk_nodes(value: Any):
    if isinstance(value, dict):
        if value.get("t") in ATTR_INDEX and attr_of(value):
            yield value
        for child in value.values():
            yield from walk_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_nodes(child)


def inventory(ast: dict[str, Any]) -> list[dict[str, Any]]:
    occurrences: collections.Counter[tuple[str, str]] = collections.Counter()
    records = []
    for node in walk_nodes(ast.get("blocks", [])):
        attr = attr_of(node)
        if not attr:
            continue
        identifier, classes, attributes = attr
        digest = fingerprint(node)
        key = (node["t"], digest)
        occurrences[key] += 1
        records.append({"type": node["t"], "id": identifier, "classes": classes,
                        "attributes": attributes, "fingerprint": digest,
                        "occurrence": occurrences[key]})
    return records


def _selector(entry: dict[str, Any]) -> tuple[str, str, int]:
    selector = entry.get("selector", {})
    try:
        return str(selector["type"]), str(selector["fingerprint"]), int(selector["occurrence"])
    except (KeyError, TypeError, ValueError) as exc:
        raise FidelityError("ALLOWLIST_INVALID", "Each node update needs type, fingerprint, and occurrence.") from exc


def _node_map(nodes: list[dict[str, Any]], excluded_div_ids: set[str] | None = None) -> dict[tuple[str, str, int], dict[str, Any]]:
    result = {}
    occurrences: collections.Counter[tuple[str, str]] = collections.Counter()
    for node in nodes:
        attr = attr_of(node)
        if node.get("t") == "Div" and attr and attr[0] in (excluded_div_ids or set()):
            continue
        digest = fingerprint(node)
        key = (node["t"], digest)
        occurrences[key] += 1
        result[(node["t"], digest, occurrences[key])] = {
            "id": attr[0], "classes": attr[1], "attributes": attr[2], "node": node,
        }
    return result


def _check_metadata(source: dict[str, Any], draft: dict[str, Any], manifest: dict[str, Any]) -> list[str]:
    before, after = source.get("meta", {}), draft.get("meta", {})
    additions = manifest.get("metadata_additions", {})
    if not isinstance(additions, dict):
        raise FidelityError("ALLOWLIST_INVALID", "metadata_additions must be an object.")
    unexpected = set(after) - set(before) - set(additions)
    removed = set(before) - set(after)
    modified = [key for key in before.keys() & after.keys() if before[key] != after[key]]
    if unexpected or removed or modified:
        raise FidelityError("METADATA_CHANGED", "Existing metadata must remain unchanged.",
                            json.dumps({"unexpected": sorted(unexpected), "removed": sorted(removed),
                                        "modified": sorted(modified)}, ensure_ascii=False))
    if set(additions) - META_STYLE_KEYS:
        raise FidelityError("METADATA_NOT_PRESENTATIONAL", "Only document-type, profile, and layout metadata may be added in semantic mode.")
    if any(not isinstance(value, str) for value in additions.values()):
        raise FidelityError("ALLOWLIST_INVALID", "Metadata additions must map keys to scalar strings.")

    actual_additions = {key: _metadata_scalar(after.get(key)) for key in additions}
    if actual_additions != additions:
        raise FidelityError("METADATA_ALLOWLIST_MISMATCH", "Draft metadata additions differ from the approved manifest.",
                            json.dumps({"actual": actual_additions, "allowed": additions}, ensure_ascii=False))
    values = additions
    profile = values.get("document-type") or values.get("profile") or manifest.get("profile")
    layout = values.get("layout")
    if values.get("document-type") and values.get("profile") and values["document-type"] != values["profile"]:
        raise FidelityError("METADATA_CONFLICT", "document-type and profile metadata conflict.")
    if profile and profile not in PROFILE_LAYOUTS:
        raise FidelityError("PROFILE_UNKNOWN", f"Unknown metadata profile '{profile}'.")
    if layout and layout not in PROFILE_LAYOUTS.get(profile or "academic-notes", set()):
        raise FidelityError("LAYOUT_UNSUPPORTED", f"Layout '{layout}' is not valid for '{profile or 'academic-notes'}'.")
    return [profile, layout]


def _metadata_scalar(value: Any) -> str | None:
    """Return a plain Pandoc metadata scalar, rejecting structures and inline markup."""
    if not isinstance(value, dict):
        return None
    if value.get("t") == "MetaString" and isinstance(value.get("c"), str):
        return value["c"]
    if value.get("t") == "MetaInlines":
        inlines = value.get("c")
        if isinstance(inlines, list) and len(inlines) == 1 and isinstance(inlines[0], dict) and inlines[0].get("t") == "Str":
            return str(inlines[0].get("c", ""))
    return None


def _load_manifest(path: Path, source: Path) -> dict[str, Any]:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise FidelityError("ALLOWLIST_INVALID", "Could not read the fidelity allowlist JSON.", str(exc)) from exc
    if not isinstance(manifest, dict) or manifest.get("schema_version") != "1":
        raise FidelityError("ALLOWLIST_INVALID", "Allowlist schema_version must be '1'.")
    if not isinstance(manifest.get("profile"), str):
        raise FidelityError("ALLOWLIST_INVALID", "Allowlist must name a supported profile.")
    if manifest["profile"] not in PROFILE_LAYOUTS:
        raise FidelityError("PROFILE_UNKNOWN", f"Unknown allowlist profile '{manifest['profile']}'.")
    if manifest.get("source_sha256") != sha256(source):
        raise FidelityError("SOURCE_CHANGED", "The original Markdown no longer matches the reviewed source hash.")
    return manifest


def _approved_wrappers(source: dict[str, Any], draft: dict[str, Any], manifest: dict[str, Any], profile: str) -> dict[str, dict[str, Any]]:
    specs = manifest.get("wrappers", [])
    if not isinstance(specs, list):
        raise FidelityError("ALLOWLIST_INVALID", "wrappers must be an array.")
    source_ids = {attr[0] for node in walk_nodes(source.get("blocks", [])) if (attr := attr_of(node)) and attr[0]}
    draft_divs = [node for node in walk_nodes(draft.get("blocks", [])) if node.get("t") == "Div"]
    wrappers = {}
    expected = set()
    allowed_classes = ALLOWED_DIV_CLASSES.get(profile)
    if allowed_classes is None:
        raise FidelityError("PROFILE_UNKNOWN", f"Unknown profile '{profile}'.")
    for spec in specs:
        if not isinstance(spec, dict):
            raise FidelityError("ALLOWLIST_INVALID", "Each wrapper authorization must be an object.")
        identifier = str(spec.get("id", ""))
        classes = spec.get("classes")
        attributes = spec.get("attributes", {})
        if not identifier or not isinstance(classes, list) or not classes or not isinstance(attributes, dict):
            raise FidelityError("ALLOWLIST_INVALID", "Each wrapper needs a unique id, classes, and attributes object.")
        if any(not isinstance(value, str) for value in classes) or any(
                not isinstance(key, str) or not isinstance(value, str) for key, value in attributes.items()):
            raise FidelityError("ALLOWLIST_INVALID", "Wrapper classes and attributes must contain strings only.")
        class_tuple = tuple(str(value) for value in classes)
        if class_tuple not in allowed_classes:
            raise FidelityError("COMPONENT_UNSUPPORTED", f"Profile {profile} does not support Div classes {class_tuple}.")
        if identifier in source_ids or identifier in wrappers:
            raise FidelityError("ALLOWLIST_INVALID", f"Wrapper id '{identifier}' already exists or is duplicated.")
        if set(attributes) - DIV_ATTRIBUTES.get(class_tuple[0], set()):
            raise FidelityError("ATTRIBUTE_UNSUPPORTED", f"Unsupported attributes for .{class_tuple[0]}.")
        record = {"classes": class_tuple, "attributes": {str(k): str(v) for k, v in attributes.items()}}
        matches = [node for node in draft_divs if (attr_of(node) or (None, [], {}))[0] == identifier]
        if len(matches) != 1:
            raise FidelityError("WRAPPER_MISSING", f"Expected exactly one approved wrapper #{identifier}.")
        current = attr_of(matches[0])
        if current[1] != list(class_tuple) or current[2] != record["attributes"]:
            raise FidelityError("WRAPPER_MISMATCH", f"Wrapper #{identifier} differs from its allowlist.")
        wrappers[identifier] = record
        expected.add(identifier)
    added_divs = {attr[0] for node in draft_divs if (attr := attr_of(node)) and attr[0] and attr[0] not in source_ids}
    if added_divs != expected:
        raise FidelityError("UNAUTHORIZED_WRAPPER", "Draft contains unapproved or missing Div wrappers.",
                            json.dumps({"actual": sorted(added_divs), "allowed": sorted(expected)}))
    return wrappers


def _check_node_updates(source: dict[str, Any], draft: dict[str, Any], manifest: dict[str, Any], profile: str) -> None:
    updates = manifest.get("node_updates", [])
    if not isinstance(updates, list):
        raise FidelityError("ALLOWLIST_INVALID", "node_updates must be an array.")
    wrapper_ids = {str(item["id"]) for item in manifest.get("wrappers", [])}
    source_map = _node_map(list(walk_nodes(source.get("blocks", []))))
    draft_map = _node_map(list(walk_nodes(draft.get("blocks", []))), wrapper_ids)
    expected_changes = {}
    for entry in updates:
        key = _selector(entry)
        if key not in source_map or key not in draft_map:
            raise FidelityError("TARGET_NOT_FOUND", f"Allowlisted node was not found: {key}.")
        if key in expected_changes:
            raise FidelityError("ALLOWLIST_INVALID", f"Duplicate node update for {key}.")
        add_classes = entry.get("add_classes", [])
        set_attributes = entry.get("set_attributes", {})
        if not isinstance(add_classes, list) or any(not isinstance(value, str) for value in add_classes):
            raise FidelityError("ALLOWLIST_INVALID", "add_classes must be an array of strings.")
        if not isinstance(set_attributes, dict) or any(
                not isinstance(name, str) or not isinstance(value, str) for name, value in set_attributes.items()):
            raise FidelityError("ALLOWLIST_INVALID", "set_attributes must map strings to strings.")
        expected_changes[key] = entry
        typ = key[0]
        allowed_classes = NODE_CLASSES.get((profile, typ), set())
        allowed_attributes = NODE_ATTRIBUTES.get((profile, typ), set())
        if set(add_classes) - allowed_classes:
            raise FidelityError("COMPONENT_UNSUPPORTED", f"Unsupported classes for {profile}/{typ}.")
        if set(set_attributes) - allowed_attributes:
            raise FidelityError("ATTRIBUTE_UNSUPPORTED", f"Unsupported attributes for {profile}/{typ}.")

    if set(source_map) != set(draft_map):
        raise FidelityError("NODE_STRUCTURE_CHANGED", "Original Pandoc nodes were removed, added, or structurally changed.")
    used = set()
    for key, before in source_map.items():
        after = draft_map[key]
        entry = expected_changes.get(key, {})
        if before["id"] != after["id"]:
            raise FidelityError("IDENTIFIER_CHANGED", f"Existing node identifier on {key} was changed or added.")
        classes_before, classes_after = before["classes"], after["classes"]
        if classes_after[:len(classes_before)] != classes_before:
            raise FidelityError("ATTRIBUTE_REMOVED", f"Existing classes on {key} were reordered or removed.")
        added_classes = classes_after[len(classes_before):]
        old_attrs, new_attrs = before["attributes"], after["attributes"]
        if any(new_attrs.get(k) != v for k, v in old_attrs.items()):
            raise FidelityError("ATTRIBUTE_CHANGED", f"Existing attributes on {key} were removed or changed.")
        added_attrs = {k: v for k, v in new_attrs.items() if k not in old_attrs}
        allowed_classes = entry.get("add_classes", [])
        allowed_attrs = entry.get("set_attributes", {})
        if added_classes != allowed_classes or added_attrs != allowed_attrs:
            if added_classes or added_attrs or allowed_classes or allowed_attrs:
                raise FidelityError("NODE_UPDATE_MISMATCH", f"Node updates on {key} differ from the allowlist.",
                                    json.dumps({"added_classes": added_classes, "allowed_classes": allowed_classes,
                                                "added_attributes": added_attrs, "allowed_attributes": allowed_attrs}, ensure_ascii=False))
        if added_classes or added_attrs:
            used.add(key)
    if used != set(expected_changes):
        raise FidelityError("ALLOWLIST_UNUSED", "At least one node update authorization was not used.")


def _component_contracts(ast: dict[str, Any], profile: str) -> list[dict[str, Any]]:
    checks = []
    def visit(node):
        if not isinstance(node, dict):
            if isinstance(node, list):
                for item in node: visit(item)
            return
        if node.get("t") == "Div":
            attr = attr_of(node)
            classes = attr[1] if attr else []
            cls = classes[0] if classes else ""
            children = node.get("c", [None, []])[1]
            if profile == "consulting-report" and cls in ("kpis", "insights"):
                cards = [item for item in children if isinstance(item, dict) and item.get("t") == "Div"
                         and (attr_of(item) or (None, [], {}))[1][:1] == ["card"]]
                if len(cards) != 3 or any(not (attr_of(card) or (None, [], {}))[2].get("value")
                                          or not (attr_of(card) or (None, [], {}))[2].get("label") for card in cards):
                    raise FidelityError("COMPONENT_INVALID", f".{cls} requires exactly three .card entries with value/label.")
                if cls == "kpis" and any(card.get("c", [None, []])[1] for card in cards):
                    raise FidelityError("COMPONENT_DROPS_BODY", ".kpis discards card body content; move it into .insights or normal prose.")
                checks.append({"component": cls, "status": "valid", "cards": 3})
            if profile == "academic-notes" and cls == "cards":
                if not children or any(not isinstance(item, dict) or item.get("t") != "Div"
                                       or (attr_of(item) or (None, [], {}))[1][:1] != ["card"] for item in children):
                    raise FidelityError("COMPONENT_INVALID", ".cards must contain one or more .card Divs.")
            if profile == "technical-report" and cls == "analysis" and len(children) != 3:
                raise FidelityError("COMPONENT_INVALID", ".analysis requires method, figure, and reading blocks in that order.")
            if profile == "technical-report" and cls == "ledger":
                metrics = [item for item in children if isinstance(item, dict) and item.get("t") == "Div"
                           and (attr_of(item) or (None, [], {}))[1][:1] == ["metric"]]
                if not metrics or any(not (attr_of(item) or (None, [], {}))[2].get("value")
                                      or not (attr_of(item) or (None, [], {}))[2].get("ref") for item in metrics):
                    raise FidelityError("COMPONENT_INVALID", ".ledger must contain .metric entries with value/ref.")
            if profile == "research-paper" and cls == "equation":
                if len(children) != 1 or not isinstance(children[0], dict) or children[0].get("t") != "Para" or not any(
                        item.get("t") == "Math" and isinstance(item.get("c", [None])[0], dict)
                        and item["c"][0].get("t") == "DisplayMath"
                        for item in children[0].get("c", []) if isinstance(item, dict)):
                    raise FidelityError("COMPONENT_INVALID", ".equation must contain exactly one display equation.")
                checks.append({"component": cls, "status": "valid", "display_math_blocks": 1})
            if profile == "research-paper" and cls == "figure":
                if not children or not isinstance(children[0], dict) or children[0].get("t") != "Figure":
                    raise FidelityError("COMPONENT_INVALID", ".figure must begin with one image Figure.")
                if any(not isinstance(item, dict) or item.get("t") != "Div"
                       or (attr_of(item) or (None, [], {}))[1][:1] not in (["source"], ["figure-note"])
                       for item in children[1:]):
                    raise FidelityError("COMPONENT_INVALID", ".figure accepts .source/.figure-note after its image.")
            if profile == "research-paper" and cls in ("research-table", "matrix", "comparison-matrix"):
                if not children or not isinstance(children[0], dict) or children[0].get("t") != "Table":
                    raise FidelityError("COMPONENT_INVALID", f".{cls} must begin with one Markdown table.")
                if any(not isinstance(item, dict) or item.get("t") != "Div"
                       or (attr_of(item) or (None, [], {}))[1][:1] not in (["source"], ["table-note"])
                       for item in children[1:]):
                    raise FidelityError("COMPONENT_INVALID", f".{cls} accepts only .source/.table-note after its table.")
        for value in node.values(): visit(value)
    visit(ast.get("blocks", []))
    return checks


def _normalized_pdf_text(pdf: Path) -> str:
    executable = shutil.which("pdftotext")
    if not executable:
        raise FidelityError("TOOL_MISSING", "Poppler pdftotext was not found. Run the Skill launcher doctor command.")
    text = run([executable, "-enc", "UTF-8", str(pdf), "-"])
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'}))
    return re.sub(r"[\s\u200b\u2060]+", "", text)


def _visible_tokens(ast: dict[str, Any]) -> collections.Counter[str]:
    tokens: collections.Counter[str] = collections.Counter()
    def add(text: str):
        value = re.sub(r"[\s\u200b\u2060]+", "", unicodedata.normalize("NFKC", text).translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})))
        if len(value) >= 3 and re.search(r"[\w\u3400-\u9fff]", value, re.UNICODE):
            tokens[value] += 1
    def visit(value):
        if isinstance(value, dict):
            tag = value.get("t")
            if tag == "Str": add(str(value.get("c", ""))); return
            if tag == "MetaString": add(str(value.get("c", ""))); return
            if tag == "Code": add(str(value.get("c", [None, ""])[1])); return
            if tag == "CodeBlock":
                for part in str(value.get("c", [None, ""])[1]).split(): add(part)
                return
            if tag == "Math": return
            if tag in ("Cite", "Image"):
                # Citation source text and image alt text are not necessarily printed verbatim.
                # Their keys, targets, and relationships are checked in the AST comparison.
                return
            if tag in ("RawInline", "RawBlock"): return
            content = value.get("c")
            if tag in ATTR_INDEX and isinstance(content, list):
                content = list(content)
                content.pop(ATTR_INDEX[tag])
            visit(content)
        elif isinstance(value, list):
            for item in value: visit(item)
        elif isinstance(value, str):
            return
    visit(ast.get("blocks", []))
    return tokens


def _math_signatures(ast: dict[str, Any]) -> list[list[str]]:
    greek = {
        "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
        "theta": "θ", "lambda": "λ", "mu": "μ", "pi": "π", "sigma": "σ",
        "phi": "φ", "omega": "ω", "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ",
        "Lambda": "Λ", "Pi": "Π", "Sigma": "Σ", "Phi": "Φ", "Omega": "Ω",
    }
    signatures: list[list[str]] = []
    def visit(value: Any) -> None:
        if isinstance(value, dict):
            if value.get("t") == "Math":
                content = value.get("c", [])
                source = str(content[1]) if isinstance(content, list) and len(content) > 1 else ""
                source = re.sub(r"\\([A-Za-z]+)", lambda match: greek.get(match.group(1), ""), source)
                signatures.append(re.findall(r"[A-Za-z]+|\d+|[\u0370-\u03ff\u1f00-\u1fff]+", source))
                return
            for child in value.values(): visit(child)
        elif isinstance(value, list):
            for child in value: visit(child)
    visit(ast.get("blocks", []))
    return signatures


def verify(source: Path, draft: Path, allowlist_path: Path, profile: str, pdf: Path | None) -> dict[str, Any]:
    source, draft = source.resolve(strict=True), draft.resolve(strict=True)
    if source == draft:
        raise FidelityError("DRAFT_LOCATION_INVALID", "Semantic verification requires a separate sidecar draft.")
    if source.parent != draft.parent:
        raise FidelityError("DRAFT_LOCATION_INVALID", "Draft must remain beside the source to preserve relative resources.")
    manifest = _load_manifest(allowlist_path.resolve(strict=True), source)
    original_ast, draft_ast = parse_markdown(source), parse_markdown(draft)
    metadata_additions = _check_metadata(original_ast, draft_ast, manifest)
    if profile not in ALLOWED_DIV_CLASSES:
        raise FidelityError("PROFILE_UNKNOWN", f"Unknown profile '{profile}'.")
    metadata_profile, metadata_layout = metadata_additions
    declared = metadata_profile or manifest.get("profile")
    if declared and declared != profile:
        raise FidelityError("PROFILE_MISMATCH", f"Manifest profile '{declared}' does not match '{profile}'.")
    if metadata_layout and not isinstance(metadata_layout, str):
        raise FidelityError("METADATA_INVALID", "layout metadata must be a string.")
    wrappers = _approved_wrappers(original_ast, draft_ast, manifest, profile)
    component_checks = _component_contracts(draft_ast, profile)
    if normalize(original_ast.get("blocks", []), wrappers) != normalize(draft_ast.get("blocks", []), wrappers):
        raise FidelityError("CONTENT_CHANGED", "Draft changes content or structural relationships beyond approved semantic wrappers.")
    _check_node_updates(original_ast, draft_ast, manifest, profile)
    result: dict[str, Any] = {
        "schema_version": "1", "kind": "semantic-fidelity", "status": "passed",
        "profile": profile, "source_sha256": sha256(source), "draft_sha256": sha256(draft),
        "content_fingerprint": fingerprint(original_ast.get("blocks", [])),
        "authorized_wrappers": sorted(wrappers), "authorized_node_updates": len(manifest.get("node_updates", [])),
        "component_checks": component_checks,
    }
    if pdf:
        pdf = pdf.resolve(strict=True)
        plain = _normalized_pdf_text(pdf)
        expected = _visible_tokens(draft_ast)
        for key in VISIBLE_METADATA_KEYS & draft_ast.get("meta", {}).keys():
            expected.update(_visible_tokens({"blocks": [draft_ast["meta"][key]]}))
        missing = {token: count - plain.count(token) for token, count in expected.items() if plain.count(token) < count}
        if missing:
            raise FidelityError("PDF_CONTENT_MISSING", "Rendered PDF text is missing source content tokens.",
                                json.dumps(missing, ensure_ascii=False, sort_keys=True))
        math_signatures = _math_signatures(draft_ast)
        missing_math = []
        for index, signature in enumerate(math_signatures, start=1):
            missing_symbols = sorted({token for token in signature if token not in plain})
            if missing_symbols:
                missing_math.append({"equation": index, "missing_symbols": missing_symbols})
        if missing_math:
            raise FidelityError("PDF_MATH_CONTENT_MISSING", "Rendered PDF text is missing equation symbols.",
                                json.dumps(missing_math, ensure_ascii=False, sort_keys=True))
        result["pdf_text_coverage"] = {"status": "passed", "tokens_checked": sum(expected.values()),
                                       "missing_tokens": 0, "equations_checked": len(math_signatures),
                                       "pdf_sha256": sha256(pdf)}
    return result


def cli() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inventory_parser = sub.add_parser("inventory", help="List source nodes suitable for allowlist selectors")
    inventory_parser.add_argument("source", type=Path)
    inventory_parser.add_argument("--format", choices=("text", "json"), default="json")
    verify_parser = sub.add_parser("verify", help="Verify authorized semantic changes and optional rendered PDF")
    verify_parser.add_argument("source", type=Path)
    verify_parser.add_argument("draft", type=Path)
    verify_parser.add_argument("--allowlist", required=True, type=Path)
    verify_parser.add_argument("--profile", required=True, choices=sorted(ALLOWED_DIV_CLASSES))
    verify_parser.add_argument("--pdf", type=Path)
    verify_parser.add_argument("--format", choices=("text", "json"), default="json")
    args = parser.parse_args()
    try:
        if args.command == "inventory":
            ast = parse_markdown(args.source)
            payload = {"schema_version": "1", "kind": "semantic-inventory",
                       "source": str(args.source.resolve()), "source_sha256": sha256(args.source.resolve()),
                       "metadata": ast.get("meta", {}), "nodes": inventory(ast)}
        else:
            payload = verify(args.source, args.draft, args.allowlist, args.profile, args.pdf)
        if args.format == "json": print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        else: print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    except FidelityError as exc:
        payload = {"schema_version": "1", "kind": "error", **exc.as_dict()}
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        return 3
    except (OSError, ValueError) as exc:
        payload = {"schema_version": "1", "kind": "error", "code": "VERIFIER_FAILED",
                   "message": "Semantic fidelity verification failed.", "detail": str(exc)}
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        return 3


if __name__ == "__main__":
    raise SystemExit(cli())
