"""Claude Code house style (CLI-STYLE.md → caliper/docs/11-cli-design-system.md).

Binding rules implemented here: one terracotta accent (#d97757 / xterm 173);
faint rounded box ╭╮╰╯─│; ⏺/⎿ grammar; spinner glyph set; sentence case;
NO EMOJI EVER; precedence --color > NO_COLOR > CLICOLOR_FORCE > per-stream
IsTerminal → on pipe/non-TTY emit plain greppable ASCII, zero chrome.
"""

from __future__ import annotations

import os
import sys
from enum import StrEnum


class ColorMode(StrEnum):
    ANSI = "ansi"
    NONE = "none"


def resolve_color(stream: object = None) -> ColorMode:
    s = stream or sys.stdout
    flag = os.environ.get("ASSAY_COLOR")  # always|never|auto
    if flag == "never":
        return ColorMode.NONE
    if flag == "always":
        return ColorMode.ANSI
    if os.environ.get("NO_COLOR") is not None:
        return ColorMode.NONE
    if os.environ.get("CLICOLOR_FORCE") not in (None, "0"):
        return ColorMode.ANSI
    if not hasattr(s, "isatty") or not s.isatty():
        return ColorMode.NONE  # piped/redirected → plain, greppable
    return ColorMode.ANSI


# xterm-256 fallbacks (truecolor not assumed — canonical spec §1.3 rule 7)
_C = {
    "accent": "38;5;173",
    "dim": "38;5;245",
    "faint": "38;5;240",
    "success": "38;5;107",
    "error": "38;5;167",
    "warn": "38;5;172",
}


class Pen:
    def __init__(self, mode: ColorMode) -> None:
        self.mode = mode
        self.plain = mode is ColorMode.NONE

    def _w(self, code: str, s: str) -> str:
        if self.plain:
            return s
        return f"\x1b[{code}m{s}\x1b[0m"

    def accent(self, s: str) -> str:
        return self._w(_C["accent"], s)

    def dim(self, s: str) -> str:
        return self._w(_C["dim"], s)

    def faint(self, s: str) -> str:
        return self._w(_C["faint"], s)

    def success(self, s: str) -> str:
        return self._w(_C["success"], s)

    def error(self, s: str) -> str:
        return self._w(_C["error"], s)

    def warn(self, s: str) -> str:
        return self._w(_C["warn"], s)

    def bullet(self) -> str:
        # Plain-mode substitute per canonical spec §2.4/§3.1: ⏺ → ">".
        return ">" if self.plain else self.accent(BULLET)

    def connector(self) -> str:
        return "  " if self.plain else self.faint(CONNECTOR)


# Sanctioned glyphs (no emoji). Plain-mode substitutes per spec §2.4/§3.1.
BULLET = "⏺"
CONNECTOR = "⎿"
SPINNER = ("·", "✢", "✳", "✶", "✻", "✽")
ELLIPSIS = "…"
BOX = {"tl": "╭", "tr": "╮", "bl": "╰", "br": "╯", "h": "─", "v": "│"}
