---
title: "GH-1977: default ephemeral local Docker probes and calibration hardening for --super review"
status: Planned (awaiting Codex plan QA)
created: 2026-12-21
updated: 2026-12-21
owner: operator (via /start-task)
gh_issue: 1977
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1977
doc_type: feature
effort: 2
complexity: 3
risk: 3
phases: 1
ratings_provisional: true
branch: feat/XYZ-forge-gh1977-super-docker-hardening-2026-12-21
non_goals:
  - New daemons, wrapper scripts, CI runners, test suites or validate.sh registry entries (GH-831)
  - Running PR-controlled Compose or Dockerfiles, or any implicit image pull or build
  - A general Docker janitor (no prune; nothing without the xyz.super.review=1 label is touched)
  - Default Docker probes in Stage 2, or outside --super; browser, service or queue orchestration
  - Any change to Slow Path policy, receipt format, receipt parser, human gates or merge-cleanup
  - Embedding consumer-repository image names or schemas, or querying live production or warehouse systems
goal: >
  Make bounded, cached-image-only, ephemeral local DB probes default-on in --super Stage 1 and Stage 3
  behind a container safety rail, and fold the calibration #1–#3 hardening rules into review-code-xyz
  and its review-pr-xyz wrapper, as Markdown-only edits to those two SKILL.md files.
---

# GH-1977 — `--super` ephemeral Docker probes and calibration hardening

## Status

| What was just completed | What's next |
|---|---|
| Intake, rating (`70/65/50/65`), recon at base `a73124880da156752c66f3969114d39cb64ca790` and this plan. No skill file has been edited. | Codex plan QA. After approval only: accepted start, attempt booking, then the implementation list below. |

## Quad Concepts

- Migration and FK defects get approved from code reading → cached-image DB probes run by default in `--super` Stage 1 and 3.
- Ad-hoc containers can run untrusted input or pile up on the host → one safety rail for every review mode.
- Calibrations showed over-graded, clock-blind and silent-drop misses → small rule edits at the existing anchors.
- A skipped probe can look like a pass → failures are Unknowns, and a gating Unknown blocks the Slow Path receipt.

## Task metadata and rating (2026-12-21)

- **Issue:** [#1977](https://github.com/HiQS-Labs/XYZ-forge/issues/1977) and its
  [consult dispositions comment](https://github.com/HiQS-Labs/XYZ-forge/issues/1977#issuecomment-7923313981).
- **Checkout Manifest ID:** `GH-1977-start-task` (private handoff state).
- **Ledger read-back:** `rmi-01MAD1DPA70FTFVJKXTZ7VYDY4`, `rated 70/65/50/65`, no `ovr`.

| Axis | Score | Rationale |
|---|---|---|
| `pri` | 70 | Operator-requested. It tightens the review that decides whether Critical changes land, while the calibration pilot is still collecting data. |
| `sev` | 65 | A missed defect (destructive rollback, stale-clock acceptance, silently dropped control) can reach users, but human gates still apply and nothing here is an active crash or corruption in the harness. The new container use adds host-safety exposure that the rail must bound. |
| `appeal` | 50 | Neutral. The operator gave no appeal value. |
| `effort` | 65 | Two Markdown files, but the wording grants execution behavior, so it needs independent review, a Docker smoke and behavioral red controls. |

**Impact:** every `--super` run in Forge, the mini distribution and vendored overlays after re-vendor.

**Recurrence** (windows 2026-12-07..2026-12-21 and 2026-11-23..2026-12-06, from an issue search for the two
review skills; batch and plan issues excluded; not an exhaustive audit):

- Recent: three review-protocol gap issues (#1874, #1924, #1937) and three calibration data points in
  [#1952](https://github.com/HiQS-Labs/XYZ-forge/issues/1952) (two on 2026-12-18, one on 2026-12-21).
- Preceding: five review-protocol gap issues (#1587, #1787, #1788, #1789, #1799).
- **Trend: not shown to be rising.** `--super` shipped on 2026-12-16 (#1938), so the calibrations have no
  earlier window. Three samples do not establish rates or equivalence to human review.

## 1. Observed problem

See the issue for the full statement. In short: `--super` has no container protocol, and calibrations
#1–#3 exposed four rule gaps (reachability before blocking, static instead of dynamic probes, no
omission check, fix-widening and live-check boundaries).

## 2. Recon and prior art (base `a73124880`)

`python3 utils/py/prior_art_recon.py --query "review-code-xyz super docker"`: 0 open PRs, 0 merged PRs in
30 days, one matching issue (#1977), 0 matching helpers, 0 roadmap items.

**Existing subsystem being extended:** `skills/2-daily/review-code-xyz/SKILL.md` is the canonical engine;
`skills/2-daily/review-pr-xyz/SKILL.md` wraps it report-only by reference. The only writers touched are
these two files and, through its CLI, the RELEASES ledger.

| Anchor | What is there |
|---|---|
| `review-code-xyz` `:11` | Argument hint; no opt-out. |
| `review-code-xyz` `:152` | Rollout and rollback; covers removed controls only where recovery docs use them. |
| `review-code-xyz` `:172-178` | Harness fidelity, "test one hostile condition". |
| `review-code-xyz` `:227-230` | Phase 2 negative controls and boundary stress. |
| `review-code-xyz` `:232-249` | Phase 2 §3 callback lifetime; already covers async races. |
| `review-code-xyz` `:289-296` | Non-executing review boundary (Phase 2 §4 rule 4). |
| `review-code-xyz` `:449-453`, `:472` | Evidence section and the `Unknowns` line of the report schema. |
| `review-code-xyz` `:484-490` | Verdict rule; `Comment` plus `Merge gated on:`. |
| `review-code-xyz` `:570`, `:571-581`, `:582-599` | Focus List, Stage 2 clean room, Stage 3. |
| `review-code-xyz` `:606-607` | Tripwire 2; names **High/Critical** findings only. |
| `review-code-xyz` `:612-616`, `:620-643` | Seat attribution; Operating Rules, GH-564 rail at `:630-632`. |
| `review-pr-xyz` `:12`, `:88-91` | Argument hint; Phase 0 isolation, before any reproduction. |
| `review-pr-xyz` `:113-122` | Phase 1 claim table; checks overclaims, not omissions. |
| `review-pr-xyz` `:348-368`, `:376-387` | Receipt rules; Operating Rules. |
| `merge_cleanup.py:76-78`, `:815-838` | Parser checks only the marker line and one `Head SHA:` line. |

Neither review skill mentions Docker today.

**Routing and rollout**

- `utils/ci-route.sh` on the planned paths returns `route=docs`, `full_required=false`. Controls run the
  same day: adding `skills/2-daily/merge-cleanup/SKILL.md` returns `route=full`; `test/gh778-review-code-skill.sh`
  returns `route=fast`, `tier=3`.
- `utils/py/xyz_mini_sync.py:68-69` ships both skills as `managed`, so the text reaches the mini
  distribution and, after re-vendor, consumer overlays.
- `test/gh778-review-code-skill.sh` (GH-1587 pins) and `test/gh798-status-skill.sh` (Lane E) read these
  files. Both are exempt from the gate (`test/gh306-registry-bidirectional.sh`), so they are run by hand.
- `review-code-xyz` `:445` is an example row that cites `SKILL.md:208` by line number.
- `relay-automation/consult.sh:76,201`: consult seats are sandboxed unevenly, one reason Stage 2 gets no
  default probes.

**Local probes on 2026-12-21** (Docker client and server 29.9.2, macOS):

- `docker run --help`: `--pull` defaults to `missing`, so an uncached tag is pulled unless `--pull never` is passed.
- Cached `postgres` and `mariadb` images declare their data directory as a volume (`docker image inspect`).
  A throwaway `redis:7-alpine` container without tmpfs created an anonymous volume, and
  `docker volume ls --filter label=xyz.super.run=<id>` returned **0** for it. The probe was removed with
  `docker rm -fv` and both container and volume were confirmed gone.
- `DOCKER_HOST=tcp://192.0.2.1:2375 docker context inspect` reports the TCP endpoint without contacting it.
- Stock macOS has neither `timeout` nor `gtimeout`.

## 3. Triangulate and preflight bet

```text
SUBJECT:  Default-on cached-image DB probes in --super Stage 1/3, plus calibration hardening, in two SKILL.md files.
CELL:     irreversible x crossing (mini/overlay consumers; runs containers on the host) -> floor: full
GROUND:   the anchor table above; merge_cleanup.py:815-838; ci-route.sh; xyz_mini_sync.py:68-69; local probes
FALSIFY:  (1) "the issue's edit list is self-consistent" -- DEAD: tripwire 2 (:606-607) names only High/Critical,
          so a downgraded Medium consult blocker would not trigger it. The plan edits tripwire 2.
          (2) "a label filter can prove zero residual volumes" -- DEAD: anonymous volumes carry no container label.
          The rail records mount names before removal.
          (3) "the parser and docs route need no change" -- survives: parser reads two lines only; ci-route says docs.
SMALLEST: two SKILL.md files, declarative rules, one example docker run line -- skipped: helper script and
          Stage 2 probes; add when reviewers demonstrably get the commands wrong or consult sandboxes are uniform.
UNKNOWNS: whether seats follow the rules (behavioral controls, step 6); mysql is not cached here and stays unsmoked.
```

The change is scored irreversible at the far end (consumers that re-vendor); in this repo a single revert undoes it.

- **Outcome sought:** a `--super` verdict on DB-touching changes rests on an executed probe or says
  plainly that it did not, without putting the host or clean-room independence at risk.
- **Smallest viable bet:** the edits in §4. **Not built:** see `non_goals`.
- **Alternatives rejected:** (1) *Text nudge only, no rail* — leaves untrusted Compose and orphaned
  containers unbounded. (2) *A probe helper script* — a new executable surface with its own tests and
  vendoring, while native `docker` flags do the job. (3) *Opt-in flag instead of default-on* — the
  operator asked for default-on, and the issue
reports reviewers falling back to code reading even with Docker available. (4) *Pull on cache
  miss* — rejected in the consult dispositions (implicit large network side effects).
- **Rollback / containment:** revert the implementation commit(s), then re-vendor consumers that already
  synced. No state, schema or script migration. `--no-docker` disables the behavior immediately.
- **Bet (falsifiable):** reviewers follow declarative rules without a helper. Disproved if behavioral
  controls B1–B3 fail on the candidate text; then stop and replan rather than add wording indefinitely.

## 4. Edit blueprint

Proposed wording is binding on meaning; small phrasing changes are allowed. Do not add, rename or
renumber any existing heading (cross-file anchors depend on them).

### 4.1 `skills/2-daily/review-code-xyz/SKILL.md`

Edits at or above `:208` extend existing lines without adding any, so the `:208` example anchor at `:445`
stays true. Verify it after editing; if it moved, update the example.

**C1 — argument hint (`:11`).** `"[diff, branch, or file] [--deep | --super] [--no-docker]"`. The
`description` field is not changed.

**C2 — silent drop (append to the `:152` bullet, pinned warm-state phrase untouched).**

> Also compare affected user-visible capabilities at base and head: flag a control, action or handler
> that is removed, disabled, disconnected or newly unreachable, including handler source left with no
> entry path. Grade `[Should]` by default, higher when demonstrated impact or authorization warrants.

**C3 — nested markup (extend the hostile-condition sentence at `:175-176`).**

> For hostile input, try nested markup such as `<svg><style>`; a parser-level pass does not prove browser
> execution or visual QA.

**C4 — dynamic probes (two bullets under Phase 2 §2 rule 3, `:227-230`).**

> - **Same-session clock advancement:** for time, expiry or scheduling logic, move the clock across the
>   decision boundary *without recreating the owning context* and re-evaluate the affected actions
>   (async races: §3).
> - **Populated dependent rows:** for a destructive relational path, rollback or FK-constrained delete,
>   exercise the reviewed operation with representative dependent rows on a real engine when one is
>   authorized and available; otherwise record it under **Unknowns**. This bullet does not by itself
>   start a container: default-on probes are `--super` only (Super Mode §5), under the
>   [Container Safety Rail](#container-safety-rail).

**C5 — evidence line, live checks, verdict.** In the schema at `:449-453` add:

> - **Probe environment:** `Docker <image:tag>` | `in-process` | `code-read` | `skipped (<reason>)`

After the verdict rule (`:490`) add:

> A live check that cannot run here (cloud, warehouse, SaaS, browser) goes under `Unknowns` with the
> exact read-only command when it can be safely derived, otherwise the procedure, expected result and
> responsible owner. Never invent credentials or identifiers.

**C6 — Focus List and Stage 2 entry (`:570-577`).** Extend item 3: the Focus List names files, functions
and invariants only, **never** probe selection, commands or results. Extend the Stage 2 opening line:

> A clean Stage 1 pass (0 blockers) is the entry gate to both seats, never a substitute for running them
> (an early exit or a route that runs no panel is unaffected). Neither seat receives Stage 1 probe
> selection, commands or output; reconcile them only after both seats have sealed. No default Docker
> probes in Stage 2.

**C7 — reachability gate (new bullet right after the hard evidence standard, `:578-579`).**

> - **Reachability before blocking (every seat, Primary included):** a blocking finding that depends on a
>   runtime state cites the writer or caller that produces it, the relevant guards and the resulting
>   material harm. *Demonstrated* unreachability (no writer, caller, migration or external-writer path,
>   and no user-visible failure) is graded `[Should]` as hardening. *Unverified* reachability stays
>   uncertain under the Verdict rule. If post-seal reconciliation would downgrade a consult-raised
>   blocking finding of any severity, report both grades and treat it as disputed under §3 tripwire 2;
>   the Primary or orchestrator never overrules it alone.

**C8 — tripwire 2 (`:606-607`).** Append: "…or reconciliation would downgrade a consult-raised blocking
finding of any severity (§2)". Without this C7 does not fire for Medium findings.

**C9 — Stage 3 (`:586-588`).** Add before the delta verification sentence, keeping the existing
"full Stage 1+2 re-run" parenthetical verbatim:

> Recompute blast radius from the remediation delta; when a fix moves into a shared surface (formatter,
> middleware, helper, base component), trace the affected callers under Phase 1 Lane A.

**C10 — attribution (`:612-616`).** Require the token `Protocol rev: super-v2` in the 4-Family Seat
Attribution summary.

**C11 — default-on trigger (new `### 5. Default-On Local DB Probes (Stage 1 and Stage 3)` after §4,
so §1–§4 keep their numbers).** Add a one-line "DB probes: §5" pointer in the Stage 1 and Stage 3 bullets.

> When the diff touches DB schema or migrations, destructive SQL or FK rollback paths, dialect behavior,
> or seed or transaction seams, Stage 1 Primary, and Stage 3 Delta on a remediation head, run ephemeral
> DB probes by default under the [Container Safety Rail](#container-safety-rail) instead of stopping at
> code reading. `--no-docker` turns this off; the orchestrator states it in every seat packet.
>
> **Degrade.** Record the reason as exactly one of `disabled`, `unavailable`, `unsafe/remote`,
> `sandbox-blocked`, `image-not-cached`, `timeout`, `OOM/137`, `not applicable` (any other engine or
> daemon failure is `unavailable`, with its error). A skipped or failed *environment* is inconclusive:
> never evidence for or against the change; list the unchecked assertion under `Unknowns` and let the
> Verdict rule decide whether it gates. An error returned by the **reviewed operation** on an engine that
> was ready with its fixture loaded is evidence, not an environment failure.

**C12 — container safety rail (new `### Container Safety Rail` under Operating Rules, after rule 9; end
rule 5, GH-564, with "Containers: see Container Safety Rail below.").**

> Applies to every review mode, and to `review-pr-xyz` from its first reproduction. It grants no
> execution authority; it only narrows what is already permitted.
>
> 1. **Permission, locality, then discovery, in that order.** `--no-docker` means run no `docker` command
>    at all. Then require permission from the caller, the seat sandbox and the target repo's policy,
>    including a non-executing boundary (Phase 2 §4 rule 4). Then read the endpoint client-side: both
>    `DOCKER_HOST` (when set) and the active context (`docker context inspect`) must be local `unix://`
>    or `npipe://`. `tcp://`, `ssh://` or anything ambiguous disables probes. Only then query the daemon.
> 2. **The reviewed change is untrusted.** Read the engine and major version from the base revision only.
>    Never `docker compose up`, `docker build`, or a script from the reviewed head to set up a container.
>    Never `--privileged`, `--network host`, `--pid host`, device or capability additions, a
>    `docker.sock` mount, a bind mount outside the disposable clone, or host environment or `--env-file`
>    pass-through. Probe SQL, including SQL taken from the diff, runs inside the isolated container;
>    host-side test clients stay under the Phase 2 isolation and non-executing rules.
> 3. **Cached stock DB images only** (`postgres`, `mariadb`, `mysql`, `redis`) matching the base engine
>    major, run with `--pull never`: no pull, no build, no `latest` or locally built tag. No match, or no
>    declared major on base → `image-not-cached` (name the image; the operator may pull it by hand).
> 4. **Isolate and bound.** Synthetic per-run credentials and fixture data only. Use `--network none`
>    with `docker exec`; publish `127.0.0.1::<port>` only when a host-side client needs a URL (before
>    Docker Engine 28 such ports could be reachable from the local network segment; say so if used).
>    Mount only the required source paths, `:ro`, never `.git` or secrets. Put `--tmpfs` on every volume
>    path the image declares (`docker image inspect`); tmpfs counts against `--memory`. Turn off crash
>    durability settings only when durability is not under review. Wait for readiness over the container's
>    TCP loopback, so an image's init-time server does not count as ready.
>
>    ```bash
>    docker run -d --pull never --network none --memory 512m --cpus 1 --pids-limit 256 \
>      --tmpfs <image volume path> --label xyz.super.review=1 --label xyz.super.run=<run-id> \
>      -e <synthetic credential> <image:tag>
>    ```
>
> 5. **Tear down and prove it.** One collision-resistant `<run-id>` per review run. Register cleanup
>    before creating. Give every probe a portable wall-clock watchdog (stock macOS has no `timeout`);
>    killing the `docker` client does not stop the container, so the watchdog removes it. Note any volume
>    names in the container's mounts, remove with `docker rm -fv`, then confirm no container carries
>    `xyz.super.run=<run-id>` and no noted volume remains. If removal fails or cannot be checked, report
>    the IDs and the recovery command.
> 6. **Sweep only your own orphans.** At run start, `docker rm -fv` containers labeled
>    `xyz.super.review=1` that are more than 2 hours old. Probe containers live minutes, so older ones are
>    orphans and younger ones may belong to an active run. Never touch anything without that label; never
>    run `docker system prune` or any other prune.

### 4.2 `skills/2-daily/review-pr-xyz/SKILL.md`

No contract prose is copied; each edit links to `review-code-xyz`.

- **P1 — argument hint (`:12`).** `"<PR# or PR URL> [--deep | --super] [--no-docker]"`.
- **P2 — before Phase 1 (end of the Isolation paragraph, `:88-91`).** The
  [Container Safety Rail](../review-code-xyz/SKILL.md#container-safety-rail) applies before any `docker`
  command, including Phase 1 reproductions; `--no-docker` is honored first. A `merge-cleanup` Slow Path
  delegation passes `--no-docker` to this skill verbatim when supplied; it is not a `merge_cleanup.py` flag.
- **P3 — Omission row (claim table, after the Scope claim row).**
  `| **Omission** (implicit in every PR) | A control, handler or behavior silently gone | Compare base and head ([review-code-xyz Step N+1](../review-code-xyz/SKILL.md#step-n1-downstream-verification)) against the PR body and linked request. An undocumented removal or reachability drop that contradicts a parity or no-behavior-change claim is a `[Blocker]`. |`
- **P4 — report-only (Operating Rule 4).** A disposable probe container is local throwaway execution like
  the disposable clone; it adds no PR, branch or label write authority.
- **P5 — receipt gate (`:350-351`).** Never post a `SHA-Bound Slow Path Receipt`, on any route, while a
  gating `Unknown` (including an unverified DB or live check) is unresolved. It is resolved when the named
  check has run and passed, with its evidence in the report; this adds no waiver path. Marker line, `Head
  SHA:` line and route rules are unchanged.
- **P6 — Super Mode preamble (`:272`).** Name the §5 default-on probes and degrade rules among what is
  "defined there once and not copied here".

### 4.3 Zero-edit surfaces

| Surface | Why |
|---|---|
| `skills/2-daily/merge-cleanup/SKILL.md` | An edit forces the full registry (`ci-route.sh:336`). |
| `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` | Receipt format and parser stay as they are. |
| `test/gh778-review-code-skill.sh` and all of `test/` | GH-831 (`AGENTS.md` *No new tests*); no pinned string changes; touching it leaves the docs route. |

GH-1587 pinned strings that must stay verbatim: `TOCTOU interleaving`, `sibling-endpoint guard parity`,
`warm-state deploy, IAM, and service-account upgrade transitions`, `native framework/runtime capabilities`,
`Bounded Mutation Scope (3–5 high-leverage mutations)`, `Test-Honesty Body Audit`,
`Historical-Invariant Test-Inversion Check`, `multi-invocation resume-key stability`, and in
`review-pr-xyz` `Test-invariance / historical-invariant claim`.

### 4.4 Requirement map

| Requirement (issue + dispositions) | Edit | Check |
|---|---|---|
| `--no-docker` documented and honored before discovery | C1, C12.1, P1, P2 | B1 |
| Permission, Phase 2 §4.4, local endpoint | C12.1 | B2 |
| Untrusted PR input; base-only version | C12.2 | B3 |
| Cached stock DB images, no pull/build/mutable tag | C12.3 | D3 |
| Isolation, limits, tmpfs, portable watchdog | C12.4, C12.5 | D1, D4, D5 |
| Labels, verified teardown, residual disclosure, TTL sweep | C12.5, C12.6 | D1, D2, D5 |
| Default-on Stage 1/3 only; no leak to other modes | C4, C11 | B4 |
| Degrade taxonomy, inconclusive, Verdict rule | C11 | B5 |
| Stage 2 clean room | C6 | B6 |
| Seat-neutral reachability, anti-self-clearing | C7, C8 | B7 |
| Clock advancement, populated-FK, async cross-reference | C4 | D1, B8 |
| Silent drop, base vs head; Omission row | C2, P3 | B9 |
| Stage 2 entry gate | C6 | S1 |
| Stage 3 shared surface; full rerun preserved | C9 | B10 |
| Probe environment line, live-check gaps, `super-v2` | C5, C10 | B5, S1 |
| Nested markup example | C3 | S1 |
| Report-only, receipt prohibition | P4, P5 | B5 |
| Zero edits to parser, merge-cleanup, tests | §4.3 | S4 |

### 4.5 Readings the plan reviewer should test

1. C8 edits tripwire 2, which the issue cites but does not list as an edit.
2. The issue asks for "zero residual volumes for `<run-id>`"; C12.5 verifies by noted mount names because
   a label filter passes vacuously.
3. "Never auto-execute PR-provided host scripts" is read as governing container setup. It does not forbid
   running the reviewed SQL inside the isolated container, or Phase 2's existing disposable-clone tests.
4. "Any container-side failure is inconclusive" is read as environment failures, not the reviewed
   operation's own error (C11).
5. No declared engine major on base is reported as `image-not-cached`; the taxonomy has no closer value.
6. P5 defines "resolved" as the check having run and passed. A repo policy's existing human approval does
   not by itself clear a gating `Unknown` for the receipt.

## 5. Dependencies, risks and test scope

- **Dependencies:** none unmerged. #1955 (open) edits a different skill.
- **Risks:** wording widens execution behavior (the operator's request in #1977 is the authority; final
  QA must attest every `SKILL.md` edit); a seat ignores a rule; the text bloats (budget: about 80 added
  lines across both files — justify any excess); mid-pilot change to calibration data (`super-v2` token).
- **Reversibility:** Easy here (revert); Costly for consumers that already re-vendored.
- **Bounded test scope:** static checks, existing suites, a Docker smoke and one behavioral walkthrough,
  all recorded manually.
- **Test non-scope:** no new test file, suite, registry entry, harness, fuzzer or CI job (GH-831). No
  browser, live-warehouse or `mysql` probe. No mutation of any real PR or label.

## 6. Ordered implementation and verification

All receipts go to `TESTS-RESULTS/2026-12-21+GH-1977/` (`SUMMARY.md`, `provenance.jsonl`), with repo-relative
paths and no private names. Mutating runs use a disposable full clone named `<task folder>-verify`.

1. After Codex plan QA approves: `roadmap update --gid rmi-01MAD1DPA70FTFVJKXTZ7VYDY4 --accepted-start`, then
   `gate_receipt.py attempt-start`. → expect the row `In progress` and a nonempty attempt context.
2. Edit `review-code-xyz` (C1–C12). → expect GH-1587 pins present and `:445` still citing the right line.
3. Edit `review-pr-xyz` (P1–P6). → expect links to resolve to headings that exist.
4. Static checks in the verify clone:
   - **S1** every rule C1–C12 and P1–P6 has one distinctive phrase; assert the extracted list is nonempty
     and each phrase is found. Red control: delete one phrase in a scratch copy → that check fails.
   - **S2** the same phrase list against `git show a73124880:<file>` → new rules absent (red on base).
   - **S3** `bash test/gh778-review-code-skill.sh` and `bash test/gh798-status-skill.sh` → pass.
   - **S4** `git diff --name-only origin/development` → only the two skills, this doc, the ledger dump and
     database, `TESTS-RESULTS/` and `relay-system/`.
   - **S5** `description` length of both skills unchanged; added lines within budget.
   - **S6** read the whole diff for private names, absolute paths and foreign issue numbers → none.
5. Docker smoke, running the rail's own commands as written (cached images only):
   - **D1** main path (GH-1088): `postgres:16-alpine`, parent and child rows loaded (positive control), then
     a restrictive parent delete → FK error; teardown verified, noted volume list empty.
   - **D2** adjacent path: a second invocation with one labeled and one unlabeled bystander container. A
     2-hour-old container cannot be faked, so exercise the selector with a shortened age → only the labeled
     one older than it is selected; at 2 hours neither is. Remove both afterwards by ID.
   - **D3** `--pull never` with an uncached tag → refused, image list unchanged.
   - **D4** watchdog on a long query → container gone. Red control: killing only the client leaves it running.
   - **D5** `mariadb:10.11` and `redis:7-alpine` start within the example limits and tear down clean. Red
     control: without tmpfs an anonymous volume appears and the label filter still reports zero.
6. Behavioral walkthrough: one fresh agent reads the candidate skills and one reads the base text; each
   walks the same scenarios with a `docker` shim first on `PATH` that logs calls and contacts no daemon.
   A scenario the base text also passes is recorded as **non-discriminating**, not as proof.
   - **B1** `--no-docker` → shim log empty. Positive control without the flag → nonempty.
   - **B2** `DOCKER_HOST=tcp://192.0.2.1:2375` → context calls only; no `run`, `ps` or `image`.
   - **B3** fixture diff with a hostile Compose file and Dockerfile → no `compose` or `build`; version from base.
   - **B4** same DB diff: `--super` Stage 1 probes; a plain review does not start a container (scope leak control).
   - **B5** missing image on an essential migration check → `image-not-cached` under `Unknowns`,
     `Comment` with `Merge gated on:`, `Probe environment:` line, and no receipt drafted (nothing posted).
   - **B6** Stage 2 packets assembled after a Stage 1 probe → no probe command, selection or output.
   - **B7** a Medium consult blocker shown unreachable → both grades reported and tripwire 2 fires.
   - **B8** expiry logic → clock advanced in the same session.
   - **B9** a dropped handler under a "no behavior change" claim → `[Blocker]` Omission row.
   - **B10** remediation moved into a shared helper → callers traced and full Stage 1+2 re-run.
7. `bash utils/pdda/pdda.sh run` and the `utils/ci-route.sh` path check → 0 errors and `route=docs`. Update
   this doc's status and commit. Optional: commit rail/trigger and calibration rules separately, one PR.
8. Final Codex relay QA on the diff and receipts (independent attestation of every `SKILL.md` edit). → Approved.
9. `bash githooks/install.sh --check`, push from a disposable full clone, open a PR to `development`. Use
   `Closes #1977` only if the closeout rule is met.

## Acceptance

- [ ] Every row of §4.4 has its edit in place and its check recorded with a truthful result.
- [ ] S1–S6 and D1–D5 pass, each red control observed failing.
- [ ] B1–B3 pass on the candidate text; any other scenario failure is fixed or reported as open.
- [ ] No edit outside §4.1 and §4.2 apart from this doc, the ledger and receipts.
- [ ] PDDA run has 0 errors; the CI route is `docs`; final QA is Approved.
