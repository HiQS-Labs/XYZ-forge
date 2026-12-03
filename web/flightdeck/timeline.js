import {snapshotFresh, sourceStatus} from './presentation.mjs';
'use strict';

const POLL_MS = 150000;
const $ = id => document.getElementById(id);

const state = {
  snapshot: null,
  failures: 0,
  repos: new Set(),
  date: 'today',
  hours: 'day',
  query: '',
  rowsLocked: true,
  activeRepo: null,
  rowOffset: 0,
  rowOffsets: new Map(),
  itemsById: new Map(),
};

const timeLabel = new Intl.DateTimeFormat('en-US', {hour: 'numeric', minute: '2-digit'});
const dateHeading = new Intl.DateTimeFormat('en-US', {weekday: 'long', month: 'long', day: 'numeric'});

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function shortTime(value) {
  const d = new Date(value);
  return Number.isFinite(d.getTime()) ? timeLabel.format(d) : '—';
}

function dayStart(date) {
  const d = new Date(date);
  d.setHours(0, 0, 0, 0);
  return d;
}

function addDays(date, count) {
  const d = new Date(date);
  d.setDate(d.getDate() + count);
  return d;
}

function sameDay(a, b) {
  return dayStart(a).getTime() === dayStart(b).getTime();
}

function initials(name) {
  return String(name || '').split(/[-_\s/]+/).filter(Boolean).slice(0, 2).map(s => s[0]).join('').toUpperCase() || '•';
}

function repoLinks(repoId, issues = [], prs = []) {
  const gh = typeof repoId === 'string' && repoId.startsWith('github.com/') ? `https://${repoId}` : null;
  const out = [];
  for (const num of issues) {
    if (Number.isInteger(num) && num > 0) {
      out.push([`Issue #${num}`, gh ? `${gh}/issues/${num}` : null]);
    }
  }
  for (const num of prs) {
    if (Number.isInteger(num) && num > 0) {
      out.push([`PR #${num}`, gh ? `${gh}/pull/${num}` : null]);
    }
  }
  return out;
}

function outcomeKind(lane) {
  const status = String(lane.run_status || '').toLowerCase();
  if (status === 'running' || status === 'queued' || status === 'pending') return 'running';
  if (status === 'failed' || status === 'cancelled' || status === 'interrupted') return 'failed';
  if (lane.outcome) return 'reported';
  if (status === 'completed') return 'answered';
  return 'pending';
}

function outcomeHeading(lane) {
  const status = String(lane.run_status || '').toLowerCase();
  if (status === 'running') return 'In progress';
  if (status === 'failed' || status === 'cancelled' || status === 'interrupted') return `Run ${status}`;
  if (lane.outcome) return 'Assistant-reported';
  if (status === 'completed') return 'Run completed · no text';
  return 'Observed prompt';
}

function outcomeSummary(lane) {
  if (lane.outcome) return lane.outcome;
  if (lane.run_status) return `Run status: ${lane.run_status} — no assistant response text in this run.`;
  return 'No assistant response recorded for this prompt.';
}

function normalizeLanes(snapshot) {
  const records = [];
  for (const repo of snapshot?.repos || []) {
    for (const lane of repo.lanes || []) {
      const at = lane.last_prompt_at;
      if (!at || !Number.isFinite(Date.parse(at))) continue;
      records.push({
        id: String(lane.id || `${repo.id}:${at}`),
        repoId: repo.id,
        repoName: repo.name || repo.id,
        at,
        thread: lane.thread_title || (lane.session_id ? `Session ${lane.session_id}` : 'Prompt lane'),
        nativeTitle: lane.native_title || null,
        nativeRef: lane.native_thread_ref || null,
        t3ThreadId: lane.t3_thread_id || lane.session_id || null,
        provider: lane.agent || 'Agent',
        prompt: lane.task || '',
        promptFull: lane.prompt_text || lane.task || '',
        runStatus: lane.run_status || null,
        runCompletedAt: lane.run_completed_at || null,
        outcome: outcomeSummary(lane),
        outcomeRaw: lane.outcome || null,
        outcomeBasis: lane.outcome_basis || null,
        kind: outcomeKind(lane),
        kindText: outcomeHeading(lane),
        parentThreadId: lane.parent_thread_id || null,
        relationship: lane.relationship_to_parent || null,
        parentPromptId: lane.parent_prompt_id || null,
        sourceRef: lane.source_ref || 'unknown',
        links: repoLinks(repo.id, lane.issues || [], lane.prs || []),
      });
    }
  }
  return records.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
}

function windowBounds(now) {
  const selected = state.date === 'yesterday' ? addDays(now, -1) : now;
  const start = dayStart(selected);
  const end = addDays(start, 1);
  if (state.date === 'all') {
    if (state.hours === 'day') return {start: null, end: null};
    return {start: new Date(now.getTime() - Number(state.hours) * 3600000), end: now};
  }
  if (state.hours === 'day') return {start, end};
  const windowEnd = sameDay(selected, now) ? now : end;
  return {start: new Date(windowEnd.getTime() - Number(state.hours) * 3600000), end: windowEnd};
}

function matchesSearch(item, children, needle) {
  if (!needle) return true;
  const childText = children.flatMap(c => [
    c.thread, c.nativeTitle || '', c.nativeRef || '', c.promptFull, c.outcome, c.provider,
    ...c.links.map(([label]) => label),
  ]);
  const haystack = [
    item.repoName, item.repoId, item.thread, item.nativeTitle || '', item.nativeRef || '',
    item.promptFull, item.outcome, item.provider, item.runStatus || '', item.relationship || '',
    ...item.links.map(([label]) => label), ...childText,
  ].join(' ').toLowerCase();
  return haystack.includes(needle);
}

function buildView(allRecords) {
  const now = new Date();
  const {start, end} = windowBounds(now);
  const inWindow = item => {
    const at = new Date(item.at);
    if (start && at < start) return false;
    if (end && at >= end) return false;
    if (state.repos.size && !state.repos.has(item.repoId)) return false;
    return true;
  };

  const windowRecords = allRecords.filter(inWindow);
  const rootsById = new Map();
  const childrenByParent = new Map();
  const unlinkedChildren = [];

  for (const item of windowRecords) {
    if (!item.parentThreadId) {
      rootsById.set(item.id, item);
    }
  }
  for (const item of windowRecords) {
    if (!item.parentThreadId) continue;
    if (item.parentPromptId && rootsById.has(item.parentPromptId)) {
      if (!childrenByParent.has(item.parentPromptId)) childrenByParent.set(item.parentPromptId, []);
      childrenByParent.get(item.parentPromptId).push(item);
    } else {
      unlinkedChildren.push(item);
    }
  }

  const needle = state.query.trim().toLowerCase();
  const visibleRoots = [...rootsById.values(), ...unlinkedChildren]
    .filter(item => matchesSearch(item, childrenByParent.get(item.id) || [], needle))
    .sort((a, b) => Date.parse(a.at) - Date.parse(b.at));

  return {visibleRoots, childrenByParent};
}

function renderSources() {
  const snap = state.snapshot;
  const fresh = snap ? snapshotFresh(snap) && state.failures === 0 : false;
  const metaRow = $('metaRow');
  const summary = $('summary');
  metaRow.replaceChildren();

  if (!snap) {
    const pill = el('span', 'source-pill');
    pill.append(el('i', 'source-dot failed'), document.createTextNode('Snapshot unavailable'));
    metaRow.append(pill, summary);
    return;
  }

  for (const src of snap.sources || []) {
    const info = sourceStatus(src, fresh);
    const pill = el('span', 'source-pill');
    pill.title = info.help;
    pill.append(el('i', `source-dot ${info.tone}`), document.createTextNode(`${src.id} · ${info.label}`));
    metaRow.append(pill);
  }

  const coverageText = snap.truncated
    ? 'Partial · capped history'
    : snap.coverage === 'complete'
      ? 'Complete coverage'
      : 'Partial coverage';
  const covPill = el('span', 'source-pill');
  covPill.title = snap.truncated
    ? 'Snapshot or source hit a bounded cap (max 5,000 messages / 30 lanes per repo). Missing history is not empty history.'
    : 'Snapshot coverage reported by active connectors.';
  covPill.append(el('i', `source-dot ${snap.truncated || snap.coverage !== 'complete' ? 'partial' : 'ok'}`), document.createTextNode(coverageText));
  metaRow.append(covPill, summary);
}

function renderSnapshotHeader() {
  const snap = state.snapshot;
  const now = new Date();
  $('snapshotDate').textContent = dateHeading.format(now);
  if (!snap) {
    $('snapshotMeta').textContent = state.failures > 0 ? 'Read failed · retrying' : 'Connecting…';
    $('footerCoverage').textContent = 'Snapshot unavailable · no synthetic fallback.';
    return;
  }
  const fresh = snapshotFresh(snap) && state.failures === 0;
  const stamped = shortTime(snap.generated_at);
  const partialTag = snap.truncated ? 'partial/capped' : snap.coverage;
  $('snapshotMeta').textContent = `${fresh ? 'Live' : 'Stale'} snapshot · ${stamped} · ${partialTag}`;
  $('footerCoverage').textContent = snap.truncated
    ? 'Live local snapshot (capped at 30 lanes/repo or 5,000 messages — missing history is not empty history) · outcomes are latest assistant-reported evidence, not automatic proof of completion.'
    : 'Live local snapshot (partial source coverage) · outcomes are latest assistant-reported evidence, not automatic proof of completion.';
}

function createSpawnedCard(child) {
  const btn = el('button', 'spawned-card');
  btn.type = 'button';
  btn.dataset.id = child.id;
  btn.setAttribute('aria-label', `Open spawned session: ${child.thread}`);

  const meta = el('div', 'spawned-meta');
  meta.append(el('span', '', `↳ ${child.relationship || 'subagent'}`));
  const t = el('time', '', shortTime(child.at));
  t.dateTime = child.at;
  meta.append(t);

  const t3Title = el('strong', 'spawned-t3', `T3 · ${child.thread}`);
  t3Title.title = 'T3 Code title';
  const ideTitle = el('span', 'spawned-ide', child.nativeTitle ? `IDE · ${child.nativeTitle}` : `IDE · ${child.provider} title unavailable`);
  ideTitle.title = 'IDE / provider-native title';
  const ref = el('span', 'spawned-ref', child.nativeRef || child.provider);

  btn.append(meta, t3Title, ideTitle, ref);
  btn.addEventListener('click', () => openDetail(child.id));
  return btn;
}

function createPromptStack(item, children) {
  const stack = el('div', 'prompt-stack');
  const isUnlinkedChild = Boolean(item.parentThreadId);
  const btn = el('button', isUnlinkedChild ? 'prompt-card unlinked-child' : 'prompt-card');
  btn.type = 'button';
  btn.dataset.id = item.id;
  btn.setAttribute('aria-label', `Open prompt details: ${item.prompt}`);

  const topline = el('div', 'card-topline');
  const t = el('time', '', shortTime(item.at));
  t.dateTime = item.at;
  const roleTag = isUnlinkedChild ? `↳ ${item.relationship || 'child'} · unlinked` : 'Prompt';
  topline.append(t, el('span', '', roleTag), el('span', 'provider', item.provider));

  const t3Title = el('div', 'thread-title', item.sourceRef === 't3_code' ? `T3 · ${item.thread}` : `Session · ${item.thread}`);
  t3Title.title = 'T3 Code / session title';

  const ideTitle = el('div', 'ide-title', item.nativeTitle ? `IDE · ${item.nativeTitle}` : `IDE · ${item.provider} title unavailable`);
  ideTitle.title = 'IDE / provider-native title';

  const promptEl = el('p', 'prompt-title', item.prompt || '(empty prompt)');

  const evidence = el('div', 'evidence');
  for (const [label] of item.links.slice(0, 4)) {
    evidence.append(el('span', 'evidence-chip', label));
  }

  const outcomeWrap = el('div', 'outcome');
  outcomeWrap.append(
    el('div', `outcome-label ${item.kind}`, `● ${item.kindText}`),
    el('p', 'outcome-text', item.outcome),
  );

  btn.append(topline, t3Title, ideTitle, promptEl, evidence, outcomeWrap);
  btn.addEventListener('click', () => openDetail(item.id));
  stack.append(btn);

  for (const child of children) {
    stack.append(createSpawnedCard(child));
  }
  return stack;
}

function rowScrollers() {
  return [...document.querySelectorAll('.row-scroll')];
}

const syncedScrollTargets = new WeakMap();

function setRowScroll(row, targetOffset) {
  const maxScroll = Math.max(0, row.scrollWidth - row.clientWidth);
  const clamped = Math.max(0, Math.min(targetOffset, maxScroll));
  if (Math.abs(row.scrollLeft - clamped) < 1) return;
  syncedScrollTargets.set(row, clamped);
  row.scrollLeft = clamped;
}

function activeRow(rows = rowScrollers()) {
  return rows.find(row => row.dataset.repo === state.activeRepo) || rows[0] || null;
}

function alignRows(source) {
  state.rowOffset = source.scrollLeft;
  rowScrollers().forEach(row => {
    if (row !== source) setRowScroll(row, source.scrollLeft);
  });
}

function updateLockButton() {
  $('lockRows').setAttribute('aria-pressed', String(state.rowsLocked));
  $('lockRows').textContent = state.rowsLocked ? '🔗 Rows locked' : '↔ Rows independent';
  $('lockRows').title = state.rowsLocked
    ? 'Unlock to scroll each repository independently'
    : 'Re-lock and align every row to the active row';
}

function installRowScrolling() {
  const rows = rowScrollers();
  if (!state.activeRepo && rows[0]) state.activeRepo = rows[0].dataset.repo;
  rows.forEach(row => {
    const repo = row.dataset.repo;
    const initialOffset = state.rowsLocked ? state.rowOffset : (state.rowOffsets.get(repo) || 0);
    setRowScroll(row, initialOffset);
    const activate = () => { state.activeRepo = repo; };
    row.addEventListener('pointerdown', activate);
    row.addEventListener('focus', activate);
    row.addEventListener('scroll', () => {
      const expected = syncedScrollTargets.get(row);
      if (expected !== undefined) {
        syncedScrollTargets.delete(row);
        if (Math.abs(row.scrollLeft - expected) <= 1) {
          state.rowOffsets.set(repo, row.scrollLeft);
          return;
        }
      }
      activate();
      state.rowOffsets.set(repo, row.scrollLeft);
      if (state.rowsLocked) alignRows(row);
    });
    row.addEventListener('keydown', event => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      row.scrollBy({left: event.key === 'ArrowLeft' ? -260 : 260, behavior: 'smooth'});
    });
  });
}

function scrollRows(delta) {
  const rows = rowScrollers();
  const active = activeRow(rows);
  const canMove = row => (delta < 0 ? row.scrollLeft > 0 : row.scrollLeft < row.scrollWidth - row.clientWidth - 1);
  let driver = active;
  if (state.rowsLocked && (!driver || !canMove(driver))) {
    driver = rows.reduce((best, row) => {
      const span = row.scrollWidth - row.clientWidth;
      const bestSpan = best ? best.scrollWidth - best.clientWidth : -1;
      return span > bestSpan ? row : best;
    }, null);
  }
  if (driver) driver.scrollBy({left: delta, behavior: 'smooth'});
}

function renderRepoMenu() {
  const repos = (state.snapshot?.repos || []).map(r => [r.id, r.name || r.id]);
  const menu = $('repoMenu');
  menu.replaceChildren();

  const allBtn = el('button', 'repo-all', 'All repositories');
  allBtn.type = 'button';
  allBtn.id = 'selectAll';
  allBtn.addEventListener('click', () => {
    state.repos.clear();
    renderRepoMenu();
    updateRepoButton();
    renderTimeline();
  });
  menu.append(allBtn);

  for (const [repoId, name] of repos) {
    const label = el('label', 'repo-option');
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.value = repoId;
    checkbox.checked = state.repos.has(repoId);
    checkbox.addEventListener('change', () => {
      if (checkbox.checked) state.repos.add(repoId);
      else state.repos.delete(repoId);
      updateRepoButton();
      renderTimeline();
    });
    const textWrap = el('span');
    textWrap.append(document.createTextNode(name), document.createElement('br'), el('small', '', repoId));
    label.append(checkbox, textWrap);
    menu.append(label);
  }
}

function updateRepoButton() {
  const namesById = new Map((state.snapshot?.repos || []).map(r => [r.id, r.name || r.id]));
  if (!state.repos.size) {
    $('repoButton').textContent = 'All repositories';
  } else if (state.repos.size === 1) {
    const only = [...state.repos][0];
    $('repoButton').textContent = namesById.get(only) || only;
  } else {
    $('repoButton').textContent = `${state.repos.size} repositories selected`;
  }
  $('repoButton').setAttribute('aria-expanded', String(!$('repoMenu').hidden));
}

function renderTimeline() {
  const content = $('timelineContent');
  content.replaceChildren();
  const allRecords = normalizeLanes(state.snapshot);
  state.itemsById = new Map(allRecords.map(item => [item.id, item]));

  const t3Source = (state.snapshot?.sources || []).find(s => s.id === 't3_code');
  const {visibleRoots, childrenByParent} = buildView(allRecords);

  const grouped = new Map();
  for (const item of visibleRoots) {
    if (!grouped.has(item.repoId)) grouped.set(item.repoId, []);
    grouped.get(item.repoId).push(item);
  }

  const spawnedCount = visibleRoots.reduce((sum, item) => sum + (childrenByParent.get(item.id)?.length || 0), 0);
  const unlinkedCount = visibleRoots.filter(item => Boolean(item.parentThreadId)).length;
  const linkedEvidence = visibleRoots.filter(item => item.links.length > 0).length;
  const unlinkedNote = unlinkedCount ? ` · ${unlinkedCount} unlinked child` : '';
  $('summary').textContent =
    `${visibleRoots.length} prompt${visibleRoots.length === 1 ? '' : 's'} · ${spawnedCount} spawned${unlinkedNote} · ${grouped.size} repo${grouped.size === 1 ? '' : 's'} · ${linkedEvidence} evidence-linked`;

  if (!visibleRoots.length) {
    const empty = el('div', 'empty');
    if (!state.snapshot) {
      empty.append(el('strong', '', 'Snapshot unavailable'), document.createTextNode('Could not read /flightdeck.json. No synthetic rows are shown.'));
    } else if (!allRecords.length && t3Source && t3Source.availability !== 'ok') {
      empty.append(el('strong', '', 'T3 Code history unavailable'), document.createTextNode(`Source status: ${t3Source.availability}${t3Source.error ? ` (${t3Source.error})` : ''}. Missing history is not empty history.`));
    } else {
      empty.append(el('strong', '', 'No prompts in this view'), document.createTextNode('Try switching Date to "All loaded", widening the time frame, or clearing search/repository filters.'));
    }
    content.append(empty);
    return;
  }

  for (const [repoId, items] of grouped.entries()) {
    const repoName = items[0].repoName;
    const row = el('div', 'repo-row');

    const label = el('div', 'repo-label');
    label.append(
      el('div', 'repo-mark', initials(repoName)),
      el('h3', '', repoName),
      el('p', '', repoId),
      el('span', 'repo-count', `${items.length} card${items.length === 1 ? '' : 's'}${state.snapshot?.truncated ? ' (capped)' : ''}`),
    );

    const scroller = el('div', 'row-scroll');
    scroller.dataset.repo = repoId;
    scroller.tabIndex = 0;
    scroller.setAttribute('aria-label', `${repoName} activity; horizontal scrolling`);

    const track = el('div', 'track');
    for (const item of items) {
      track.append(createPromptStack(item, childrenByParent.get(item.id) || []));
    }
    scroller.append(track);
    row.append(label, scroller);
    content.append(row);
  }
  installRowScrolling();
}

function openDetail(id) {
  const item = state.itemsById.get(id);
  if (!item) return;
  const rel = item.parentThreadId ? `${item.relationship || 'subagent'} · ` : '';
  $('detailEyebrow').textContent = `${item.repoName} · ${rel}${shortTime(item.at)} · ${item.provider}`;
  $('detailTitle').textContent = item.thread;

  const lineageLine = item.parentThreadId
    ? `Parent thread: ${item.parentThreadId} (${item.relationship || 'subagent'})\nParent prompt: ${item.parentPromptId || 'unlinked (initiating prompt absent or outside window)'}`
    : 'Lineage: top-level thread';

  $('detailIdentity').textContent = [
    `T3 Code title: ${item.thread}`,
    `IDE / native title: ${item.nativeTitle || `${item.provider} · title unavailable (not supplied)`}`,
    `Native reference: ${item.nativeRef || 'not supplied'}`,
    `Thread ID: ${item.t3ThreadId || 'unavailable'}`,
    `Source: ${item.sourceRef}`,
    lineageLine,
  ].join('\n');

  $('detailPrompt').textContent = item.promptFull || '(empty prompt)';
  const basisNote = item.outcomeBasis ? `Basis: ${item.outcomeBasis} (not automatic proof of completion)` : 'Basis: run metadata only';
  const statusNote = item.runStatus ? `Run status: ${item.runStatus}${item.runCompletedAt ? ` · completed ${shortTime(item.runCompletedAt)}` : ''}` : 'Run status: unavailable';
  $('detailOutcome').textContent = `${statusNote}\n${basisNote}\n\n${item.outcome}`;

  const linksEl = $('detailLinks');
  linksEl.replaceChildren();
  for (const [label, url] of item.links) {
    if (url && url.startsWith('https://github.com/')) {
      const link = document.createElement('a');
      link.textContent = label;
      link.href = url;
      link.target = '_blank';
      link.rel = 'noreferrer';
      linksEl.append(link);
    } else {
      linksEl.append(el('span', 'evidence-chip', label));
    }
  }
  $('detailDialog').showModal();
}

async function loadSnapshot() {
  try {
    const response = await fetch('/flightdeck.json', {cache: 'no-store'});
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    state.snapshot = await response.json();
    state.failures = 0;
  } catch {
    state.failures += 1;
  }
  renderSnapshotHeader();
  renderSources();
  renderRepoMenu();
  updateRepoButton();
  renderTimeline();
}

$('repoButton').addEventListener('click', () => {
  const opening = $('repoMenu').hidden;
  $('repoMenu').hidden = !opening;
  $('repoButton').setAttribute('aria-expanded', String(opening));
});
$('dateFilter').addEventListener('change', e => { state.date = e.target.value; renderTimeline(); });
$('timeFilter').addEventListener('change', e => { state.hours = e.target.value; renderTimeline(); });
$('search').addEventListener('input', e => { state.query = e.target.value; renderTimeline(); });
$('refreshSnapshot').addEventListener('click', () => { void loadSnapshot(); });
$('lockRows').addEventListener('click', () => {
  state.rowsLocked = !state.rowsLocked;
  if (state.rowsLocked) {
    const active = activeRow();
    if (active) alignRows(active);
  }
  updateLockButton();
});
$('earlier').addEventListener('click', () => scrollRows(-520));
$('later').addEventListener('click', () => scrollRows(520));
$('closeDetail').addEventListener('click', () => $('detailDialog').close());
$('detailDialog').addEventListener('click', e => { if (e.target === $('detailDialog')) $('detailDialog').close(); });
document.addEventListener('click', e => {
  if (!e.target.closest('.field')) {
    $('repoMenu').hidden = true;
    updateRepoButton();
  }
});

updateLockButton();
void loadSnapshot();
window.setInterval(() => { void loadSnapshot(); }, POLL_MS);
