"""Profile and layout registrations backed by package-local frozen assets."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
COMMON = ASSETS / "M3" / "design-system" / "src"


@dataclass(frozen=True)
class Profile:
    id: str
    layouts: tuple[str, ...]
    default_layout: str
    template: Path
    stylesheets: tuple[Path, ...]
    filters: tuple[Path, ...]
    font_roles: tuple[str, ...] = ()
    bundled_font_dirs: tuple[Path, ...] = ()


A, C = ASSETS, COMMON
ACADEMIC = A / "M2.2" / "src"
EDITORIAL, CONSULTING = A / "M4" / "editorial-essay" / "src", A / "M4" / "consulting-report" / "src"
DEVELOPER, RESEARCH = A / "M4" / "developer-docs" / "src", A / "M4" / "research-paper" / "src"
DEV_FONTS, RP_FONTS = A / "M4" / "developer-docs" / "assets" / "fonts", A / "M4" / "research-paper" / "assets" / "fonts"

PROFILES = {
    "academic-notes": Profile("academic-notes", ("textbook", "annotated", "review"), "textbook",
        ACADEMIC / "entry.typ", (ACADEMIC / "academic.typ", C / "common.typ"),
        (ACADEMIC / "semantic.lua",), ("Libertinus Serif", "Noto Serif SC")),
    "technical-report": Profile("technical-report", ("engineering-review", "technical-publication"), "engineering-review",
        C / "report-entry.typ", tuple(C / f for f in ("technical.typ", "publication.typ", "report-tables.typ", "common.typ")),
        (C / "report.lua",), ("Libertinus Serif", "Noto Serif SC")),
    "editorial-essay": Profile("editorial-essay", ("literary",), "literary",
        EDITORIAL / "editorial-entry.typ", (EDITORIAL / "editorial.typ", C / "common.typ"),
        (EDITORIAL / "editorial.lua",), ("Libertinus Serif", "Noto Serif SC")),
    "consulting-report": Profile("consulting-report", ("executive-analysis",), "executive-analysis",
        CONSULTING / "consulting-entry.typ", (CONSULTING / "consulting.typ", C / "common.typ"),
        (CONSULTING / "consulting.lua",), ("Noto Serif SC",)),
    "developer-docs": Profile("developer-docs", ("field-guide",), "field-guide",
        DEVELOPER / "developer-entry.typ", (DEVELOPER / "developer.typ", DEVELOPER / "developer-code.tmTheme", C / "common.typ"),
        (DEVELOPER / "developer.lua",), ("JetBrains Mono", "Sarasa Mono SC"), (DEV_FONTS,)),
    "research-paper": Profile("research-paper", ("journal", "review"), "journal",
        RESEARCH / "research-entry.typ", (RESEARCH / "research.typ", DEVELOPER / "developer-code.tmTheme", C / "common.typ"),
        (RESEARCH / "research.lua",),
        ("Libertinus Serif", "Noto Serif SC", "Libertinus Math", "JetBrains Mono", "Sarasa Mono SC"),
        (DEV_FONTS, RP_FONTS)),
}
DEFAULT_PROFILE = "academic-notes"
COMMON_FONT_ROLES = ("Noto Sans SC", "New Computer Modern Math", "DejaVu Sans Mono")


def resolve(profile: str | None, layout: str | None) -> tuple[Profile, str]:
    profile_id = profile or DEFAULT_PROFILE
    try:
        selected = PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError(f"PROFILE_UNKNOWN: unknown profile '{profile_id}'") from exc
    selected_layout = layout or selected.default_layout
    if selected_layout not in selected.layouts:
        raise ValueError(f"LAYOUT_UNSUPPORTED: profile '{profile_id}' supports {', '.join(selected.layouts)}")
    return selected, selected_layout
