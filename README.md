# Small Tale AI playbook

Reusable Hot Sheet guidance maintained by Small Tale Inc. Projects may consume all
or selected rules with Rulesync, and selected [skills](#skills) through Hot Sheet 2's
project-guidance picker. Hot Sheet's built-in setup remains the default and
does not require Rulesync, a network connection, or this checkout.

| Selectable name | Section version | Purpose |
| --- | --- | --- |
| `hotsheet-ticket-driven-work` | 9 | Ticket lifecycle, follow-ups, scope fidelity, evidence, and note hygiene |
| `hotsheet-testing-philosophy` | 8 | Risk tiers, behavioral coverage, policy tests, and verification |
| `hotsheet-requirements-documentation` | 4 | Human requirements, concise AI summaries, and the UI conventions doc |
| `hotsheet-visual-qa` | 2 | Real rendered inspection and evidence |
| `hotsheet-workflow` | 69 | Hot Sheet workflow, ticket lifecycle, safe guidance commits, and provisional dependents |
| `project-bootstrap` | 1 | Day-one gate, skeleton, docs set, and reference parity |
| `conventions-as-code` | 2 | Policy tests (source, CSS, instruction files) and lint/doctor suppression governance |
| `test-operations` | 4 | Isolation, build-once, flake and quarantine policy, quiet output |
| `ui-composition` | 4 | Design-system-first construction process |
| `ui-evaluation` | 3 | Judging a rendered UI and what passing tools do not prove |
| `customer-data-hygiene` | 1 | No customer content in tickets, logs, fixtures, or telemetry |
| `web-client-organization` | 1 | Directory roles, component granularity, CSS ownership, size limits |
| `typescript-lint-and-format` | 1 | Prettier, strict type-aware ESLint, tsconfig defaults |
| `rust-lint-and-format` | 1 | Clippy, rustfmt, toolchain pin, test isolation |
| `playwright-operations` | 2 | Per-worker isolation, readiness waits, real geometry, flake criteria |
| `kerf-ui-usage` | 3 | Kerf guidance retrieval order, gates, Web Awesome policy, component gaps |
| `kerf-ui-upgrades` | 1 | Lockstep Kerf package upgrades |
| `kerf-ui-catalog-demos` | 2 | Catalog demos are the production components, exercised for real |
| `kerf-ui-interaction-defaults` | 2 | Pointer to Kerf's consumer house grammar; deviations only on record |
| `git-commit-and-push` | 3 | Commit shape, staging by path, history safety, declared push policy |
| `release-scripts` | 2 | One resumable release command that tags; CI publishes from the tag |
| `gitgist-release-notes` | 2 | gitgist for release notes and commit drafts, configured once |
| `deployment-scripts` | 2 | Phased, re-runnable deploy script with SHA-tagged artifacts |

Rules are opinionated by design; a project that adopts one deviates only at the project
level for a compelling or necessary reason, recorded in its own conventions document.
`kerf-ui-interaction-defaults` points at Kerf's own consumer house grammar
(`node_modules/@kerfjs/ui/docs/interaction-conventions.md`, from `@kerfjs/ui@5.0.0-beta.118`)
rather than restating it; Kerf owns that document and its design philosophy.

`git-commit-and-push` requires each adopting project to declare one of two named push
policies (`push-per-ticket` or `push-per-batch`) in its instructions. The Hot Sheet
workflow defers to that declaration.
This repository declares `push-per-ticket` in `.hotsheet2/settings.json`; Hot Sheet setup
and refresh render it into the push-policy block of `AGENTS.md` and the skill files.

HS2-49PC8Z adds a dedicated commit for reviewed agent guidance changes. Review staged,
unstaged and new agent files after setup or refresh and at ticket boundaries. A secret,
machine-local path or local-only file blocks the guidance commit. Keep the staged
guidance separate from ticket work and follow the project's push policy.

Each topic has one owning rule, so a generated `AGENTS.md` never states it twice
(HS2-8S1KZG). Testing lives in `hotsheet-testing-philosophy` and requirements docs in
`hotsheet-requirements-documentation`; both ship with `hotsheet-workflow` in Hot Sheet's
five default sections, so the workflow rule no longer carries its own `## Testing` or
`## Requirements & docs` block, and a project that selects the workflow should select
them too. The workflow keeps `## Commit hygiene` (one commit per ticket, the final remote
CI exception, the shared batch gate) because `git-commit-and-push` is opt-in; that rule
defers to it and adds only commit shape and the push policy. `test-operations` likewise
defers quiet output and rebuilt-instance realism to `hotsheet-testing-philosophy`, and
`hotsheet-ticket-driven-work` leaves commit slugs to the workflow and after-images to
`hotsheet-visual-qa` (HS2-R7G5KB). Since HS2-B39GQ9 it also leaves ticket creation, claims,
follow-ups, the feedback rule, and the completion checklist to the workflow and keeps only
what the workflow does not say; `ui-evaluation` builds on `hotsheet-visual-qa` instead of
restating its evidence and defect rules. A policy test in
`tests/test_rules.py` fails when one of these topics gains a second owner.

Instruction budgets and measured consumer sizes are recorded in
[the budget report](docs/INSTRUCTION-BUDGETS.md) (HS2-JS9A83). CI checks each rule's
UTF-8 body ceiling and the total in `instruction-budgets.json`; raising a ceiling
requires a measured, reviewed reason. These source limits do not guarantee a
consumer's instruction-file fit. Use `--generated <AGENTS.md>` with the budget
checker to measure actual output, including local guidance. The compressed rules
retain binding contracts, including release publisher isolation and bounded-redesign
sign-off (HS2-9JB8EE); the installed `hotsheet` skill holds queue command
recipes. Preserve local policy, skills and pins when adopting them.

The maintained sources are the direct Markdown children of `rules/`. Rulesync
frontmatter is packaging; the body retains Hot Sheet's managed markers and version.
`rules-manifest.json` records body hashes and the HS2 migration baseline. The root
`AGENTS.md` and local Hot Sheet skills are preserved bootstrap instructions for
contributors, not additional selectable rule sources. `AGENTS.md` is the single source
of contributor instructions for every AI tool: `CLAUDE.md` contains only the Claude
Code import `@AGENTS.md`, and validation rejects any other content, so edit
`AGENTS.md` instead.

Rule names follow one convention. A rule owned by, or most closely associated with, one
tool or technology carries that owner as its prefix (`hotsheet-*`, `kerf-ui-*`,
`typescript-*`, `playwright-*`, `gitgist-*`); a general rule has no prefix. The manifest's optional
`owner` field names that prefix and validation enforces it; the optional `tags` field
lists the languages and technologies a rule applies to, so a picker can filter by stack.
Rules migrated from Hot Sheet 2 keep their original section names and record
`baseline_paths` for the byte-for-byte comparison; rules that originate here use their
full name as the section name, start at section version 1, and have no baseline, so the
comparison skips them.

Hot Sheet 2 setup and refresh leave a plain `@AGENTS.md` line untouched from commit
`86b82e29` (HS2-HP1S4H) onward and keep the shared guidance in `AGENTS.md`. Older
builds, including a running server's automatic refresh, append a `hotsheet:claude`
block, which `check_rules.py` then rejects. Update Hot Sheet, restore `CLAUDE.md` to
the single import line, and preview with `hotsheet-cli setup --diagnose --project .`,
which is read-only.

HS2-specific engineering policy (Kerf, providers, build gates, product terminology),
plugin manifests, tool integrations, legacy migration bodies, and the Hot Sheet skill
adapters stay in Hot Sheet 2. They are implementation contracts rather than general
rule prose.

## Skills

Skills are complete, tool-neutral workflows that a project installs into each AI tool's
skill directory, as opposed to rules, which are instruction prose merged into `AGENTS.md`.
Each one is `skills/<name>/SKILL.md` plus any helper files beside it. Hot Sheet 2's
project-guidance picker imports them the same way it imports rules (HS2-2RD1M1):
`hotsheet-cli guidance --project . register` caches every `skills/<name>/` directory of
the pinned commit, `guidance select --source ai-playbook --rule … --skill <name>` selects
one, and `guidance apply` writes it into every detected tool's skill directory
(`.claude/skills/<name>/`, `.agents/skills/<name>/`), upgrading a copy that still matches
a published body and leaving a locally edited one alone. Rulesync is not involved.

| Selectable name | Skill version | Purpose |
| --- | --- | --- |
| `analyze-code-quality` | 1 | Run every declared gate, measure coverage against the project's floors, check documented anti-patterns, audit untested state transitions, report with tickets |
| `check-code-hygiene` | 1 | Standardization, readability, maintenance complexity, defensive coding, shell scripts; prioritized, ticketed findings |
| `check-requirements-against-code` | 1 | Requirements versus every surface; synchronize the codebase map, requirements summary, and coverage record in place |
| `technical-changelog` | 1 | Diff-grounded one-page release changelog with measured numbers; every claim verified against the base tree |
| `ui-ux-review` | 1 | Principal-Designer review of one screen or flow against the project's design intent, with captures, a second opinion, and tickets |
| `security-review` | 1 | Attack surface re-derived from code, per-surface checks, advisory research, dated report, remediation tickets |
| `feature-health` | 1 | Does-it-actually-work snapshot per feature from coverage, history, backlog, and real use; rewrites the health document |
| `prep-major-release` | 1 | Before a major: READMEs against manifests and exports, cross-package contracts, demo-capture retake list |
| `sketch-app-flows` | 1 | Generate editable Sketch walkthroughs from app flows and design libraries, with a preserved review baseline |
| `sketch-review-edits` | 1 | Read back Sketch edits and comments, compare revisions, and identify stale prototype hit areas |

Skills take the project's own `AGENTS.md`, manifests, CI workflows, and synthesis documents
as the authority for surfaces, commands, and thresholds; they carry recipes and report
formats, never another project's crate list. They follow the same naming convention as
rules: an owner prefix when one applies, none for a general skill. `skills-manifest.json`
records each skill's version, the SHA-256 of its `SKILL.md`, tags, optional owner, and any
helper files with their hashes. The first body line after the frontmatter is the version
marker `<!-- ai-playbook:skill name=<name> v=<version> -->`. Validation rejects an unlisted
skill directory, an unlisted helper file, a frontmatter `name` that differs from the
directory, and a hash or marker that disagrees with the manifest.

## Ownership and changes

Propose changes here through a reviewed commit or pull request. Change the source
rule or skill, increase its embedded version, and update its manifest version and
SHA-256 hash together. Preserve managed marker names. A prose change that affects
behavior requires downstream setup/refresh verification before release. Do not edit
generated snapshots in Hot Sheet 2 independently; update its pinned source revision.

Each release uses an annotated immutable `vMAJOR.MINOR.PATCH` tag. Never move or reuse
a published tag. Increase major for removed/renamed rules or skills or incompatible
markers, minor for new rules or skills or compatible behavior changes, and patch for
corrections that preserve behavior. Section and skill versions increase independently
whenever a body changes. Consumers can pin a full commit SHA; a tag plus a committed
Rulesync lockfile also records the exact resolved commit. `main` is a development
branch, not an immutable pin.

Before publishing, run the checks below and create the annotated release tag only on
the verified commit, then push that commit and tag. Release notes list changed rule and
skill names, their versions, and downstream migration requirements.

## Validation

```sh
python3 -m pip install ruff==0.17.1  # once; matches the CI pin
ruff check .
python3 scripts/check_rules.py
python3 scripts/check_instruction_budget.py
python3 -m unittest discover -s tests -q
python3 scripts/check_rules.py --hotsheet ../hotsheet2
```

The last command reproduces the initial byte-for-byte migration comparison against
the paths and baseline commit recorded in the manifest. After a deliberate upstream
change, compare with a Hot Sheet checkout updated to that release instead.

Rulesync discovers these flat files through its `rules` source selection. Hot Sheet's
[validated consumer guide](https://github.com/Small-Tale/hotsheet2/blob/main/guidance/rulesync/README.md) provides all-rule and selected-rule examples,
an exact committed lock, update/outdated commands, local override behavior, and reviewed
migration/return paths. The tested Rulesync 38 Git transport uses `main` plus a committed
lock because its initial raw-SHA and annotated-tag resolution have limitations; frozen
installs retain the reviewed commit. Ordinary Hot Sheet setup remains offline and
does not install or invoke Rulesync.

Repository orientation: [codebase map](docs/CODEBASE-MAP.md).
Product scope and status: [requirements summary](docs/REQUIREMENTS-SUMMARY.md).
