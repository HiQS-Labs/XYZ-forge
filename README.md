# XYZ Forge

**A local-first engineering operations system for running AI coding agents as a workforce.**

XYZ Forge coordinates several AI coding agents — Claude Code, Codex, `agy` (Google's Antigravity
CLI), and others — working on the same repositories, and it carries the surrounding machinery an
unattended agent run actually needs: specified work, collision-free lanes, verification gates, and a
receipted record of what happened.

**Try Forge without installing it.** [Pick one of five workflows](docs/portable-workflows.md) and paste a prompt into your usual AI chat.

It started as a coordination kernel. It has become the loop around it:

```
capture → rate → plan → preflight → execute → gate → land → record
```

Every stage is a CLI verb or a skill, every artifact is on your disk, and no stage requires a
server, an account, or an API key for the coordination layer itself.

> **Safety and warranty:** XYZ Forge is provided **"AS IS," without warranty**, under the applicable
> license. Coding-agent automation is inherently risky: models may choose commands through their own
> runtimes and safety controls, outside the intended harness workflow. XYZ Forge cannot guarantee
> model behavior or data integrity; maintain tested, independent backups and follow industry-standard
> backup and recovery practices.

---

Claude consult and relay support explicit subscription checks and native reasoning effort.
See [Claude setup](relay-automation/README.md#claude-subscription-mode) for restricted
consult reads, supported CLI versions, and failure diagnostics.

## Status: Beta, single-operator, moving fast

Be clear-eyed about what you are adopting.

| | |
|---|---|
| Age | Current history rooted 2026-08-15 after a 2026-09-02 reset; the project predates it (archival tag `bash-final-2026-07-28`) |
| Release tags | No release tags — two archival tags only; versions are tracked in an internal ledger, not published ([#452](https://github.com/HiQS-Labs/XYZ-forge/issues/452) tracks adopting them) |
| Primary operator | One, with a small collaborator set; most commits are agent-authored |
| Test suite | ~350 registered suites (count drifts weekly); `npm run test:unit` is a 14-case, sub-second kernel check |
| Gates | Local pre-push gate plus hosted CI on `main` and `development` |
| Runtime | Python by default since the `XYZ_PYTHON` flip; frozen Bash twins remain as a fallback |
| Known-weakest area | The frozen Bash fallback paths, and Python static analysis (there is none) |

This is software that has been used hard by its author against real repositories and has the scar
tissue to show it — several guards in this repo exist because an earlier version destroyed work.
That is a point in its favor and a warning at once. **Run it on a branch. Keep independent backups.**

---

## Prove the kernel works — 60 seconds, no accounts

Tested on **Node 18+**; requires **git**.

```bash
npm install                # two parser deps used by the test tooling
npm run test:unit          # ~1s — 14 kernel unit tests
```

Then, if you intend to contribute:

```bash
bash githooks/install.sh   # ONCE PER CLONE — wires the pre-push gate
./validate.sh              # the full suite (see the timing note)
```

`./validate.sh` runs the whole registered suite, no accounts or API keys required. **Budget 5–10
minutes** in parallel mode; below 4 cores it forces sequential and takes considerably longer. Run
`./validate.sh --print-mode` to see which mode your machine picks and why.

> **⚠️ Run `validate.sh` un-sandboxed.** Under Claude Code's default Bash sandbox — or any sandboxed
> agent harness — the suite prints **nothing for several minutes** and then fails, because its
> `mktemp -d` scratch directories are blocked. It looks like a hang, not a permissions error, and it
> is this repo's single most common false alarm. Turn the sandbox off for this command (`/sandbox` in
> Claude Code) before concluding anything is broken.

**The pre-push hook is a correctness requirement, not optional setup.** It lives in `.git/hooks/`,
which does not travel with a clone, so a fresh clone is ungated until you install it. One install
covers every branch and linked worktree of that clone. Check any time with
`bash githooks/install.sh --check`.

---

## What you actually get

### 1. The kernel — `tick`

A dependency-free Node CLI over an append-only event log at `.tick/events/`. Agents take
**path-scoped claims** serialized by an `O_EXCL` lock, so two agents editing overlapping paths
serialize instead of racing. Projection folds events into `.tick/STATE.md`. No server, no remote, no
per-event network traffic.

Source: [`bin/tick`](bin/tick), [`src/`](src). Tests: [`test/`](test).

*Known limit:* there is no stale-lock detection yet. A hard kill mid-claim leaves a lock that must be
removed by hand — see the note at the top of [`src/lock.js`](src/lock.js).

### 2. The execution layer — relay, swarm, marathon

Headless turns driven through each agent's own CLI, one turn at a time, with containment enforced by
a shared core ([`relay-automation/relay-turn-lib.sh`](relay-automation/relay-turn-lib.sh)):

- a **path allowlist** per turn, tightened further for reviewer turns
- **worktree isolation** by default under the driver — the agent writes to a throwaway worktree and
  only allowlisted files are copied back
- a **commit-bypass guard** that resets the repo if an agent commits mid-turn
- a **wall-clock watchdog**, and **typed exit codes** so a timeout is never mistaken for a defect
- **no pushes, ever**, from a turn shim

Four execution modes, in increasing order of autonomy:

| Mode | What it does | Needs |
|---|---|---|
| **Consult** | One question fans out to two models in parallel, isolated copies, answers reconciled. Advisory; nothing is modified. | This repo |
| **Relay** | Producer builds, Reviewer critiques, they hand off until the artifact converges. | This repo |
| **Swarm** | Multiple agents work concurrently on disjoint, path-scoped lanes. | Separate clones per automated runner |
| **Marathon** | A queue of preflighted work runs unattended, gated at every phase boundary. | The governance layer below |

Start at [`relay-automation/README.md`](relay-automation/README.md). Live turns need each agent CLI
installed and authenticated first.

Two marathon knobs worth knowing before the first unattended run: headless builders default to
subscription-billed `codex`/`agy`; `--builder claude` remains an explicit operator choice.
Claude also supports [account-validated subscription mode](relay-automation/README.md#claude-subscription-mode)
for native consult, standalone relay review, and builds. Relay turns default by role (GH-1427):
builders $3.00 / 40 turns, reviewers $1.50 / 20 (`CLAUDE_MAX_BUDGET` / `CLAUDE_MAX_TURNS` override both);
the budget is an API budget, not a subscription quota guarantee. A target repo with known
pre-existing test failures can pass `--pre-advance-baseline <rc>` (or `MARATHON_GATE_BASELINE=<rc>`)
so the gate tolerates the existing exit code while still halting on regressions.

### 3. The operations layer — the part that made this a lifecycle system

This is the half that grew, and the half worth explaining plainly.

Unattended agents fail for boring reasons: the work was under-specified, two lanes collided, a gate
never ran, or nobody can tell afterward what actually landed. Each of those failures produced a
durable surface here:

| Surface | Answers |
|---|---|
| **Issue-first intake** — GH issue → capture doc → parked ledger row | "Is this work written down anywhere?" |
| **Scored backlog** — `pri` / `sev` / `appeal` / `effort` ratings | "What should run next, and why that?" |
| **Wave planner** — exact write-set intersection, zone caps, dependency gating | "Can these lanes run together without colliding?" |
| **Preflight** — freshness probes, already-landed detection, readiness verdict | "Is this specified well enough to run while I sleep?" |
| **Verification gates** — a gate must be able to *start* before turn 1, with CPU/wall/RSS caps | "Did anything actually prove this works?" |
| **Release ledger**, the Product Release System ([PRS](RELEASES-DB-FAQS.md)) — SQLite + a git-mergeable SQL dump, receipted writes | "What did we promise, and what shipped with evidence?" |
| **Doc governance (PDDA)** — frontmatter, status tables, ledger coverage | "Can an agent resume this work tomorrow from the docs alone?" |
| **HQ** — multi-repo resolution, capability tiers, previewed writes | "Do that, for project Acme, from wherever I am" |
| **~50 skills** | Reusable procedures for all of the above |

Two design commitments hold this together:

- **Machine-readable boundaries.** State crossing a subsystem boundary travels as a schema-stamped
  JSON artifact with explicit nulls — never parsed out of logs or prose. See
  [`MACHINE-CONTRACTS.md`](MACHINE-CONTRACTS.md).
- **Deterministic before advisory.** Anything expressible as a regex, schema, or file check is
  checked deterministically and may block. LLM review may warn, rank, or propose — it may never
  block.

### 4. Docs as runtime state

The doc governance is not project-management paperwork. Agent work has to be **stoppable, resumable,
and handed off from `PROJECT/**` alone** — so the doc tree is serialized machine state, and drift
between docs and code is a defect rather than untidiness. That is why the checks have teeth and why
"done" means the suite is green *and* the doc contract holds.

---

## Flywheel - Beta

Flywheel connects task intake, queued execution, independent review, landing, and
continuation to the next eligible task through the existing Forge workflows.
It coordinates those workflows with bounded recovery and recorded evidence;
it does not add another runner or queue.

- **[flywheel](skills/2-daily/flywheel/SKILL.md)** coordinates the delivery cycle,
  using Jog, relay review, and merge-cleanup within their existing authority.
- **[conveyor](skills/1-hourly/conveyor/SKILL.md)** prepares existing issues for
  execution; **[idea](skills/1-hourly/idea/SKILL.md)** captures new requests as
  admission-ready issues.
- **[close-the-loop](skills/2-daily/close-the-loop/SKILL.md)** recovers unfinished
  commitments; **[todo-list](skills/2-daily/todo-list/SKILL.md)** drives follow-through
  with the existing Handsfree continuation workflow.

Real fixes have been built, independently reviewed, and landed through this work.
**Beta limitation:** two useful tasks advancing end to end without intervention
remain unproven. Admission mismatches, reviewer capacity, and coordination overhead
have required agent assistance; a successful delivery is not proof of unattended operation.

## Scope — what this is and is not

The canonical product purpose is in [Guiding Principles](GUIDING-PRINCIPLES.md#purpose); this section
explains that scope for operators.

**It is:** a local-first operations system for a small number of humans directing a larger number of
agents across their own repositories. Agents decide within policy; the operator holds decision
authority for data integrity, system reliability and the other boundaries R3 lists in
[#1328](https://github.com/HiQS-Labs/XYZ-forge/issues/1328) (see `GUIDING-PRINCIPLES.md` Purpose and
`AGENTS.md` Semi-autonomous work). Every write path
of consequence previews first or requires an explicit gate.

**It is not application lifecycle management.** There is no multi-user identity, no role-based access
control, no SSO, no cross-team capacity planning, no compliance certification, and no traceability
matrix for regulatory submission. Those require multi-user, server-backed, permissioned state, and
**local-first is a deliberate constraint here, not a missing feature.** If you need Polarion or Azure
DevOps, you need Polarion or Azure DevOps.

**It is not, yet, a spec-generation system.** XYZ Forge has no structured intake → spec → PRD →
project-plan generator of its own. The machinery underneath *assumes* specified work — PDDA's doc
lifecycle expects a capture doc with a why, phases, and a verification contract, and preflight grades
readiness against exactly that — but nothing here authors the spec. Writing it is left to the
operator and the LLM working with them; `/idea` and `/triage` are thin front doors that scaffold the
capture doc and synthesize a first-pass "why," not a rigid intake pipeline. If you want prompt-to-spec
generation, adjacent tools cover it — GitHub Spec Kit for spec-driven flows, Task Master for
PRD-to-task breakdown — and their output can land in `PROJECT/1-INBOX/` as a capture doc.

---

## Governance within Forge

XYZ Forge owns **PDDA**, its document-governance subsystem in `utils/pdda/`.
Install governance into a target with `bash utils/pdda/pdda-install.sh /path/to/repo`.
No separate PDDA clone is required; governance remains optional for Consult/Relay.
The [historical PDDA repository](https://github.com/Hypercart-Dev-Tools/pdda) retains prior history.
[Migration and archive gates](docs/PDDA-MIGRATION.md) describe the cutover.

The relationship is not symmetrical, and earlier versions of this README stated it less directly:

- **Consult and Relay need only this repo.** No governance structure is required; preflight against a
  plain document degrades every doc-shaped check to advisory and still reaches a verdict.
- **Swarm and Marathon effectively require PDDA.** `hq fire` refuses any repo that is not Tier A
  (PDDA **and** a vendored XYZ install), and the wave planner cannot rank a backlog it cannot read.
  PDDA is a prerequisite for the unattended path, not an optional enhancement.

The dependency runs one way only: the harness reads governance structure; PDDA never calls the
harness. [`PROJECT/PDDA.md`](PROJECT/PDDA.md) is the shared document contract maintained here; distribution changes follow [XYZ’s sync review policy](PROJECT/PDDA-SYNC-POLICY.md).
The constitution, anti-scope and mode guide are locally maintained PDDA-layer documents inherited
from XYZ’s predecessor, not a blanket limit on XYZ’s product. The sync review policy is XYZ-owned
and binding. [ROUTER’s role split](ROUTER.md#role-split) identifies their specific authority.
XYZ’s canonical product purpose and principles live in
[`GUIDING-PRINCIPLES.md`](GUIDING-PRINCIPLES.md#purpose); its behavioral rules live in
[`AGENTS.md`](AGENTS.md).

---

## Install

### Into another repo — the kernel only

```bash
./install.sh ../my-app/xyz-tick --repo ../my-app
```

Copies the `tick` runtime and records the install in a machine-local registry at
`~/.config/xyz/registry.tsv` (never committed).

### Into another repo — the full harness

```bash
bash relay-automation/xyz-vendor.sh /path/to/target
```

Vendors the harness under `.xyz/` in the target repo. **Note:** the harness alone leaves that repo at
HQ Tier C, which cannot be dispatched to. For the unattended path you also need PDDA installed at the
target's root — see [`skills/4-occasional/vendor-stack/SKILL.md`](skills/4-occasional/vendor-stack/SKILL.md) for the two-step
flow. To refresh that `.xyz/` copy later, use [`/re-vendor-xyz`](skills/4-occasional/re-vendor-xyz/SKILL.md).

### Skills

`skills/` is grouped by how often a skill is used — `1-hourly/`, `2-daily/`, `3-weekly/`, `4-occasional/` —
so a directory listing reads as a usage map; the tier contract is in [`skills/README.md`](skills/README.md) and the
per-skill index in [`ARCHITECTURE.md` → Skills Index](ARCHITECTURE.md#skills-index).

Claude Code only scans `~/.claude/skills/`, so skills must be symlinked in once per machine:

```bash
bash skills/1-hourly/relay-xyz/install.sh     # the relay driver — start here
bash skills/2-daily/hq/install.sh            # multi-repo command center
bash skills/2-daily/agent-chorus/install.sh  # multi-session discussions
```

On a machine that runs the Skills Army HQ collection (`skills/3-weekly/skills-army-hq`), skip these: the
collection owns those symlinks and deploys every skill at once. An installer now refuses to
replace a live link it does not own (GH-678), so running one there is a no-op with a message.

---

The gate toolchain requires **Python >=3.10**. Install `PyYAML`, `pytest`, `requests`, and the
pinned `mypy` toolchain with `python3 -m pip install -r requirements-dev.txt`. The existing Python
layer runs mypy against the scoped `mypy.ini` configuration.
If the gate reports an environment fault, use the prepared gate-toolchain venv:
`PATH="$HOME/.cache/xyz-forge-test-venv/bin:$PATH" bash validate.sh` (retain your gate arguments).
When `python3` on PATH fails that toolchain probe and the venv passes the same probe, the gate puts the venv first on PATH for that run and prints one line saying so (GH-1627); otherwise the fault and this remedy stand. A healthy `python3` is never replaced. The gate does not install Python or create this venv automatically.

## Hardware sizing for unattended runs

**Recommended minimum: 16 GB RAM** for the serial `marathon.sh --plan` route. That covers one builder
and its gate running serially with normal host reserve; it does **not** support per-lane parallel
dispatch.

| Host RAM | Supported path |
|---|---|
| 16 GB | Serial only |
| 24 GB | Serial; small parallel wave after manual budgeting |
| 32 GB | Serial; per-lane parallel dispatch after manual budgeting |
| 64 GB | Wider parallel dispatch, still not an automatic width limit |

Measured: on a **32 GB M1 Max**, 138 samples at 10-second intervals with a builder, a reviewer, and
three pytest gates active showed a serial marathon at **2.19 GB average, 2.26 GB peak**. Budget
**1.5–2 GB per concurrent lane**, then add your target repository's own test-suite memory — an
unbounded term you must supply — plus host reserve.

Per-gate containment (wall clock, CPU, RSS) is enforced and kills an over-budget gate; a killed gate
exits **108** and escalates distinctly, so a runaway is never triaged as a defect. **Host-aware wave
sizing remains the operator's responsibility** — the guard does not inspect host RAM or clamp wave
width.

---

## Recovering from an interrupted run

```bash
bash relay-automation/marathon-recover.sh /path/to/target-repo
```

A read-only report over phase records, the tick log, and reachable commits. An **UNGATED COMMIT**
means a phase landed a commit without an approval event: treat it as unverified, and re-run the gate
or revert before trusting it. A stale driver lock (`.git/relay-driver.lock` left by a killed
run) self-heals on the next `marathon.sh` / `relay-drive.sh` start; a LIVE lock means another driver is still running
in this clone — do not delete it.

---

## Where to go next

| You want to | Read |
|---|---|
| Understand the architecture | [`ARCHITECTURE.md`](ARCHITECTURE.md) |
| Work *on* this repo as an agent | [`ROUTER.md`](ROUTER.md), then [`AGENTS.md`](AGENTS.md) |
| Know why it's built this way | [`GUIDING-PRINCIPLES.md`](GUIDING-PRINCIPLES.md) |
| Run a relay or marathon | [`relay-automation/README.md`](relay-automation/README.md) |
| Operate it day to day, glossary, FAQ | [`HOW-TO-USE.md`](HOW-TO-USE.md) |
| Understand cross-subsystem contracts | [`MACHINE-CONTRACTS.md`](MACHINE-CONTRACTS.md) |
| Merge the release ledger safely | [`RELEASES-DB-FAQS.md`](RELEASES-DB-FAQS.md) |
| Use git worktrees with this | [`WORKTREE-SAFETY.md`](WORKTREE-SAFETY.md) |
| Pick a skill for a job | [`ARCHITECTURE.md`](ARCHITECTURE.md) → Skills Index |
| See supported models and harnesses | [`HARNESS-MODELS-REGISTRY.md`](HARNESS-MODELS-REGISTRY.md) |

Project site: <https://hiqs-labs.github.io/XYZ-forge/>

## License

Separately licensed third-party skill bundles retain their own terms; see [worth-it NOTICE](skills/3-weekly/worth-it/NOTICE) and its accompanying license.

AGPL-3.0-only. A commercial license is available — see
[`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md).
