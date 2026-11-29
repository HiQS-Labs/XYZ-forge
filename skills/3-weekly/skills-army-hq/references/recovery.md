# Recovery and explicit migration

## Retargeted owned links

`--adopt`, `--migrate`, and `--migrate-from` do not override a retargeted link that
already has an ownership receipt. Stop the competing installer first. With explicit
operator approval, inspect the exact app entry with `ls -ld` and `readlink`, and
record its old link text in a separate recovery note outside the app's discovery
folder. Verify the intended copied skill is intact. Remove **only that symlink**
with `unlink /exact/app/skills/skill-name` (no trailing slash, no recursive command,
never a real directory). This is the narrow manual recovery exception to the
normal script-only rule; do not edit receipts. Preview `sync.py --status`: it must
plan to recreate that exact entry pointing into the collection. Apply `sync.py
--apply`, then verify read-through and the new sync event in `changelog.md`.
Unrelated conflicts may still yield exit 2; inspect each result. The separate note
preserves the external link text, which sync cannot recover after it is removed.

## Repairing a stale or missing source receipt

Verify the intended source repository, revision and whole-folder parity before updating;
use the resolved collection root and a source outside the collection. Preview first:

```bash
python3 -B "$ROOT/intake.py" --root "$ROOT" update NAME --source /verified/source/skill
```

Existing skill records must contain a valid 64-hex digest; `load()` rejects a
missing or malformed digest with `Invalid skill receipt` before update runs. Report
that refusal rather than attempting receipt-only repair.

When source and deployed snapshot digests match but the recorded source is missing
or different, the valid recorded digest is stale, or the whole skill record is
absent, the preview reports `will RECORD source` and `"receipt_only": true`.
Apply that reviewed operation by adding `--apply` before `update`. It uses the existing
transaction writer to record provenance without copying or backing up the payload or
attempting a Pulse commit. Re-run the preview: it should report `Unchanged`. Finish
with `intake.py list` and `sync.py --status`; verify receipt digest, payload and links
separately, as described in SKILL.md's Definition of done.

Snapshot digests include permission modes as well as contents, directory entries and
link targets. A byte-only diff is insufficient: Git retains only executable mode bits,
so a pulled copy can differ from a local source's full permissions. A `will COPY` preview
means snapshots differ and ordinary update would replace the payload. Do not apply it
as receipt-only repair or change permissions just to make the check pass. Preserve and
report the stale receipt unless that verified payload update is separately authorized.
If the preview says `Unchanged`, no repair is needed for the recorded source/digest;
this does not certify upstream freshness. Never edit receipts by hand.

## Interrupted first initialization

If `.deploy-skills-pending.json` exists, use the source bundle's `intake.py --root
/exact/collection recover`, then the same command with `--apply` before `recover`.
Recovery works even before the first state file has been published.

A failure **before** the pending receipt is written may leave a lock file or staged
copy but no recoverable transaction. Do not blindly ignore or delete these names:
they do not prove ownership. Confirm no initializer is running, inspect the exact
folder, and obtain approval to move the whole failed collection to a uniquely named
backup outside any app discovery root. Retry `init` at the now-absent original path,
using the intact source bundle. Preserve the failed folder until the new collection
is verified. This conservative alpha procedure is intentional; retry does not
silently erase partial state or user files.

## Moving the collection and concurrent previews

Do not rename or move an initialized collection as routine file housekeeping: its
absolute root and link destinations are recorded in metadata. If accidentally
moved, restore the original path before operating. A deliberate relocation is not
automated in this alpha: preserve the old collection, withdraw its owned app links
through disable/sync, initialize a new empty `--root`, and re-import local source
skills and configure targets there. Retain old backups/history separately; never
rewrite receipts to pretend they belong to the new root. Locally edited payloads
need preservation in a local source repository before re-import.

### Relocating into a git-synced checkout (GH-536)

When the new `--root` lives inside a checkout that another scheduled writer pushes
(a Git Pulse sync checkout, say), three extra rules apply — all learned live, each
from a real leak or wedge:

1. **Exclude machine state before the first push.** The collection's `.gitignore`
   must carry at minimum: `.deploy-skills.json`, `.deploy-skills-pending.json`,
   `targets.json`, `catalog.md`, `changelog.md`, `backups/`, `*.zip`, `.lock`, `*.lock`, `.staging/`, `__pycache__/`,
   `*.pyc`. Note `*.lock`, not `.lock` — the first push leaked
   `.deploy-skills.lock` on exactly that distinction.
   If any are already tracked, the publisher uses `git rm --cached -- <exact paths>`
   to remove only their index entries, retaining local files, then commits that hygiene
   change. Existing consumer copies must preserve local state before pulling a commit
   that removes tracked state; Git may remove their formerly tracked files.
2. **Commit immediately after every portable-payload mutation.** The carrier's pre-write
   `pull --rebase` refuses on uncommitted tracked changes, wedging its whole
   cycle (observed: exit 128, the documented 229-run failure class).
3. **Verify cross-device digests against the checkout's copy, not the
   publisher's live folder** — git normalizes file modes (only the executable
   bit survives), so byte-identical payloads can digest differently.

Adoption on every device uses the existing Pulse payloads directly; see SKILL.md →
"SOP: one deployed collection per device". `init --adopt-existing` creates ignored local
receipts and targets in that directory without copying any skill. Local target/catalog/
history changes must leave the tracked tree clean; never publish them to clear a dirty tree.
The old GH-508/536 secondary-device copy procedure is superseded.

### Retiring a second local collection

Preserve any differing payloads in their owning source repositories first. With the old
root explicitly selected via `--root`, disable its targets and sync to withdraw only its
owned links. Keep the old collection and backups intact while adopting the Pulse root
in place (or reusing its existing local state). Configure the selected targets there,
sync, and verify every migrated link reads through to Pulse and the tracked tree stays
clean. Clear obsolete `XYZ_SKILLS_ROOT` overrides. Only then archive the old collection
outside app discovery roots; do not rewrite receipts, merge collection identities, or
remove a copy containing unique work. Existing foreign links follow the explicit link
migration procedure below; never replace them silently.

### Reconciling a duplicate or stale Git Pulse clone (GH-960)

Every normal `sync.py` run (preview, `--status`, and `--apply`) performs a read-only check
against `${GIT_PULSE_CONFIG_DIR:-~/.config/git-pulse}/config.sh` (defaulting `sync_repo_dir`
to `$CONFIG_DIR/repo` as `git-pulse` does) without making network calls or writing files:

- When `config.sh` is absent, `sync.py` warns `duplicate-clone check skipped: no git-pulse config`
  rather than passing silently.
- When `sync_repo_dir` and the collection root's git top-level resolve to different checkouts
  of the same remote, `sync.py` warns `DUPLICATE_PULSE_CLONE`, naming the checkout `git-pulse`
  maintains, the checkout the skill links read, and each checkout's ahead/behind count against
  its last-fetched `origin`.
- When the collection checkout is behind its last-fetched upstream or its `FETCH_HEAD` is at
  least 24 hours old, `sync.py` warns `STALE_PULSE_COLLECTION`.
- When the resolved canonical `XYZ-forge` checkout is a Git worktree root behind its last-fetched
  upstream (`behind > 0`, checked offline with no network calls), `sync.py` warns
  `STALE_CANONICAL_FORGE` and skips `DRIFTED` re-vendor commands to prevent downgrades (GH-1605).
  For a tracked branch, fast-forward it (`git -C <canonical> pull --ff-only`, or reconcile local
  commits first if diverged); for a detached `HEAD` or untracked branch, switch to an up-to-date
  tracked checkout or point `--canonical` / `XYZ_FORGE_ROOT` / `targets.json "canonical"` at a
  current checkout, then re-run `sync.py --status`.

`sync.py` prints the recovery steps and never modifies `config.sh` or retires a clone automatically.
To remediate:

1. **Point `sync_repo_dir` at the collection root's checkout.** Back up `config.sh`, then set
   `sync_repo_dir` in `${GIT_PULSE_CONFIG_DIR:-~/.config/git-pulse}/config.sh` to the git top-level
   holding `Deployed Skills` (the checkout that carries `.deploy-skills.json`, `targets.json`,
   `backups/`, `catalog.md`, and `changelog.md`).
2. **Fast-forward the collection.** Verify the collection checkout's tracked tree is clean and
   that local ignored files are not tracked on `origin`, then run `git -C <collection-repo> pull --ff-only`.
3. **Check the other clone, then retire it.** Inspect the duplicate checkout for local changes
   (`git status --porcelain`), stashes (`git stash list`), unpushed commits (`git rev-list @{u}..HEAD`),
   and ignored/untracked files (`git status --ignored -s`). Preserve any unique work first, then
   move the duplicate checkout out of active paths.
4. **Run `catalog` and `sync`.** Run `intake.py --apply catalog` and `sync.py --apply`, then
   verify with `sync.py --status` that `DUPLICATE_PULSE_CLONE` and `STALE_PULSE_COLLECTION` are clear.

Previews deliberately take no write lock. Do not run them during an apply: they
can observe intermediate state and report transient conflicts. Wait for the writer
to finish, then preview again; never delete its lock file.

## Renaming an existing deploy-skills alpha collection

Keep the existing collection and its `.deploy-skills*` metadata filenames; the
brand change does not reset history or ownership. Preview each command, then repeat
with `--apply` (before intake subcommands): use the new bundle's intake to `add`
the local `skills-army-hq` folder, then `activate-manager`. Run the collection's
`sync.py` to install the new app links. Finally `remove deploy-skills` (creates a
ZIP), and sync again to withdraw only its owned old-name links. Inspect conflicts;
never delete foreign entries. The new manager is protected from removal, and the
old manager cannot be removed while its convenience links remain active.

All mutations default to preview. Exit 0 means the requested operation succeeded
(or a clean preview/no-op); exit 2 means failure or sync with preserved conflicts.
An OS advisory lock serializes both tools. A dead process releases its lock; a live
holder is never displaced. A pending receipt blocks further ordinary mutations.

For an interrupted operation, run `intake.py recover`, inspect its intended event,
then `intake.py --apply recover`. Recovery validates the receipt checksum and
expected pre/post state. It resumes the known operation; it does not overwrite an
unexpected external edit. Corrupt metadata/config/history or a changed pre-state
requires inspection and preservation, not deleting receipts to silence the error.
Keep the source bundle available if the copied manager is interrupted mid-swap;
its intake script can recover the same `--root`. No third recovery tool is required.

Updates and removals create verified `backups/skill-yyyy-mm-dd.zip` archives (UTC);
same-day collisions use `-02`, `-03`, etc. Verification checks file bytes, modes,
internal link text, member count and CRC before withdrawing the prior copy.
Staged old versions remain under `.staging/<operation>/old` as an additional
recovery copy; there is no automatic backup retention/deletion policy. Partial ZIPs
may remain after a failure but are never recorded as verified backups. For rollback,
prefer the intact staged prior folder after checking its digest against the history.
ZIP restore must preserve Unix permissions and symlink types (ordinary unzip tools
vary); extract into a new staging folder and verify those before replacing anything.
Do not extract over the live collection or an app root. Restore link text from the
history only when the old target exists and the app entry is free or still exactly
matches this collection. Run catalog and sync to reconcile the restored payload.

Correct but unowned links require `sync.py --adopt SKILL` followed by the same
command with `--apply`. Existing source links require `--migrate SKILL`: each must
resolve to that skill's recorded local source and match the copied digest. Old link
text is retained in ownership metadata and history. These flags do not authorize
replacement of arbitrary symlinks or real directories.

When the operator deliberately chooses a different source version (or retires an
equivalent link into a different clone), preview `--migrate-from SKILL=/old/repo/skill`.
This one-time selection must match the existing link's resolved destination and
local repo/skill identity. Unlike `--migrate`, it permits different prior content;
explain that difference and obtain that specific choice before apply. It still
cannot replace a real directory, and records the old link text for rollback.

A real directory in an app root (an older installer's copy; `--adopt`, `--migrate` and
`--migrate-from` all refuse it) is replaced only by an explicit, archived migration: preview
`sync.py --migrate-legacy SKILL --archive-legacy`, then repeat it with `--apply`. For each enabled
target it requires a valid skill folder whose frontmatter name is the folder name, takes a verified
ZIP in `backups/`, moves the folder to `.staging/<op>/retired` on the same filesystem (a cross-device
move refuses with the archive retained), and creates the owned link in the same transaction. Unlike
`--retire-trinity`, the folder's content may differ from the managed copy; the preview's
`matches_managed` field says whether it does, so explain that difference and obtain the operator's
specific choice before apply. A run that finds no real folder for the named skill refuses with
"nothing to migrate". To undo, `unlink` the managed link in that app root and rename
`.staging/<op>/retired` back, or restore from the ZIP as described above. A pending receipt written by
this flow cannot be replayed by an older manager, so recover an interrupted run with the same
manager version.

## Retiring skills-sync-trinity

The replacement ships no old-name alias. If an old installation exists, keep its
known local source until migration finishes. Install and verify skills-army-hq first,
then preview `sync.py --retire-trinity /repo/skills/skills-sync-trinity` against
enabled targets. Apply only the reviewed matches. Symlinks must point to that exact
known source. Real directories are preserved unless the operator explicitly selects
`--archive-legacy`; then content must match that source, a verified ZIP is required,
and the directory is moved to retained staging on the same filesystem. Cross-device
moves refuse with the archive retained. Unknown copies/links are conflicts, not
candidates for force-overwrite. Only the specifically named old skill is retired.

The transaction mechanism protects against interrupted local operations and
detectable external edits; it is not a security boundary against a hostile process
with write access to the same user's files. Avoid other installers changing the
same targets during a sync. There is no recursive deletion in app roots.
