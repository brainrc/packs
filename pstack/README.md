# brainrc/pstack

pstack's agent workflows, principles, and verification skills, synced from
[cursor/plugins `pstack/`](https://github.com/cursor/plugins/tree/main/pstack)
at the commit in [`upstream.lock`](upstream.lock). Upstream pstack is MIT,
© 2026 Lauren Tan; this pack keeps that license in [`LICENSE`](LICENSE).

An official [brainrc](https://github.com/brainrc/brainrc) pack: one folder of
[brainrc/packs](https://github.com/brainrc/packs). brainrc installs its skills into every
AI coding tool it manages.

`scripts/sync_pstack.py` fetches the pinned upstream tree, renames skills and agents to
`brainrc-pstack-<name>`, and rewrites links and Cursor-only fields. brainrc refuses a skill
name longer than 64 characters, so upstream `principle-separate-before-serializing-shared-state`
installs as `brainrc-pstack-principle-separate-before-serialize-shared-state`. Run it twice on the same
commit and the tree stays the same. The weekly
[`sync-pstack.yml`](../.github/workflows/sync-pstack.yml) workflow opens a pull request when
upstream moves. It never pushes to `main`.

## Use it

Add it to brainrc's `packs.local.toml`, then run `brainrc apply`. Installing from a folder
of a repo (`subdir`) needs a brainrc release that includes
[#121](https://github.com/brainrc/brainrc/issues/121) (0.8.32 or later). This pack needs a
brainrc release that lists `brainrc/pstack` as an official pack.

```toml
# packs.local.toml
[pstack]
git = "https://github.com/brainrc/packs.git"
ref = "<a tag of brainrc/packs>"
subdir = "pstack"
```

It works beside Gatework, brainrc's default pack: the `brainrc-pstack-` prefix keeps its
skills off Gatework names such as `brainrc-blast-radius`, `brainrc-correct`, and
`brainrc-unslop`.

For every agent in one repository, put the same keys under `[packs.pstack]` in that
repository's `brainrc.toml`.

## What's in it

| Skill | What it's for |
|---|---|
| [`brainrc-pstack-architect`](skills/brainrc-pstack-architect/SKILL.md) | Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /brainrc-pstack-architect, 'architec... |
| [`brainrc-pstack-arena`](skills/brainrc-pstack-arena/SKILL.md) | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /brainrc-pstack-arena, 'arena this', 'thr... |
| [`brainrc-pstack-automate-me`](skills/brainrc-pstack-automate-me/SKILL.md) | Use for "automate me", "create/update/refresh my -mode skill", "turn/capture my preferences or working style into a skill", or wanting agents to follow how t... |
| [`brainrc-pstack-benchmark-checklist`](skills/brainrc-pstack-benchmark-checklist/SKILL.md) | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or act on it. Use when yo... |
| [`brainrc-pstack-blast-radius`](skills/brainrc-pstack-blast-radius/SKILL.md) | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running real code instead of w... |
| [`brainrc-pstack-bro`](skills/brainrc-pstack-bro/SKILL.md) | Restate the last message in plain human language, with no jargon. |
| [`brainrc-pstack-correct`](skills/brainrc-pstack-correct/SKILL.md) | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture first, then types, then a lint whose error names the fix,... |
| [`brainrc-pstack-create-formal-verification-skill`](skills/brainrc-pstack-create-formal-verification-skill/SKILL.md) | Generate a project-local skill that formally verifies the code where a bug costs the most and tests reach the least, in any language, with whichever verifica... |
| [`brainrc-pstack-create-verification-skill`](skills/brainrc-pstack-create-verification-skill/SKILL.md) | Generate a project-local verification skill that drives your app the way a user does — any language, framework, or platform. Use for /brainrc-pstack-create-v... |
| [`brainrc-pstack-figure-it-out`](skills/brainrc-pstack-figure-it-out/SKILL.md) | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or work a human reviews after stepping away. Scale... |
| [`brainrc-pstack-how`](skills/brainrc-pstack-how/SKILL.md) | Use for "how does X work", code walkthroughs before changing something, and placement / ownership / layering questions ("where should this live", "which pack... |
| [`brainrc-pstack-in-your-own-words`](skills/brainrc-pstack-in-your-own-words/SKILL.md) | Restate in your own words what you think the user's goals are and what problem they're trying to solve. Use for /brainrc-pstack-in-your-own-words. |
| [`brainrc-pstack-interrogate`](skills/brainrc-pstack-interrogate/SKILL.md) | Use for "interrogate", "adversarial review", "multi-model review", "challenge this", "stress test this code", "find blind spots", or "tear this apart". Adver... |
| [`brainrc-pstack-ketchup`](skills/brainrc-pstack-ketchup/SKILL.md) | Catch the user up on what changed in this chat since their last message, in plain words and small visuals. List every item waiting on them with what they nee... |
| [`brainrc-pstack-ketchup-video`](skills/brainrc-pstack-ketchup-video/SKILL.md) | Catch the user up like /brainrc-pstack-ketchup, with a short subtitled video of slides for what happened and the waiting calls as text under it. Use for /bra... |
| [`brainrc-pstack-maintain-formal-verification-skill`](skills/brainrc-pstack-maintain-formal-verification-skill/SKILL.md) | Bring a project's formal verification back in line with the code after the code changes: find the commits that touched verified code, update the model, harne... |
| [`brainrc-pstack-maintain-verification-skill`](skills/brainrc-pstack-maintain-verification-skill/SKILL.md) | Periodic pass that keeps a project's verification skill and feature map honest: parallel source readers per feature, one live session driving every feature, ... |
| [`brainrc-pstack-make-bot-ui`](skills/brainrc-pstack-make-bot-ui/SKILL.md) | Use when building a custom UI (page, dashboard, buttons) that should wake a Grok Bot over a webhook, when the user must provide a webhook sender key, or when... |
| [`brainrc-pstack-no-comments`](skills/brainrc-pstack-no-comments/SKILL.md) | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. |
| [`brainrc-pstack-no-prose`](skills/brainrc-pstack-no-prose/SKILL.md) | Audit unstructured agent-facing prose, replace enforceable rules with code, types, lints, and tests, and prune remaining text by blinded ablation. Use for /b... |
| [`brainrc-pstack-poteto-help`](skills/brainrc-pstack-poteto-help/SKILL.md) | Guides users through pstack setup, /brainrc-pstack-poteto-mode, and picking the skill, playbook, or principle for a task. Type /brainrc-pstack-poteto-help wi... |
| [`brainrc-pstack-poteto-mode`](skills/brainrc-pstack-poteto-mode/SKILL.md) | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and verified work. Use for poteto, /brainrc-pstack-... |
| [`brainrc-pstack-principle-attack-the-premise`](skills/brainrc-pstack-principle-attack-the-premise/SKILL.md) | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that ... |
| [`brainrc-pstack-principle-boundary-discipline`](skills/brainrc-pstack-principle-boundary-discipline/SKILL.md) | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, external APIs); trust int... |
| [`brainrc-pstack-principle-build-the-lever`](skills/brainrc-pstack-principle-build-the-lever/SKILL.md) | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod, script, generator,... |
| [`brainrc-pstack-principle-encode-lessons-in-structure`](skills/brainrc-pstack-principle-encode-lessons-in-structure/SKILL.md) | Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, metadata flag, runtime... |
| [`brainrc-pstack-principle-exhaust-the-design-space`](skills/brainrc-pstack-principle-exhaust-the-design-space/SKILL.md) | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase. Build 2-3 competing prototypes and compare side by side... |
| [`brainrc-pstack-principle-experience-first`](skills/brainrc-pstack-principle-experience-first/SKILL.md) | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation convenience; ship fewer polished features over more rough... |
| [`brainrc-pstack-principle-explain-the-number`](skills/brainrc-pstack-principle-explain-the-number/SKILL.md) | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency, or an eval result.... |
| [`brainrc-pstack-principle-fix-root-causes`](skills/brainrc-pstack-principle-fix-root-causes/SKILL.md) | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is l... |
| [`brainrc-pstack-principle-foundational-thinking`](skills/brainrc-pstack-principle-foundational-thinking/SKILL.md) | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors share. Get the data s... |
| [`brainrc-pstack-principle-guard-the-context-window`](skills/brainrc-pstack-principle-guard-the-context-window/SKILL.md) | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents; keep summaries in the main thread, no... |
| [`brainrc-pstack-principle-laziness-protocol`](skills/brainrc-pstack-principle-laziness-protocol/SKILL.md) | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the smallest change that ... |
| [`brainrc-pstack-principle-make-operations-idempotent`](skills/brainrc-pstack-principle-make-operations-idempotent/SKILL.md) | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same end state regardless o... |
| [`brainrc-pstack-principle-migrate-callers-then-delete-legacy-apis`](skills/brainrc-pstack-principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old API in the same wave instead of preserving compat... |
| [`brainrc-pstack-principle-minimize-reader-load`](skills/brainrc-pstack-principle-minimize-reader-load/SKILL.md) | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's head; collapse one-call... |
| [`brainrc-pstack-principle-model-the-domain`](skills/brainrc-pstack-principle-model-the-domain/SKILL.md) | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files. |
| [`brainrc-pstack-principle-never-block-on-the-human`](skills/brainrc-pstack-principle-never-block-on-the-human/SKILL.md) | Apply when tempted to ask 'should I do X?' on reversible work. |
| [`brainrc-pstack-principle-outcome-oriented-execution`](skills/brainrc-pstack-principle-outcome-oriented-execution/SKILL.md) | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth intermediate states w... |
| [`brainrc-pstack-principle-prove-it-works`](skills/brainrc-pstack-principle-prove-it-works/SKILL.md) | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a prox... |
| [`brainrc-pstack-principle-redesign-from-first-principles`](skills/brainrc-pstack-principle-redesign-from-first-principles/SKILL.md) | Apply when integrating a new requirement into an existing design. |
| [`brainrc-pstack-principle-separate-before-serialize-shared-state`](skills/brainrc-pstack-principle-separate-before-serialize-shared-state/SKILL.md) | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structurally only when one sh... |
| [`brainrc-pstack-principle-sequence-verifiable-units`](skills/brainrc-pstack-principle-sequence-verifiable-units/SKILL.md) | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units that each end in a ver... |
| [`brainrc-pstack-principle-subtract-before-you-add`](skills/brainrc-pstack-principle-subtract-before-you-add/SKILL.md) | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and stub references first, then build on the simpler base. |
| [`brainrc-pstack-principle-test-behavior-not-implementation`](skills/brainrc-pstack-principle-test-behavior-not-implementation/SKILL.md) | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behavior breaks and keeps passing wh... |
| [`brainrc-pstack-principle-type-system-discipline`](skills/brainrc-pstack-principle-type-system-discipline/SKILL.md) | Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepresentable, brand sema... |
| [`brainrc-pstack-recall`](skills/brainrc-pstack-recall/SKILL.md) | Reconstruct your recent working context from your own chat history, live state, and the shared record (user reports, prior fixes, incidents), then hand back ... |
| [`brainrc-pstack-reflect`](skills/brainrc-pstack-reflect/SKILL.md) | Mine the active transcript for durable learnings and route each to a concrete edit on an existing skill. Use when the user says reflect. |
| [`brainrc-pstack-reframe`](skills/brainrc-pstack-reframe/SKILL.md) | Teach the expert words for what the operator is building, borrow words from neighboring fields that solved the same problem, then rewrite their description w... |
| [`brainrc-pstack-setup-pstack`](skills/brainrc-pstack-setup-pstack/SKILL.md) | Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule that overrides the ... |
| [`brainrc-pstack-sharpen`](skills/brainrc-pstack-sharpen/SKILL.md) | Make a task deeper, not bigger, then rewrite the prompt. Use for /brainrc-pstack-sharpen. |
| [`brainrc-pstack-show-me-your-work`](skills/brainrc-pstack-show-me-your-work/SKILL.md) | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). Local by default; co... |
| [`brainrc-pstack-statechart`](skills/brainrc-pstack-statechart/SKILL.md) | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report shortest bug paths for TLA+, and plain-English lemma graphs, proof trees, gaps, ... |
| [`brainrc-pstack-swarm`](skills/brainrc-pstack-swarm/SKILL.md) | Fan out N parallel workers, drain them, and return one report. Use for /brainrc-pstack-swarm, 'swarm this', or parallel coverage, races, gauntlets, and explo... |
| [`brainrc-pstack-tdd`](skills/brainrc-pstack-tdd/SKILL.md) | Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bug has an obvious cheap local test target. Skip when the t... |
| [`brainrc-pstack-teach`](skills/brainrc-pstack-teach/SKILL.md) | Explain a body of work plainly so a person actually understands it. Runs the `brainrc-pstack-how` and `brainrc-pstack-why` skills and weaves what they find i... |
| [`brainrc-pstack-technical-writing`](skills/brainrc-pstack-technical-writing/SKILL.md) | Layered brainrc-pstack-technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rules, Global English syntax. Use fo... |
| [`brainrc-pstack-typescript-best-practices`](skills/brainrc-pstack-typescript-best-practices/SKILL.md) | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| [`brainrc-pstack-unslop`](skills/brainrc-pstack-unslop/SKILL.md) | Cut AI tells from any writing. |
| [`brainrc-pstack-why`](skills/brainrc-pstack-why/SKILL.md) | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a cited read on decisio... |

| Agent | What it's for |
|---|---|
| [`brainrc-pstack-poteto-agent`](agents/brainrc-pstack-poteto-agent.md) | Delegate for code-writing and helper tasks spawned during a `/brainrc-pstack-poteto-mode` run. |
| [`brainrc-pstack-comment-sicko`](agents/brainrc-pstack-comment-sicko.md) | Comment-hater spawned by `/brainrc-pstack-no-comments`. |

`brainrc-pstack-poteto-mode` is user-invoked only (`disable-model-invocation`). The other
skills load from their descriptions.

## Cost and permissions

Every session loads about 3305 tokens from this pack: its rules and skill descriptions
(`brainrc tokens` shows the same count). That matches `max_always_tokens = 3305` in
[`pack.toml`](pack.toml). A skill's body loads only when it's used.

It adds two agents, `brainrc-pstack-comment-sicko` and `brainrc-pstack-poteto-agent`,
each inheriting every tool. It adds no hooks, MCP servers, or network domains
([permissions.toml](permissions.toml)).

## Evals

[evals/triggers.toml](evals/triggers.toml) has 60 requests: each model-invocable skill gets
one that should load it, plus a near miss that forbids every skill. brainrc merges them into
`python3 scripts/evals.py triggers` when the pack is enabled. That check needs a model, and
nothing here calls one in CI, so the delta with and without this pack is **unmeasured**.

`brainrc-pstack-poteto-mode` is a slash command, not loaded on its own, so it has no trigger
case that expects it.

## Sources

- Upstream: [cursor/plugins pstack 0.15.51](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack)
- Cursor-to-Claude mapping: [`docs/harness/claude-code.md`](docs/harness/claude-code.md)
- Guide copied from links in `brainrc-pstack-poteto-help`: [`docs/guide/`](docs/guide/)
