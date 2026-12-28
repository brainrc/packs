# Prompts worth copying

Swap in the real paths, skills, and done checks. Informal wording works.

## Understand

- `/brainrc-pstack-poteto-mode read <thread>. restate the underlying issue in your own words, in plain english.`
- `/brainrc-pstack-in-your-own-words <long or messy ask>`
- `/brainrc-pstack-sharpen <the prompt you're about to send>`
- `/brainrc-pstack-reframe <what you're building, in your own words>`
- `/brainrc-pstack-poteto-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `use /brainrc-pstack-how to understand <subsystem>. then use /brainrc-pstack-why to find out why it broke recently.`
- `/brainrc-pstack-recall my work on <topic> from last week, then read <issue>.`
- `/brainrc-pstack-teach me why you implemented it this way and not <other way>. what did you trade off?`
- `/brainrc-pstack-poteto-mode take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `/brainrc-pstack-poteto-mode <symptom>. repro first, then fix and verify.`
- Bug in an app: `/brainrc-pstack-poteto-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.`
- Bug with a cheap test: `/brainrc-pstack-poteto-mode repro <bug> first. if there's a cheap test path, /brainrc-pstack-tdd it. then fix and rerun.`
- Feature: `/brainrc-pstack-poteto-mode add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `/brainrc-pstack-poteto-mode move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.`
- Perf: `/brainrc-pstack-poteto-mode <operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `/brainrc-pstack-poteto-mode prototype a few options for <feature>. take screenshots or videos for me to compare.`
- `/brainrc-pstack-poteto-mode we need <feature>. /brainrc-pstack-architect it first, and answer open questions with prototypes. let me review before proceeding.`
- `/brainrc-pstack-poteto-mode write a tutorial for how i would use <new package> first. then /brainrc-pstack-teach me why it beats the current one.`
- `ask /brainrc-pstack-arena for a second opinion on this thread and our approach.`
- `/brainrc-pstack-poteto-mode turn this design into a plan. small verifiable PRs, each with its own verification steps.`
- `/brainrc-pstack-poteto-mode plan the migration of <library> to <target>. small verifiable PRs. the result must match the original exactly, bugs included.`

## Review and ship

- `/brainrc-pstack-interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` Read the Dropped list too.
- `/brainrc-pstack-no-prose <dir or repo>` audits agent-facing markdown, encodes enforceable rules in code and lints, and prunes the rest by blinded ablation.
- `/brainrc-pstack-create-formal-verification-skill prove <property> holds in <module>, even when <steps> interleave or retry.` After merges or refactors in that code: `/brainrc-pstack-maintain-formal-verification-skill`.
- `/brainrc-pstack-swarm check every package under <dir> against its check script. one worker per package. one report.`
- `/brainrc-pstack-poteto-mode open the pr. small ordered commits, evidence in the description.`
- `/brainrc-pstack-poteto-mode babysit this pr. get it green.` For status only: `/brainrc-pstack-poteto-mode check on pr <number>. anything outstanding?`
- `/brainrc-pstack-poteto-mode land the stack.`

## Away and back

- `/brainrc-pstack-poteto-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.`
- `/brainrc-pstack-show-me-your-work catch me up on what you did last night.` Read its Attention section first.
- `/brainrc-pstack-ketchup` catches you up on this chat since your last message and lists every call that waits on you.
- `/brainrc-pstack-poteto-mode full autopilot on this queue. each item is independent.`
- `/brainrc-pstack-poteto-mode autopilot these changes, but don't merge. i'll land them.`
- `/brainrc-pstack-reflect capture what we learned so the next run doesn't repeat it.` Approve only edits that change a future decision.
- `/brainrc-pstack-bro` restates the last reply in plain words.
