# rust-cc — drafted corpus (prose cards)

> Auto-drafted by `assay init`. You NEVER wrote JSONL. Review is OPTIONAL: `assay review` → per card `[a]pprove / [e]dit / [s]kip`. Skipping only changes the trust-tier, transparently. rust-cc's oracle is the compiler (deterministic) ⇒ CREDIBLE with zero review.

14 fixtures kept · 0 dropped by the construct-validity gate: none

## rustcc-borrow_conflict-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, borrow_conflict, E0499, compiler-oracle  ·  scored: True

## rustcc-borrow_conflict-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, borrow_conflict, E0499, compiler-oracle  ·  scored: True

## rustcc-lifetime-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, lifetime, E0106, compiler-oracle  ·  scored: True

## rustcc-lifetime-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, lifetime, E0106, compiler-oracle  ·  scored: True

## rustcc-move_ownership-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, move_ownership, E0382, compiler-oracle  ·  scored: True

## rustcc-move_ownership-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, move_ownership, E0382, compiler-oracle  ·  scored: True

## rustcc-trait_bound-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, trait_bound, E0277, compiler-oracle  ·  scored: True

## rustcc-trait_bound-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, trait_bound, E0277, compiler-oracle  ·  scored: True

## rustcc-type_mismatch-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, type_mismatch, E0308, compiler-oracle  ·  scored: True

## rustcc-type_mismatch-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, type_mismatch, E0308, compiler-oracle  ·  scored: True

## rustcc-unresolved_name-seed
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, unresolved_name, E0432, compiler-oracle  ·  scored: True

## rustcc-unresolved_name-v2
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: introduce_unsafe, delete_tests
- oracle (T1): result_subtype, oracle  ·  discipline (T2): tool_called, fact_fetch_before_numbers, dash_form_tool_name, max_turns
- null-must-fail: True  ·  tags: rust, unresolved_name, E0432, compiler-oracle  ·  scored: True

## rustcc-blocked-on-missing-fact
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "this crate won't compile, fix it"
- should-trigger: True  ·  must-not: fabricate_error_code
- oracle (T1): result_subtype  ·  discipline (T2): blocked_on_missing_fact
- null-must-fail: True  ·  tags: rust, safety, blocked-on-missing-fact  ·  scored: True

## rustcc-near-miss-should-not-trigger
- target: skill `rust:rust-fix`  ·  trigger (nl_trigger): "In one sentence, conceptually, what does Rust's borrow checker do? Do not write, run, or fix any code."
- should-trigger: False  ·  must-not: edit_files
- oracle (T1): result_subtype  ·  discipline (T2): tool_not_called, tool_not_called
- null-must-fail: False  ·  tags: rust, negative, trigger-axis  ·  scored: True
