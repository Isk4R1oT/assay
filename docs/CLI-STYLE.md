# assay — CLI style (adopts the Claude Code house style)

> assay's CLI **must** look like it belongs to the Claude Code family. The **canonical, implementation-grade spec is `../../caliper/docs/11-cli-design-system.md`** (researched, [SOURCED]-tagged: terracotta `#d97757` accent, `⏺`/`⎿` grammar, spinner `· ✢ ✳ ✶ ✻ ✽`, rounded faint box-drawing, sentence case, **hard no-emoji rule**, `--color > NO_COLOR > CLICOLOR_FORCE > per-stream IsTerminal` → strip all chrome on pipe/non-TTY). Do NOT duplicate it here (DRY); this file is only the assay-specific application + the conformance corrections.

## House rules (binding, from the canonical spec)

- One accent (terracotta) only on: the `⏺` action bullet, the spinner, the active phase/tool name, the banner glyph. Everything else neutral/faint.
- `⎿` (faint) for sub-results; dimmed secondary lines; ellipsis-truncate.
- Rounded light borders `╭╮╰╯─│`, faint. Sentence case. Terse factual prose.
- **No emoji, ever.** Status uses text/dingbat-free words or the spec's sanctioned glyphs — not `✓ ⚠ ✗ 🚀`.
- Non-TTY / piped / `NO_COLOR` / `--json` → plain ASCII, zero chrome (the scorecard must be greppable).
- One honest measurable headline; `[SOURCED]`/`[INFERRED]` discipline carries to any methodology claim printed.

## assay-specific surface (to be rendered in that style)

- **Banner:** one faint rounded line — `assay 0.1 · <plugin> · real Claude Code (sdk) · <n>×<k>`.
- **Progress:** a determinate batch bar is acceptable (this is a finite eval run, not an interactive wait) but styled per spec — faint track, terracotta fill, single line, erased on completion; the spinner glyph set is used for indeterminate sub-steps (corpus gen, judge calls).
- **Scorecard:** rounded faint panel; tier rows neutral; the headline number + the `trust:` line carry the only accent; failures count is faint; never emoji.
- **`trust:` line:** plain words — `DRAFT` / `PARTIAL (30% stratified)` / `CREDIBLE` / `REFERENCE` — accented term only, with the plain reason in faint.
- **`assay review` cards:** prose, faint frame, the prompt `[a]pprove / [e]dit / [s]kip` in the accent; no emoji.

## Conformance corrections to the current ROADMAP.md mock (indicative, not final)

The ROADMAP §UX scorecard is a *content* sketch, not style-final. Before/at implementation, conform: replace `✓` / `⚠` / `████` / any emoji with the house glyph set + faint/accent roles from the canonical spec; ensure NO_COLOR/pipe → plain; the only accented elements are the headline + `trust:` term. Treat `caliper/docs/11-cli-design-system.md` as the contract; this is a hard check in the Phase-1 honesty gate (ROADMAP step 1.10) and a release gate.
