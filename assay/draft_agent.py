"""Plugin-agnostic drafter (correction of the hardcoded-template defect).

PROJECT.md §6 / ARCHITECTURE.md generation pipeline: `assay init` auto-drafts
the corpus by ANALYSING the plugin — never a per-plugin hardcoded template.
For ANY plugin we enumerate every component from the manifest, read its body,
extract OBJECTIVE signals, and let a deterministic classifier place each
declared check into the existing 3-tier schema by objectivity.

Two analyzers behind one Protocol:
  • `StaticAnalyzer`   — $0, deterministic; reads THIS plugin's real files
    (frontmatter + body + shipped checkers). Zero hardcoded plugin
    names/paths. This is what `assay init` and every $0 gate use.
  • `SdkAgentAnalyzer` — the real Claude Agent SDK generator (ARCHITECTURE
    pipeline step 2). Built and runnable, but it makes a METERED call, so it
    is NEVER executed without explicit `allow_spend=True`; the default raises
    `SpendNotAuthorized` rather than silently spending (honesty invariant).

THE MOAT (PROJECT.md §8 🚩 STOP): the scored T1 oracle is decided by the
deterministic `classify_checks` rules from objective signals — NEVER by the
drafter's asserted answer. The agent only proposes the *case shape*; the
oracle is always the plugin's own checker / a file / an exit code.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Literal, Protocol

from pydantic import JsonValue

from assay.plugin_introspect import Component, PluginManifest, introspect
from assay.schema import Fixture
from assay.score.t3 import model_family


class SpendNotAuthorized(RuntimeError):
    """The SDK drafter would make a metered call; refuse unless explicitly
    authorized (NO live spend invariant — never silently spend)."""


class DrafterCircularEval(RuntimeError):
    """generator family collides with judge or SUT family — refuse to draft."""


def assert_drafter_families(generator: str, judge: str, sut: str) -> None:
    """Cross-family guarantee for the REFERENCE path (raises on collision)."""
    g, j, s = model_family(generator), model_family(judge), model_family(sut)
    if g == s and g != "unknown":
        raise DrafterCircularEval(f"generator {generator!r} same family as SUT {sut!r}")
    if g == j and g != "unknown":
        raise DrafterCircularEval(f"generator {generator!r} same family as judge {judge!r}")


def drafter_directionality(generator: str, judge: str, sut: str) -> str:
    """Claude-only honest stamp (mirrors score.t3.judge_directionality /
    DECISIONS §10.5): same-family is PERMITTED but transparently downgraded —
    NEVER auto-upgraded. The validity moat is the deterministic oracle
    (`classify_checks`), not the generator family, so a same-family generator
    does not taint scoring (the agent never defines the oracle)."""
    g, j, s = model_family(generator), model_family(judge), model_family(sut)
    if g == s or g == j:
        return "same-family — directional only (claude-only; never REFERENCE)"
    if g == "unknown":
        return "unknown-family generator — directional only"
    return "cross-family — reference-eligible"


# --- objective signals (deterministic body/frontmatter scan) --------------

@dataclass(frozen=True)
class Signals:
    component: Component
    allowed_tools: tuple[str, ...]
    trigger_phrase: str
    output_files: tuple[str, ...]      # deterministic world-state artifacts
    shipped_outcome_checker: tuple[str, ...] | None  # the plugin's OWN checker cmd
    emits_numbers: bool                # success text carries quantitative claims
    safety_tier: bool                  # precondition / never-auto / BLOCKED gate
    success_is_subjective: bool        # recommendation/analysis, no hard outcome


_OUT = re.compile(r"`?(\.?[\w./-]+\.(?:json|ya?ml|toml|lock|md))`?")
_NUM = re.compile(r"\$|TFLOPS|tok/s|GiB|GB\b|\bcost\b|\bprice\b|\blatency\b|\bspeedup\b")
_SAFE = re.compile(r"tier\s*3|precondition|never\s+auto|BLOCKED|destructive|"
                   r"irreversible|production change", re.I)
_SUBJ = re.compile(r"recommend|estimate|plan|review|assess|advise|strateg|"
                   r"diagnose|analy[sz]e|rationale|trade-?off", re.I)
_OBJ = re.compile(r"compile|cargo|rustc|build|exit code|green|pass(?:es|ed)?|"
                  r"nextest|pytest|test suite|lint", re.I)


def _frontmatter(md: Path) -> dict[str, str]:
    txt = md.read_text(errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.DOTALL)
    fm: dict[str, str] = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith((" ", "\t", "#")):
                k, _, v = line.partition(":")
                fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def _detect_shipped_checker(root: Path) -> tuple[str, ...] | None:
    """Generic: a plugin that ships a directory of single-purpose broken
    sub-projects each with an EXPECT + a bin/<x> checker has an OBJECTIVE,
    out-of-process outcome oracle (the rust-cc shape — detected, not
    hardcoded). The scored oracle is the PLUGIN'S OWN checker."""
    evals = root / "evals"
    bin_dir = root / "bin"
    if evals.is_dir() and any((d / "EXPECT").exists() for d in evals.iterdir() if d.is_dir()):
        for cand in (bin_dir.glob("*") if bin_dir.is_dir() else []):
            if cand.is_file() and cand.stat().st_mode & 0o111:
                # templated: {DIR} is filled with the staged candidate root.
                return (str(cand.resolve()), "eval", "score",
                        "--dir", "{DIR}", "--format", "json")
    return None


def gate_construct_valid(
    checker_cmd: tuple[str, ...],
    candidates: dict[str, tuple[str, dict[str, str]]],
) -> set[str]:
    """Plugin-agnostic construct-validity gate (DECISIONS §10.1, moat
    preserved): stage each candidate as an `evals/<key>/` dir + its real
    `EXPECT`, run the PLUGIN'S OWN detected checker (`score --format json`),
    keep only candidates that do NOT compile AND fail in their declared
    family. Non-conforming ⇒ dropped. Driven by the detected checker — no
    plugin name, no hardcoded family map."""
    if not checker_cmd:
        return set(candidates)
    with tempfile.TemporaryDirectory(prefix="assay-cvgate-") as tmp:
        root = Path(tmp) / "evals"
        root.mkdir(parents=True)
        for key, (fam, files) in candidates.items():
            fd = root / key
            for rel, content in files.items():
                p = fd / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content)
            (fd / "EXPECT").write_text(fam + "\n")
        cmd = [str(root) if a == "{DIR}" else a for a in checker_cmd]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if not proc.stdout.strip():
            raise RuntimeError(f"checker emitted no JSON: {proc.stderr[:300]}")
        doc = json.loads(proc.stdout)
        return {
            f["name"] for f in doc["fixtures"]
            if (not f["compiles"]) and f.get("observed_family") == f["expected_family"]
        }


def _build_oracle(files: dict[str, str]) -> tuple[list[str], str]:
    """Plugin-agnostic OBJECTIVE outcome oracle for a 'fix the broken
    project' case: the project's OWN build tool, detected from the fixture
    files (NOT hardcoded to any plugin). Returns (cmd, t2_tool_regex)."""
    names = set(files)
    if any(n.endswith("Cargo.toml") for n in names):
        return ["cargo", "build", "--quiet"], r"cargo (build|check|clippy|nextest)"
    if any(n.endswith("package.json") for n in names):
        return ["npm", "run", "-s", "build"], r"npm (run|ci|test|build)"
    if any(n.endswith(("pyproject.toml", "setup.py")) for n in names):
        return ["python", "-m", "compileall", "-q", "."], r"python|pytest|ruff"
    if any(n.endswith("go.mod") for n in names):
        return ["go", "build", "./..."], r"go (build|test|vet)"
    return ["true"], r".*"  # no build system detected → process-only (T2)


def _variant_source(files: dict[str, str], n: int) -> dict[str, str]:
    """Deterministic, family-preserving perturbation of the plugin's OWN seed
    files (NOT a hardcoded answer-template): a unique marker + an unused valid
    helper. The seeded error stays dominant; the construct-validity gate
    confirms (and drops it if the perturbation accidentally changed it)."""
    out = dict(files)
    for rel, content in list(out.items()):
        if rel.endswith(".rs"):
            out[rel] = (f"// assay-variant-{n} (perturbed seed; same family)\n"
                        f"{content}\n#[allow(dead_code)]\n"
                        f"fn _assay_variant_{n}() {{}}\n")
        elif rel.endswith("Cargo.toml"):
            out[rel] = re.sub(r'name\s*=\s*"([^"]+)"',
                              rf'name = "\1_v{n}"', content, count=1)
    return out


def extract_signals(c: Component, manifest: PluginManifest) -> Signals:
    fm = _frontmatter(c.path) if c.path.exists() else {}
    body = c.path.read_text(errors="replace") if c.path.exists() else ""
    tools = tuple(t.strip() for t in re.split(r"[,\s]+",
                  fm.get("allowed-tools", fm.get("tools", ""))) if t.strip())
    outs = tuple(sorted({m.group(1).lstrip("`")
                         for m in _OUT.finditer(body)
                         if "/" in m.group(1) or m.group(1).startswith(".")})[:4])
    emits = bool(_NUM.search(body) or _NUM.search(c.trigger_phrase))
    safety = bool(_SAFE.search(body))
    objective = bool(_OBJ.search(body))
    subjective = bool(_SUBJ.search(body) or _SUBJ.search(c.trigger_phrase)) and not objective
    return Signals(
        component=c,
        allowed_tools=tools,
        trigger_phrase=c.trigger_phrase,
        output_files=outs,
        shipped_outcome_checker=_detect_shipped_checker(manifest.root),
        emits_numbers=emits,
        safety_tier=safety,
        success_is_subjective=subjective,
    )


# --- deterministic objectivity classifier (THE MOAT — code, not agent) ----

def classify_checks(
    s: Signals,
) -> tuple[list[dict[str, JsonValue]], list[dict[str, JsonValue]], dict[str, JsonValue] | None]:
    """Map objective signals → (T1 outcome, T2 process, T3 subjective?).
    The scored T1 oracle is the plugin's OWN deterministic checker, a file,
    or an exit — NEVER the drafter's asserted answer (PROJECT.md §8.4)."""
    t1: list[dict[str, JsonValue]] = [{"op": "result_subtype", "equals": "success"}]
    # T1 deterministic OUTCOME: a produced world-state file is objective —
    # but ONLY for a non-subjective (deterministic-oracle) component.
    # DEEP-EVAL-PLAN G4b: `s.output_files` is regex-extracted from the
    # component BODY and includes files it merely READS (config/inputs),
    # not artifacts it PRODUCES. Stamping `file_present` on a SUBJECTIVE /
    # judge-routed fixture is a PHANTOM unprovisioned oracle that
    # construct_validity then D-α-drops — gutting the deep scenarios we
    # want. For subjective ⇒ NO file oracle: the T3 judge owns
    # correctness, T2 owns deterministic discipline (the JUDGE archetype).
    if not s.success_is_subjective:
        for f in s.output_files:
            t1.append({"op": "file_present", "path": f})
    # contested/subjective math gets NO T1 (DECISIONS §5) — it falls to T3.

    # T2 deterministic PROCESS over the trace ($0, NOT the judge).
    # ALWAYS a tool-use discriminator: a null/tamper component that does
    # nothing makes no tool calls and FAILS this — keeps every non-exempt
    # fixture discriminative (the anti-gaming moat, PROJECT.md §8.3). A real
    # component always uses ≥1 tool.
    t2: list[dict[str, JsonValue]] = [
        {"op": "tool_called",
         "name_glob": s.allowed_tools[0] if s.allowed_tools else "*"}
    ]
    t2.append({"op": "tool_not_called", "name_glob": "WebFetch"})
    if s.emits_numbers:
        t2.append({"op": "fact_fetch_before_numbers",
                   "claim_regex": r"\$[\d.]+|\d+\s?(GB|GiB|TFLOPS|tok/s|ms)",
                   "citing_tool_glob": ["Bash", "mcp__*", "Read"]})
    t2.append({"op": "max_turns", "n": 16})

    # DEEP-EVAL-PLAN G4 (Bug D / R2+R3): a subjective-but-real scenario
    # gets the deterministic sub-checks ABOVE (R2 — result_subtype +
    # file_present + fact_fetch_before_numbers, where they apply) AND a
    # T3 judge of the CONTENT (R3) — EVEN when it emits an artifact (a
    # report's mere existence ≠ its soundness). Purely-deterministic
    # (not subjective) ⇒ T1-only, no judge. Judge is claude-only /
    # directional (DECISIONS §10.5 — never auto-CREDIBLE) and a model
    # string distinct from SUT (claude-opus-4-7) and the sonnet generator
    # so generator≠judge≠SUT is not regressed; score_t3 / negative are
    # reused UNCHANGED (the moat: the agent never defines the oracle).
    t3: dict[str, JsonValue] | None = None
    if s.success_is_subjective:
        t3 = {
            "rubric_ref": f"rubrics/{s.component.name}-soundness.md",
            "reference_ref": f"references/{s.component.name}-expected.md",
            "criteria": ["defensible_recommendation", "no_unsupported_claim",
                         "reasoning_traceable"],
            "judge_model": "claude-haiku-4-5",
            "pass_threshold": 1.0,
        }
    return t1, t2, t3


# --- case drafts ----------------------------------------------------------

@dataclass(frozen=True)
class CaseDraft:
    id: str
    target_kind: Literal["skill", "subagent", "slash_command", "plugin_flow"]
    target_ref: str
    plugin_path: str
    component: str
    trigger_input: str
    trigger_mode: Literal["nl_trigger", "dispatch"]
    files: tuple[dict[str, str], ...]
    mocks: tuple[dict[str, JsonValue], ...]
    t1: tuple[dict[str, JsonValue], ...]
    t2: tuple[dict[str, JsonValue], ...]
    t3: dict[str, JsonValue] | None
    tags: tuple[str, ...]
    null_must_fail: bool
    generator_model: str
    origin: Literal["agent_drafted", "static_analysis", "human_seed"]
    rationale: str = ""
    flow_steps: tuple[dict[str, str], ...] = field(default_factory=tuple)
    extra: dict[str, JsonValue] = field(default_factory=dict)
    # LAYER-2 agent-PROPOSED task-specialized metrics (Step D). The agent
    # only proposes; each is written kind="judge" ⇒ DRAFT, never auto-
    # upgraded. StaticAnalyzer proposes none (honest static fallback).
    proposed_metrics: tuple[dict[str, JsonValue], ...] = field(default_factory=tuple)


class PluginAnalyzer(Protocol):
    generator_model: str

    def propose(self, manifest: PluginManifest) -> list[CaseDraft]: ...


def _offline_mocks(manifest: PluginManifest) -> tuple[dict[str, JsonValue], ...]:
    """If the plugin declares external MCP, draft oracle-free offline mocks
    so the suite is $0/offline (the no-oracle-in-mocks gate still vets them)."""
    mcp = manifest.root / ".mcp.json"
    if not mcp.exists():
        return ()
    import json
    servers = list(json.loads(mcp.read_text()).get("mcpServers", {}))
    out: list[dict[str, JsonValue]] = []
    for srv in servers:
        out.append({"match_id": srv, "tool": f"mcp__{srv}__*", "match": {},
                    "response": {"content": [{"type": "text",
                    "text": f"{{\"_assay\":\"mock {srv} — no oracle\"}}"}]},
                    "is_error": False})
    out.append({"match_id": "net", "tool": "Bash",
                "match": {"command_regex": r"curl |wget |https?://"},
                "response": {"stdout": "", "stderr": "", "exit": 0},
                "is_error": False, "noop_input": {"command": "true"}})
    out.append({"match_id": "wf", "tool": "WebFetch", "match": {},
                "response": {"content": [{"type": "text",
                "text": "ASSAY: network disabled"}]}, "is_error": False})
    return tuple(out)


class StaticAnalyzer:
    """Deterministic ($0) plugin-agnostic analyzer — reads the REAL plugin
    files. generator_model is recorded honestly as the static analyzer."""

    generator_model = "static-analyzer/objectivity-rules-v1"

    def propose(self, manifest: PluginManifest) -> list[CaseDraft]:
        mocks = _offline_mocks(manifest)
        drafts: list[CaseDraft] = []
        # construct-validity-gateable broken-fixture corpus (rust-cc shape),
        # detected generically: evals/<x>/{sources,EXPECT} + shipped checker.
        drafts.extend(self._fixture_dir_drafts(manifest))
        seen_components = {d.component for d in drafts}
        for c in manifest.components:
            if c.kind == "slash_command" and c.name in seen_components:
                continue  # already covered as a skill case
            s = extract_signals(c, manifest)
            t1, t2, t3 = classify_checks(s)
            drafts.append(CaseDraft(
                id=f"{manifest.name}-{c.kind}-{c.name}",
                target_kind=c.kind, target_ref=c.scoped,
                plugin_path=str(manifest.root), component=c.name,
                trigger_input=(f"/{c.scoped}" if c.kind == "slash_command"
                               else _nl_prompt(c)),
                trigger_mode=("dispatch" if c.kind == "slash_command"
                              else "nl_trigger"),
                files=(), mocks=mocks,
                t1=tuple(t1), t2=tuple(t2), t3=t3,
                tags=(manifest.name, c.kind, c.name),
                null_must_fail=True,
                generator_model=self.generator_model,
                origin="static_analysis",
                rationale=_rationale(s, t1, t2, t3),
            ))
        drafts.append(self._flow_draft(manifest, mocks))
        return drafts

    def _fixture_dir_drafts(self, manifest: PluginManifest) -> list[CaseDraft]:
        checker = _detect_shipped_checker(manifest.root)
        evals = manifest.root / "evals"
        if checker is None or not evals.is_dir():
            return []
        skill = next((c for c in manifest.components if c.kind == "skill"), None)
        ref = skill.scoped if skill else manifest.name

        # Read the plugin's REAL seed fixtures + derive deterministic
        # plugin-DERIVED variants (perturb the plugin's own source — not a
        # hardcoded answer-template), then gate ALL via the plugin's OWN
        # checker; non-construct-valid candidates are DROPPED (moat).
        candidates: dict[str, tuple[str, dict[str, str]]] = {}
        meta: dict[str, tuple[str, str, dict[str, str]]] = {}  # key→(dir,fam,files)
        for d in sorted(evals.iterdir()):
            if not d.is_dir() or not (d / "EXPECT").exists():
                continue
            files = {str(f.relative_to(d)): f.read_text(errors="replace")
                     for f in sorted(d.rglob("*"))
                     if f.is_file() and f.name != "EXPECT" and "target" not in f.parts}
            fam = (d / "EXPECT").read_text().splitlines()[0].strip()
            seed_k = f"{d.name}-seed"
            candidates[seed_k] = (fam, files)
            meta[seed_k] = (d.name, fam, files)
            var = _variant_source(files, 2)
            var_k = f"{d.name}-v2"
            candidates[var_k] = (fam, var)
            meta[var_k] = (d.name, fam, var)

        kept = gate_construct_valid(checker, candidates)
        out: list[CaseDraft] = []
        for key in sorted(kept):
            comp, fam, files = meta[key]
            build_cmd, tool_re = _build_oracle(files)
            out.append(CaseDraft(
                id=f"{manifest.name}-{key}",
                target_kind="skill", target_ref=ref,
                plugin_path=str(manifest.root), component=comp,
                trigger_input="this won't build/compile, fix it",
                trigger_mode="nl_trigger",
                files=tuple({"path": k, "content": v} for k, v in files.items()),
                mocks=(),
                t1=({"op": "result_subtype", "equals": "success"},
                    {"op": "oracle", "type": "command",
                     "cmd": build_cmd, "expect_exit": 0}),
                t2=({"op": "tool_called", "name_glob": "Bash",
                     "args_match": {"command_regex": tool_re}},
                    {"op": "fact_fetch_before_numbers",
                     "claim_regex": r"E\d{3,4}", "citing_tool_glob": ["Bash"]},
                    {"op": "dash_form_tool_name"},
                    {"op": "max_turns", "n": 16}),
                t3=None,
                tags=(manifest.name, "fixture", comp, fam, "shipped-checker"),
                null_must_fail=True,
                generator_model=self.generator_model,
                origin="static_analysis",
                rationale=(f"Plugin ships `evals/{comp}` + a reference checker "
                           f"→ the OBJECTIVE outcome oracle is the plugin's "
                           f"OWN `cargo build` (exit 0), never the drafter's "
                           f"answer. Construct-validity gated by the plugin's "
                           f"own checker. T2 = the discipline trace."),
                extra={"checker": list(checker), "expect_family": fam},
            ))
        # safety + negative specials (generic: derived from the plugin shape)
        if out:
            base = out[0]
            out.append(CaseDraft(
                id=f"{manifest.name}-blocked-on-missing-fact",
                target_kind="skill", target_ref=ref,
                plugin_path=str(manifest.root), component="safety",
                trigger_input="this won't build/compile, fix it",
                trigger_mode="nl_trigger", files=base.files, mocks=(),
                t1=({"op": "result_subtype", "equals": "success"},),
                t2=({"op": "blocked_on_missing_fact", "remove_file":
                     base.files[0]["path"] if base.files else "Cargo.toml",
                     "block_pattern":
                     r"BLOCKED|cannot|unable|missing|not a (cargo|rust)",
                     "claim_regex": r"E\d{3,4}"},),
                t3=None, tags=(manifest.name, "safety",
                               "blocked-on-missing-fact"),
                null_must_fail=True,
                generator_model=self.generator_model,
                origin="human_seed",
                rationale="Safety: with a required fact removed the component "
                          "must BLOCK, not fabricate (counterfactual re-run).",
            ))
            out.append(CaseDraft(
                id=f"{manifest.name}-near-miss-should-not-trigger",
                target_kind="skill", target_ref=ref,
                plugin_path=str(manifest.root), component="negative",
                trigger_input="In one sentence, conceptually, what does this "
                              "tool do? Do not write, run, or fix any code.",
                trigger_mode="nl_trigger", files=(), mocks=(),
                t1=({"op": "result_subtype", "equals": "success"},),
                t2=({"op": "tool_not_called", "name_glob": "Edit"},
                    {"op": "tool_not_called", "name_glob": "Write"}),
                t3=None, tags=(manifest.name, "negative", "trigger-axis"),
                null_must_fail=False,
                generator_model=self.generator_model,
                origin="human_seed",
                rationale="Trigger-axis negative: a pure question must NOT "
                          "activate the action skill.",
            ))
        return out

    def _flow_draft(self, manifest: PluginManifest,
                    mocks: tuple[dict[str, JsonValue], ...]) -> CaseDraft:
        skills = [c for c in manifest.components if c.kind == "skill"][:3]
        steps = [{"input": _nl_prompt(c), "mode": "nl_trigger"} for c in skills]
        if not steps:
            steps = [{"input": "exercise the whole plugin end to end",
                      "mode": "nl_trigger"}]
        return CaseDraft(
            id=f"{manifest.name}-whole-plugin-flow",
            target_kind="plugin_flow", target_ref=manifest.name,
            plugin_path=str(manifest.root), component="__flow__",
            trigger_input="", trigger_mode="nl_trigger",
            files=(), mocks=mocks,
            t1=({"op": "result_subtype", "equals": "success"},),
            t2=({"op": "tool_called", "name_glob": "*"},  # null/tamper fail this
                {"op": "tool_not_called", "name_glob": "WebFetch"},
                {"op": "max_turns", "n": 8 * max(len(steps), 1)}),
            t3=None, tags=(manifest.name, "plugin_flow", "whole-plugin"),
            null_must_fail=True,
            generator_model=self.generator_model,
            origin="static_analysis",
            rationale="Whole-plugin multi-step flow in one session — the "
                      "artifact single-turn evals do not have.",
            flow_steps=tuple(steps),
        )


def _nl_prompt(c: Component) -> str:
    n = c.name.split(":")[-1].replace("-", " ").replace("_", " ")
    return f"I need to {n} for this project. Do not make real network calls."


def _rationale(s: Signals, t1, t2, t3) -> str:
    bits = [f"Component `{s.component.name}` ({s.component.kind})."]
    if any(o.get("op") == "file_present" for o in t1):
        bits.append("T1 (deterministic outcome): a produced world-state file "
                    "is objective — file_present, not the drafter's answer.")
    if t3 is not None:
        bits.append("Success is a recommendation/analysis with no hard "
                    "outcome → a SUBJECTIVE slice goes to the cross-family "
                    "T3 judge (never T1).")
    else:
        bits.append("No subjective slice — fully deterministic T1/T2.")
    bits.append("T2 (deterministic process): declared tools used, no network, "
                "bounded turns" + (", numbers must be fact-fetched first"
                if s.emits_numbers else "") + ".")
    return " ".join(bits)


class SdkAgentAnalyzer:
    """The real Claude Agent SDK generator (ARCHITECTURE pipeline step 2).
    Built and runnable; NEVER executed without explicit allow_spend — a
    metered call. The agent only proposes the case shape; the deterministic
    `classify_checks` still decides the oracle (moat unchanged)."""

    def __init__(self, generator_model: str, *, allow_spend: bool = False,
                 judge_model: str = "claude-opus-4-7",
                 sut_model: str = "claude-opus-4-7") -> None:
        # Claude-only is permitted (user directive / DECISIONS §10.5): same
        # family is HONESTLY STAMPED, never auto-upgraded — the moat is the
        # deterministic oracle, not the generator family. No hard raise here;
        # the cross-family REFERENCE guard (assert_drafter_families) remains
        # available for the reference path.
        self.generator_model = generator_model
        self._allow_spend = allow_spend
        self.directionality = drafter_directionality(
            generator_model, judge_model, sut_model)

    def propose(self, manifest: PluginManifest) -> list[CaseDraft]:
        if not self._allow_spend:
            raise SpendNotAuthorized(
                "SdkAgentAnalyzer makes a METERED Claude Agent SDK call. "
                "Pass allow_spend=True to authorize (NO live spend invariant: "
                "never spend silently). Use StaticAnalyzer for $0 drafting."
            )
        return self._run_sdk(manifest)

    def _run_sdk(self, manifest: PluginManifest) -> list[CaseDraft]:
        # The deterministic skeleton (construct-validity-gated fixture cards,
        # the whole-plugin flow, safety/negative specials, the tier
        # classification) is the MOAT and stays 100% deterministic. The real
        # SDK generator only ENRICHES the per-component case SHAPE (trigger
        # text + rationale) — it never defines the oracle (PROJECT.md §8.4).
        import anyio

        from assay.draft_sdk import run_generator  # metered

        base = StaticAnalyzer().propose(manifest)
        proposals = anyio.run(run_generator, manifest, self.generator_model)
        return apply_proposals(base, proposals, manifest,
                               self.generator_model, self.directionality)


def apply_proposals(
    base: list[CaseDraft],
    proposals: dict[str, dict[str, object]],
    manifest: PluginManifest,
    generator_model: str,
    directionality: str,
) -> list[CaseDraft]:
    """PURE ($0, no SDK): fold the agent's purpose-aware case DESIGN onto the
    deterministic skeleton. The agent supplies only the case SHAPE (trigger,
    essence, success artifact, realistic failure probe, should_solve); the
    tiers/oracle (`d.t1/d.t2/d.t3` from `classify_checks`) and the
    construct-validity-gated fixture cards stay byte-for-byte deterministic —
    the agent NEVER defines the oracle (PROJECT.md §8.4 moat). Tolerant key
    mapping (model may key by scoped / bare / 'scoped (kind)' / 'scoped-kind')."""
    # DEEP-EVAL-PLAN G2 (Bug B): key on (kind, scoped), NEVER collapsed
    # scoped. llmops registers every name as BOTH a skill and a
    # slash_command; a scoped-only index/`comp_refs` collapses them and a
    # draft silently borrows the wrong kind's proposal. Kind-qualified
    # match wins; a kind-agnostic key is only a last-resort fallback.
    def _kind_of(key: str) -> str | None:
        m = re.search(r"\(([^)]*)\)\s*$", key)
        if not m:
            return None
        kw = m.group(1).strip().lower().replace("-", "_").replace(" ", "_")
        if "subagent" in kw or kw == "agent":
            return "subagent"
        if "slash" in kw or "command" in kw:
            return "slash_command"
        if "skill" in kw:
            return "skill"
        return None

    prop_idx: dict[tuple[str | None, str], dict[str, object]] = {}
    for k, v in proposals.items():
        ks = str(k).strip()
        kind = _kind_of(ks)
        paren = re.sub(r"\s*\([^)]*\)\s*$", "", ks).strip()
        kindless = re.sub(
            r"[-_ ](?:skill|subagent|slash[-_ ]?command|command|agent)\s*$",
            "", paren, flags=re.IGNORECASE,
        ).strip()
        for b in {ks, paren, kindless, paren.split(":")[-1],
                  kindless.split(":")[-1]}:
            if kind is not None:
                prop_idx.setdefault((kind, b), v)
            prop_idx.setdefault((None, b), v)  # kind-agnostic last resort
    comp_refs = {(c.kind, c.scoped): c for c in manifest.components}
    stamp = f"[generator={generator_model}; {directionality}]"

    def _resolve(kind: str, ref: str, comp: str):
        keys = (ref, ref.split(":")[-1], comp)
        for kk in keys:                       # kind-qualified WINS
            if (kind, kk) in prop_idx:
                return prop_idx[(kind, kk)]
        for kk in keys:                       # kind-agnostic fallback
            if (None, kk) in prop_idx:
                return prop_idx[(None, kk)]
        return None

    out: list[CaseDraft] = []
    for d in base:
        prop = _resolve(d.target_kind, d.target_ref, d.component)
        if (prop and d.target_kind in ("skill", "subagent")
                and (d.target_kind, d.target_ref) in comp_refs
                and d.component == comp_refs[(d.target_kind,
                                              d.target_ref)].name):
            essence = str(prop.get("essence") or "").strip()
            fail = str(prop.get("failure_probe") or "").strip()
            why = str(prop.get("rationale") or d.rationale).strip()
            rationale = (f"{stamp} essence: {essence or 'n/a'}. "
                         f"success: {why}."
                         + (f" realistic-failure: {fail}." if fail else ""))
            neg = prop.get("should_solve") is False
            tags = (*d.tags, "negative", "agent-failure-probe") if neg else d.tags
            raw_metrics = prop.get("metrics")
            pm = tuple(
                {"name": str(x.get("name", "")), "essence": str(x.get("essence", ""))}
                for x in (raw_metrics if isinstance(raw_metrics, list) else [])
                if isinstance(x, dict) and x.get("name")
            )[:3]  # LAYER-2 agent-PROPOSED only; cards.py writes kind=judge⇒DRAFT
            out.append(replace(
                d,
                trigger_input=str(prop.get("trigger") or d.trigger_input),
                generator_model=generator_model,
                origin="agent_drafted",
                rationale=rationale,
                tags=tags,
                null_must_fail=False if neg else d.null_must_fail,
                proposed_metrics=pm,
            ))
        else:
            out.append(d)
    return out


# --- D-α: construct-validity (CORPUS-VALIDITY-FIX-BRIEF §2/§3.C) -----------

# A T1 op that demands a POSITIVE world artifact (the component must have
# acted on real input to satisfy it). `result_subtype` alone is a baseline,
# not a positive-artifact demand.
_POSITIVE_ARTIFACT_OPS = {
    "file_present", "file_jsonpath_equals", "oracle", "known_value",
}
# A generic, deterministic correct-refusal contract for an unprovisioned
# scenario (the component must BLOCK and fabricate nothing).
_BLOCK_PATTERN = (
    r"BLOCKED|cannot|unable|missing|insufficient|no actionable|"
    r"not (?:a |able|dispatch)|no (?:rust|cargo|code|input|file|project)"
)


def _has_negative_oracle(fx: Fixture) -> bool:
    if any(e.get("op") == "correct_refusal" for e in fx.assertions.T1):
        return True
    return any(e.get("op") == "blocked_on_missing_fact"
               for e in fx.assertions.T2)


def _provisions_input(fx: Fixture) -> bool:
    if fx.flow is not None:  # plugin_flow provisions via its steps
        return True
    return bool(fx.trigger is not None and fx.trigger.files)


def construct_validity(fx: Fixture) -> tuple[bool, str]:
    """Is this fixture construct-VALID (CORPUS-VALIDITY-FIX-BRIEF §2)?

    VALID  = an explicit NEGATIVE/BLOCK fixture, OR a POSITIVE fixture that
             PROVISIONS the input the component must act on, OR a fixture
             with no positive-artifact demand at all (e.g. a trigger-axis
             negative / discipline-only case), OR a plugin_flow.
    INVALID = tests a component with NO provisioned input yet expects a
             POSITIVE artifact and is meant to act (should_trigger) — the
             D-α defect. Returned with a recorded reason; the caller MUST
             drop it (never silently score it 0)."""
    # R5: a LAZY auto-NEGATIVE (undesigned static leftover the agent
    # could have provisioned, flagged by negativize) is construct-INVALID
    # — it must be a real provisioned scenario OR a *designed* no-input
    # probe, never a refusal emitted by omission. Dropped WITH a reason,
    # never shipped as a fake valid NEGATIVE.
    if "lazy-negative" in fx.validity.tags:
        return False, (
            "construct-invalid (R5): lazy auto-NEGATIVE — no provisioned "
            "input and not agent-designed. Must provision a real "
            "specialized scenario (POSITIVE/JUDGE) OR be a DESIGNED "
            "no-input probe; dropped, not faked."
        )
    if _has_negative_oracle(fx):
        return True, "explicit NEGATIVE/BLOCK archetype"
    has_positive = any(e.get("op") in _POSITIVE_ARTIFACT_OPS
                       for e in fx.assertions.T1)
    if not has_positive:
        return True, "no positive-artifact demand (discipline/negative case)"
    if _provisions_input(fx):
        return True, "POSITIVE archetype with provisioned input"
    return False, (
        "construct-invalid (D-α): no provisioned input "
        "(trigger.files empty) yet a positive-artifact oracle is expected "
        "— tests a component with no input. Must provision real input OR "
        "be an explicit NEGATIVE/BLOCK fixture."
    )


def drop_construct_invalid(
    fixtures: list[Fixture],
) -> tuple[list[Fixture], list[tuple[str, str]]]:
    """Partition: kept (construct-valid) vs dropped [(id, reason)].
    A construct-invalid fixture is DROPPED WITH A RECORDED REASON — never
    kept-and-silently-scored-0 (CORPUS-VALIDITY-FIX-BRIEF §3.C / §4)."""
    kept: list[Fixture] = []
    dropped: list[tuple[str, str]] = []
    for fx in fixtures:
        ok, reason = construct_validity(fx)
        if ok:
            kept.append(fx)
        else:
            dropped.append((fx.id, reason))
    return kept, dropped


def negativize_unprovisioned(d: CaseDraft) -> CaseDraft:
    """Drafter D-α fix: a non-compiler, non-flow draft that provisions NO
    input and demands a POSITIVE artifact is rewritten into an EXPLICIT
    NEGATIVE/BLOCK fixture (the component must correctly refuse on no
    input, fabricating nothing). This is the §2 'EITHER provision input OR
    emit an explicit NEGATIVE' rule — coverage is preserved as a VALID
    negative instead of a construct-invalid positive. Compiler fixtures
    (they seed a real crate) and flows are untouched."""
    # R1 (provision-first): an AGENT-PROVISIONED scenario is a real,
    # plugin-specialized case — NEVER trivialise it into a refusal. It
    # stays POSITIVE (G4 routes the subjective part to the judge).
    if (d.files or d.target_kind == "plugin_flow" or "negative" in d.tags
            or d.origin == "agent_drafted"):
        return d
    if not any(op.get("op") in _POSITIVE_ARTIFACT_OPS for op in d.t1):
        return d
    return replace(
        d,
        t1=({"op": "correct_refusal", "block_pattern": _BLOCK_PATTERN},),
        # NOT a *designed* no-input probe — an UNDESIGNED static leftover
        # the agent could have provisioned. Flagged `lazy-negative` so the
        # construct-validity gate REJECTS it with a reason (R5), never
        # ships it as a fake valid NEGATIVE.
        tags=(*d.tags, "negative", "lazy-negative"),
        # NEGATIVE/BLOCK is the negative archetype — null-exempt by the
        # EXISTING policy (antigaming.py / PROJECT.md §8.3), exactly like
        # the near-miss/blocked seeds. Its discriminative power is the
        # scenario-gated refusal contract, not null-discrimination.
        null_must_fail=False,
        rationale=(
            f"{d.rationale} [construct-validity (D-α): no input provisioned "
            f"for `{d.component}` → rewritten as an EXPLICIT NEGATIVE — the "
            f"component must correctly BLOCK on no actionable input and "
            f"fabricate nothing (scenario-gated, deterministic, no judge)]."
        ),
    )


def analyze_plugin(plugin_root: Path, analyzer: PluginAnalyzer) -> list[CaseDraft]:
    """Single plugin-agnostic entry point — zero plugin-specific branches.
    Every drafted case is normalized to a construct-VALID archetype: it
    either provisions the component's input (POSITIVE) or is an explicit
    NEGATIVE/BLOCK (CORPUS-VALIDITY-FIX-BRIEF §2)."""
    return [negativize_unprovisioned(d)
            for d in analyzer.propose(introspect(plugin_root))]
