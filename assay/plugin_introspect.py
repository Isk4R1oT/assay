"""Generic plugin introspection — enumerate EVERY component of any plugin
from its manifest/filesystem (skills, subagents, slash-commands, flows), so
`assay init` can auto-draft ≥1 fixture per component (the goal's
TEST-EVERY-COMPONENT mandate). Plugin-agnostic — no per-plugin code.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

_FM = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)


def _frontmatter(md: Path) -> dict[str, str]:
    m = _FM.match(md.read_text())
    if not m:
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#")):
            k, _, v = line.partition(":")
            out[k.strip()] = v.strip().strip('"')
    return out


@dataclass(frozen=True)
class Component:
    kind: str  # skill | subagent | slash_command
    name: str  # bare name
    scoped: str  # plugin:name
    trigger_phrase: str  # NL phrase to fire it
    path: Path


@dataclass(frozen=True)
class PluginManifest:
    name: str
    root: Path
    components: tuple[Component, ...]

    def by_kind(self, kind: str) -> list[Component]:
        return [c for c in self.components if c.kind == kind]


def introspect(plugin_root: Path) -> PluginManifest:
    plugin_root = plugin_root.resolve()
    pj_path = plugin_root / ".claude-plugin/plugin.json"
    name = json.loads(pj_path.read_text())["name"] if pj_path.exists() else plugin_root.name
    comps: list[Component] = []

    skills_dir = plugin_root / "skills"
    if skills_dir.is_dir():
        for sd in sorted(skills_dir.iterdir()):
            sk = sd / "SKILL.md"
            if sk.exists():
                fm = _frontmatter(sk)
                bare = fm.get("name", sd.name)
                phrase = (fm.get("when_to_use") or fm.get("description") or
                          f"use {bare}")[:160]
                comps.append(Component("skill", bare, f"{name}:{bare}", phrase, sk))
                # A plugin skill is also reachable as /plugin:name (dispatch).
                comps.append(Component("slash_command", bare, f"{name}:{bare}",
                                       f"/{name}:{bare}", sk))

    agents_dir = plugin_root / "agents"
    if agents_dir.is_dir():
        for ad in sorted(agents_dir.glob("*.md")):
            fm = _frontmatter(ad)
            bare = fm.get("name", ad.stem)
            phrase = (fm.get("description") or f"use the {bare} agent")[:160]
            comps.append(Component("subagent", bare, f"{name}:{bare}", phrase, ad))

    return PluginManifest(name=name, root=plugin_root, components=tuple(comps))
