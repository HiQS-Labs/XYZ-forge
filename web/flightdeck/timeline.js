import {snapshotFresh, sourceStatus} from './presentation.mjs';
'use strict';

const POLL_MS = 150000;
const $ = id => document.getElementById(id);
const ACCENTS = ['accent-1', 'accent-2', 'accent-3', 'accent-4', 'accent-5', 'accent-6', 'accent-7'];
const SKIN_KEY = 'flightdeck-timeline-skin';
const THEME_KEY = 'flightdeck-theme';

function readStored(key, allowed, fallback) {
  try {
    const value = localStorage.getItem(key);
    return allowed.includes(value) ? value : fallback;
  } catch {
    return fallback;
  }
}

function writeStored(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* Storage is optional. */
  }
}

const state = {
  snapshot: null,
  stories: null,
  storyUpdate: false,
  failures: 0,
  loading: false,
  sourcesOpen: false,
  repos: new Set(),
  date: 'today',
  hours: 'day',
  query: '',
  rowsLocked: true,
  activeRepo: null,
  focusedRepo: null,
  savedWindowScrollY: 0,
  detailItem: null,
  skin: readStored(SKIN_KEY, ['classic', 'glass'], 'classic'),
  theme: readStored(THEME_KEY, ['system', 'dark', 'light'], 'system'),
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

function cleanPreviewText(raw) {
  let text = String(raw || '').trim();
  if (!text) return '';
  text = text.replace(/\[([^\]]+)\]\(https?:\/\/[^)\s]+\)/g, '$1');
  text = text.replace(/https?:\/\/github\.com\/[^/\s]+\/[^/\s]+\/(?:issues|pull)\/(\d+)[^\s)]*/gi, '#$1');
  text = text.replace(/Delegated task node:delegated-task:[^\s)\]]+/gi, match => {
    let decoded = match;
    try {
      decoded = decodeURIComponent(match);
    } catch {
      decoded = match.replace(/%3A/gi, ':');
    }
    const slug = decoded.split(':').filter(Boolean).pop();
    return slug ? `Delegated task · ${slug}` : 'Delegated task';
  });
  text = text
    .replace(/^\s{0,3}#{1,6}\s+/gm, '')
    .replace(/^\s*>\s+/gm, '')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/__([^_]+)__/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/[*`]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  return text;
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

const MAX_ACTIVITY_PER_REPO = 24;

function normalizeRecords(snapshot) {
  const promptRecords = [];
  const activityRecords = [];
  for (const repo of snapshot?.repos || []) {
    const repoName = repo.name || repo.id;
    for (const lane of repo.lanes || []) {
      const at = lane.last_prompt_at;
      if (!at || !Number.isFinite(Date.parse(at))) continue;
      const hasThreadTitle = Boolean(lane.thread_title);
      const shortSession = lane.session_id ? String(lane.session_id).slice(0, 8) : null;
      promptRecords.push({
        id: String(lane.id || `${repo.id}:${at}`),
        entryType: 'prompt',
        repoId: repo.id,
        repoName,
        at,
        hasThreadTitle,
        thread: lane.thread_title || shortSession || 'Prompt lane',
        nativeTitle: lane.native_title || null,
        nativeRef: lane.native_thread_ref || (lane.branch ? `branch · ${lane.branch}` : null),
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
        device: lane.device || null,
        branch: lane.branch || null,
        links: repoLinks(repo.id, lane.issues || [], lane.prs || []),
      });
    }

    for (const ev of repo.events || []) {
      const at = ev.occurred_at;
      if (!at || !Number.isFinite(Date.parse(at))) continue;
      const sha = ev.sha ? String(ev.sha).slice(0, 8) : null;
      const branch = ev.branch ? String(ev.branch) : null;
      const summary = String(ev.summary || 'Commit').trim();
      const links = repoLinks(repo.id, ev.issues || [], []);
      if (ev.url && typeof ev.url === 'string' && ev.url.startsWith('https://github.com/')) {
        links.unshift([sha ? `Commit ${sha}` : 'Commit', ev.url]);
      }
      activityRecords.push({
        id: String(ev.id || `event:${repo.id}:${sha || at}`),
        entryType: 'commit',
        repoId: repo.id,
        repoName,
        at,
        thread: branch ? `${branch}${sha ? ` · ${sha}` : ''}` : (sha ? `Commit ${sha}` : 'Local commit'),
        nativeTitle: `Consumer · ${ev.source_ref || 'local'}`,
        nativeRef: sha ? `sha · ${ev.sha}` : null,
        t3ThreadId: null,
        provider: ev.source_ref || 'local',
        prompt: summary.split('\n')[0],
        promptFull: summary,
        runStatus: null,
        runCompletedAt: null,
        outcome: branch ? `Observed on ${branch} via local ${ev.source_ref || 'consumer'} cache.` : `Observed via local ${ev.source_ref || 'consumer'} cache.`,
        outcomeRaw: null,
        outcomeBasis: `local ${ev.source_ref || 'consumer'} ledger`,
        kind: 'answered',
        kindText: ev.kind === 'milestone' ? 'Local milestone' : 'Local commit',
        parentThreadId: null,
        relationship: null,
        parentPromptId: null,
        sourceRef: ev.source_ref || 'local',
        device: null,
        branch,
        links,
      });
    }

    for (const pr of repo.prs || []) {
      const at = pr.updated_at;
      if (!at || !Number.isFinite(Date.parse(at))) continue;
      const stateText = pr.is_merged ? 'merged' : (pr.is_draft ? 'draft' : (pr.state || 'open'));
      const links = repoLinks(repo.id, pr.issues || [], [pr.number]);
      activityRecords.push({
        id: `pr:${repo.id}:${pr.number}`,
        entryType: 'pr',
        repoId: repo.id,
        repoName,
        at,
        thread: `PR #${pr.number} · ${stateText}`,
        nativeTitle: `Consumer · ${pr.source_ref || 'rebalance'} cache`,
        nativeRef: pr.head_sha ? `head · ${String(pr.head_sha).slice(0, 8)}` : null,
        t3ThreadId: null,
        provider: pr.source_ref || 'rebalance',
        prompt: String(pr.title || `PR #${pr.number}`),
        promptFull: String(pr.title || `PR #${pr.number}`),
        runStatus: stateText,
        runCompletedAt: null,
        outcome: pr.readiness_reason || `Cached PR state (${stateText}) from local ${pr.source_ref || 'rebalance'} consumer.`,
        outcomeRaw: null,
        outcomeBasis: `cached local ${pr.source_ref || 'rebalance'} snapshot`,
        kind: pr.is_merged ? 'reported' : 'answered',
        kindText: `Cached PR · ${stateText}`,
        parentThreadId: null,
        relationship: null,
        parentPromptId: null,
        sourceRef: pr.source_ref || 'rebalance',
        device: null,
        branch: null,
        links,
      });
    }

    for (const issue of repo.issues || []) {
      const at = issue.updated_at;
      if (!at || !Number.isFinite(Date.parse(at))) continue;
      const stateText = issue.state || 'open';
      const links = repoLinks(repo.id, [issue.number], []);
      activityRecords.push({
        id: `issue:${repo.id}:${issue.number}`,
        entryType: 'issue',
        repoId: repo.id,
        repoName,
        at,
        thread: `Issue #${issue.number} · ${stateText}`,
        nativeTitle: `Consumer · ${issue.source_ref || 'rebalance'} cache`,
        nativeRef: Array.isArray(issue.labels) && issue.labels.length ? issue.labels.slice(0, 3).join(', ') : null,
        t3ThreadId: null,
        provider: issue.source_ref || 'rebalance',
        prompt: String(issue.title || `Issue #${issue.number}`),
        promptFull: String(issue.title || `Issue #${issue.number}`),
        runStatus: stateText,
        runCompletedAt: null,
        outcome: `Cached issue (${stateText}) from local ${issue.source_ref || 'rebalance'} consumer.`,
        outcomeRaw: null,
        outcomeBasis: `cached local ${issue.source_ref || 'rebalance'} snapshot`,
        kind: stateText === 'closed' ? 'reported' : 'pending',
        kindText: `Cached issue · ${stateText}`,
        parentThreadId: null,
        relationship: null,
        parentPromptId: null,
        sourceRef: issue.source_ref || 'rebalance',
        device: null,
        branch: null,
        links,
      });
    }
  }
  promptRecords.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  activityRecords.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  return {promptRecords, activityRecords};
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
    item.entryType || '', item.sourceRef || '',
    ...item.links.map(([label]) => label), ...childText,
  ].join(' ').toLowerCase();
  return haystack.includes(needle);
}

function buildView({promptRecords, activityRecords}) {
  const now = new Date();
  const {start, end} = windowBounds(now);
  const inWindow = item => {
    const at = new Date(item.at);
    if (start && at < start) return false;
    if (end && at >= end) return false;
    if (state.repos.size && !state.repos.has(item.repoId)) return false;
    return true;
  };

  const windowPrompts = promptRecords.filter(inWindow);
  const rootsById = new Map();
  const childrenByParent = new Map();
  const unlinkedChildren = [];

  for (const item of windowPrompts) {
    if (!item.parentThreadId) {
      rootsById.set(item.id, item);
    }
  }
  for (const item of windowPrompts) {
    if (!item.parentThreadId) continue;
    if (item.parentPromptId && rootsById.has(item.parentPromptId)) {
      if (!childrenByParent.has(item.parentPromptId)) childrenByParent.set(item.parentPromptId, []);
      childrenByParent.get(item.parentPromptId).push(item);
    } else {
      unlinkedChildren.push(item);
    }
  }

  const needle = state.query.trim().toLowerCase();
  const visiblePrompts = [...rootsById.values(), ...unlinkedChildren]
    .filter(item => matchesSearch(item, childrenByParent.get(item.id) || [], needle))
    .sort((a, b) => Date.parse(a.at) - Date.parse(b.at));

  const promptRepoIds = new Set(visiblePrompts.map(item => item.repoId));
  const activityByRepo = new Map();
  for (const item of activityRecords) {
    if (promptRepoIds.has(item.repoId)) continue;
    if (!inWindow(item)) continue;
    if (!matchesSearch(item, [], needle)) continue;
    if (!activityByRepo.has(item.repoId)) activityByRepo.set(item.repoId, []);
    activityByRepo.get(item.repoId).push(item);
  }

  const repoCappedActivity = new Set();
  const visibleActivity = [];
  for (const [repoId, items] of activityByRepo.entries()) {
    items.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
    if (items.length > MAX_ACTIVITY_PER_REPO) {
      repoCappedActivity.add(repoId);
      visibleActivity.push(...items.slice(-MAX_ACTIVITY_PER_REPO));
    } else {
      visibleActivity.push(...items);
    }
  }

  return {visibleRoots: [...visiblePrompts, ...visibleActivity], childrenByParent, promptRepoIds, repoCappedActivity};
}

function renderSources() {
  const snap = state.snapshot;
  const fresh = snap ? snapshotFresh(snap) && state.failures === 0 : false;
  const metaRow = $('metaRow');
  const summary = $('summary');
  const storyStatus = $('storyStatus');
  metaRow.replaceChildren();

  if (!snap) {
    const pill = el('span', 'source-pill');
    pill.append(el('i', 'source-dot failed'), document.createTextNode('Snapshot unavailable'));
    metaRow.append(pill, summary, storyStatus);
    return;
  }

  const sources = snap.sources || [];
  let okCount = 0;
  let partialCount = 0;
  let failedCount = 0;
  let offCount = 0;
  const detailPills = [];

  for (const src of sources) {
    const info = sourceStatus(src, fresh);
    if (info.tone === 'ok') okCount += 1;
    else if (info.tone === 'partial' || info.tone === 'stale') partialCount += 1;
    else if (info.tone === 'failed' || info.tone === 'unavailable') failedCount += 1;
    else offCount += 1;

    const pill = el('span', 'source-pill');
    pill.title = info.help;
    pill.append(el('i', `source-dot ${info.tone}`), document.createTextNode(`${src.id} · ${info.label}`));
    detailPills.push(pill);
  }

  if (detailPills.length) {
    const drawer = document.createElement('details');
    drawer.className = 'source-drawer';
    drawer.open = state.sourcesOpen;
    drawer.addEventListener('toggle', () => { state.sourcesOpen = drawer.open; });

    const parts = [];
    if (okCount) parts.push(`${okCount} ok`);
    if (partialCount) parts.push(`${partialCount} partial`);
    if (failedCount) parts.push(`${failedCount} failed`);
    if (offCount) parts.push(`${offCount} off`);
    const drawerTone = failedCount ? 'failed' : (partialCount ? 'partial' : (okCount ? 'ok' : 'stale'));

    const toggle = el('summary', 'source-pill source-drawer-toggle');
    toggle.title = 'Click to inspect individual local connector statuses';
    toggle.append(
      el('i', `source-dot ${drawerTone}`),
      document.createTextNode(`Sources · ${parts.join(' · ') || 'none'} ▾`),
    );

    const list = el('div', 'source-drawer-list');
    list.append(...detailPills);
    drawer.append(toggle, list);
    metaRow.append(drawer);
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
  metaRow.append(covPill, summary, storyStatus);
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

  const prefix = child.sourceRef === 't3_code' && child.hasThreadTitle ? 'T3 · ' : 'Session · ';
  const t3Title = el('strong', 'spawned-t3', `${prefix}${child.thread}`);
  t3Title.title = 'T3 Code / session title';
  btn.append(meta, t3Title);

  if (child.nativeTitle) {
    const ideTitle = el('span', 'spawned-ide', `IDE · ${child.nativeTitle}`);
    ideTitle.title = 'IDE / provider-native title';
    btn.append(ideTitle);
  }

  const ref = el('span', 'spawned-ref', child.nativeRef || child.provider);
  btn.append(ref);
  btn.addEventListener('click', () => openDetail(child.id));
  return btn;
}

function createPromptStack(item, children) {
  const stack = el('div', 'prompt-stack');
  const isPrompt = item.entryType === 'prompt';
  const isUnlinkedChild = isPrompt && Boolean(item.parentThreadId);
  const baseClass = !isPrompt
    ? 'prompt-card activity-card'
    : (isUnlinkedChild ? 'prompt-card unlinked-child' : 'prompt-card');
  const btn = el('button', `${baseClass} status-${item.kind}`);
  btn.type = 'button';
  btn.dataset.id = item.id;
  const previewPrompt = cleanPreviewText(item.prompt) || '(empty)';
  btn.setAttribute('aria-label', `Open ${item.entryType} details: ${previewPrompt}`);

  const topline = el('div', 'card-topline');
  const t = el('time', '', shortTime(item.at));
  t.dateTime = item.at;
  const roleTag = !isPrompt
    ? (item.entryType === 'commit' ? 'Commit' : item.entryType === 'pr' ? 'PR' : 'Issue')
    : (isUnlinkedChild ? `↳ ${item.relationship || 'child'} · unlinked` : 'Prompt');
  topline.append(t, el('span', '', roleTag), el('span', 'provider', item.provider));

  const titlePrefix = !isPrompt
    ? ''
    : (item.sourceRef === 't3_code' && item.hasThreadTitle ? 'T3 · ' : 'Session · ');
  const t3Title = el('div', 'thread-title', `${titlePrefix}${item.thread}`);
  t3Title.title = isPrompt ? 'T3 Code / session title' : 'Local consumer record';

  btn.append(topline, t3Title);

  if (!isPrompt && item.nativeTitle) {
    const ideTitle = el('div', 'ide-title', item.nativeTitle);
    ideTitle.title = 'Local consumer source';
    btn.append(ideTitle);
  } else if (isPrompt && item.nativeTitle) {
    const ideTitle = el('div', 'ide-title', `IDE · ${item.nativeTitle}`);
    ideTitle.title = 'IDE / provider-native title';
    btn.append(ideTitle);
  }

  const promptEl = el('p', 'prompt-title', previewPrompt);
  btn.append(promptEl);

  if (item.links.length) {
    const evidence = el('div', 'evidence');
    const maxChips = 3;
    for (const [label] of item.links.slice(0, maxChips)) {
      evidence.append(el('span', 'evidence-chip', label));
    }
    if (item.links.length > maxChips) {
      const more = el('span', 'evidence-chip more-chip', `+${item.links.length - maxChips}`);
      more.title = item.links.slice(maxChips).map(([label]) => label).join(', ');
      evidence.append(more);
    }
    btn.append(evidence);
  }

  const outcomeWrap = el('div', 'outcome');
  outcomeWrap.append(el('div', `outcome-label ${item.kind}`, `● ${item.kindText}`));
  const showOutcomeText = !isPrompt || Boolean(item.outcomeRaw) || item.kind === 'running' || item.kind === 'failed';
  if (showOutcomeText) {
    const previewOutcome = cleanPreviewText(item.outcome);
    if (previewOutcome) {
      outcomeWrap.append(el('p', 'outcome-text', previewOutcome));
    }
  }

  btn.append(outcomeWrap);
  btn.addEventListener('click', () => openDetail(item.id));
  stack.append(btn);

  for (const child of children) {
    stack.append(createSpawnedCard(child));
  }
  return stack;
}

function rowScrollers() {
  if (state.focusedRepo) {
    const focused = document.querySelector('.repo-row.is-focused .row-scroll');
    return focused ? [focused] : [];
  }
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

function updateScrollControls() {
  const rows = rowScrollers();
  let canLeft = false;
  let canRight = false;
  const targets = state.rowsLocked || state.focusedRepo ? rows : (activeRow(rows) ? [activeRow(rows)] : []);

  for (const row of rows) {
    const maxScroll = Math.max(0, row.scrollWidth - row.clientWidth);
    const leftEdge = row.scrollLeft > 4;
    const rightEdge = row.scrollLeft < maxScroll - 4;
    const fadeHost = row.parentElement?.classList.contains('row-scroll-wrap') ? row.parentElement : row;
    fadeHost.classList.toggle('can-scroll-left', leftEdge);
    fadeHost.classList.toggle('can-scroll-right', rightEdge);
  }
  for (const row of targets) {
    const maxScroll = Math.max(0, row.scrollWidth - row.clientWidth);
    if (row.scrollLeft > 2) canLeft = true;
    if (row.scrollLeft < maxScroll - 2) canRight = true;
  }

  const earlierBtn = $('earlier');
  const laterBtn = $('later');
  const nowBtn = $('jumpNow');
  if (earlierBtn) earlierBtn.disabled = !canLeft;
  if (laterBtn) laterBtn.disabled = !canRight;
  if (nowBtn) {
    nowBtn.disabled = !canRight;
    nowBtn.classList.toggle('at-latest', !canRight && rows.length > 0);
    nowBtn.title = !canRight && rows.length > 0
      ? 'Already viewing the latest cards'
      : 'Jump to current time (furthest right) [N]';
  }
}

function updateLockButton() {
  $('lockRows').setAttribute('aria-pressed', String(state.rowsLocked));
  $('lockRows').textContent = state.rowsLocked ? '🔗 Rows locked' : '↔ Rows independent';
  $('lockRows').title = state.rowsLocked
    ? 'Unlock to scroll each repository independently'
    : 'Re-lock and align every row to the active row';
}

function installRowScrolling() {
  const rows = [...document.querySelectorAll('.row-scroll')];
  if (!state.activeRepo && rows[0]) state.activeRepo = rows[0].dataset.repo;
  rows.forEach(row => {
    const repo = row.dataset.repo;
    const initialOffset = (state.rowsLocked && !state.focusedRepo) ? state.rowOffset : (state.rowOffsets.get(repo) || 0);
    setRowScroll(row, initialOffset);
    const activate = () => {
      state.activeRepo = repo;
      updateScrollControls();
    };
    row.addEventListener('pointerdown', activate);
    row.addEventListener('focus', activate);
    row.addEventListener('scroll', () => {
      const expected = syncedScrollTargets.get(row);
      if (expected !== undefined) {
        syncedScrollTargets.delete(row);
        if (Math.abs(row.scrollLeft - expected) <= 1) {
          state.rowOffsets.set(repo, row.scrollLeft);
          updateScrollControls();
          return;
        }
      }
      state.activeRepo = repo;
      state.rowOffsets.set(repo, row.scrollLeft);
      if (state.rowsLocked && !state.focusedRepo) alignRows(row);
      updateScrollControls();
    });
    row.addEventListener('keydown', event => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      row.scrollBy({left: event.key === 'ArrowLeft' ? -280 : 280, behavior: 'smooth'});
    });
  });
  updateScrollControls();
}

function scrollRows(delta) {
  const rows = rowScrollers();
  const active = activeRow(rows);
  const canMove = row => (delta < 0 ? row.scrollLeft > 0 : row.scrollLeft < row.scrollWidth - row.clientWidth - 1);
  let driver = active;
  if (state.rowsLocked && !state.focusedRepo && (!driver || !canMove(driver))) {
    driver = rows.reduce((best, row) => {
      const span = row.scrollWidth - row.clientWidth;
      const bestSpan = best ? best.scrollWidth - best.clientWidth : -1;
      return span > bestSpan ? row : best;
    }, null);
  }
  if (driver) driver.scrollBy({left: delta, behavior: 'smooth'});
}

function jumpToNow() {
  const rows = rowScrollers();
  if (!rows.length) return;
  let driver = activeRow(rows);
  if (state.rowsLocked && !state.focusedRepo) {
    driver = rows.reduce((best, row) => {
      const span = row.scrollWidth - row.clientWidth;
      const bestSpan = best ? best.scrollWidth - best.clientWidth : -1;
      return span > bestSpan ? row : best;
    }, null);
  }
  if (!driver) return;
  const maxScroll = Math.max(0, driver.scrollWidth - driver.clientWidth);
  if (Math.abs(driver.scrollLeft - maxScroll) <= 1) {
    if (state.rowsLocked && !state.focusedRepo) alignRows(driver);
    updateScrollControls();
    return;
  }
  driver.scrollTo({left: maxScroll, behavior: 'smooth'});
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

async function updateStory(action, payload) {
  if (state.storyUpdate) return;
  state.storyUpdate = true;
  const status = $('storyStatus');
  status.textContent = action === 'story' ? 'Generating with Haiku…' : 'Saving favorite…';
  try {
    const response = await fetch(`/flightdeck/${action}`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    if (action === 'favorite') {
      state.stories = result;
    } else {
      state.stories.blocks = state.stories.blocks.map(block => block.key === result.key ? result : block);
    }
    status.textContent = action === 'story' ? 'Story saved for Git Pulse Sync.' : 'Favorite saved for Git Pulse Sync.';
    renderTimeline();
  } catch (error) {
    status.textContent = error.message || 'Flightdeck update failed.';
  } finally {
    state.storyUpdate = false;
  }
}

const nativeSpeech = window.webkit?.messageHandlers?.storySpeech;
let activeSpeech;

function updateSpeechButtons() {
  for (const button of document.querySelectorAll('.story-speech')) {
    const playing = button.dataset.story === activeSpeech?.key;
    button.textContent = playing ? 'Stop reading' : 'Play summary';
  }
}

function toggleStorySpeech(block) {
  const wasPlaying = activeSpeech?.key === block.key;
  activeSpeech = null;
  if (nativeSpeech) {
    if (wasPlaying) {
      nativeSpeech.postMessage(null).catch(() => {});
      updateSpeechButtons();
      return;
    }
  } else {
    window.speechSynthesis.cancel();
    if (wasPlaying) {
      updateSpeechButtons();
      return;
    }
  }

  const playback = {key: block.key};
  activeSpeech = playback;
  const finish = (error) => {
    if (activeSpeech !== playback) return;
    activeSpeech = null;
    updateSpeechButtons();
    if (error) $('storyStatus').textContent = error;
  };
  if (nativeSpeech) {
    nativeSpeech.postMessage(block.summary).then(() => finish(), () => finish('Could not play the summary.'));
  } else {
    const voices = window.speechSynthesis.getVoices().filter(voice => voice.localService);
    const voice = voices.find(voice => voice.lang.startsWith('en')) || voices[0];
    if (!voice) {
      finish('No local speech voice is available in this browser.');
      return;
    }
    const utterance = new SpeechSynthesisUtterance(block.summary);
    utterance.voice = voice;
    utterance.onend = () => finish();
    utterance.onerror = () => finish('Could not play the summary.');
    window.speechSynthesis.speak(utterance);
  }
  updateSpeechButtons();
}

function renderTimeline() {
  const content = $('timelineContent');
  content.replaceChildren();
  const normalized = normalizeRecords(state.snapshot);
  const allItems = [...normalized.promptRecords, ...normalized.activityRecords];
  state.itemsById = new Map(allItems.map(item => [item.id, item]));

  const t3Source = (state.snapshot?.sources || []).find(s => s.id === 't3_code');
  const {visibleRoots, childrenByParent, promptRepoIds, repoCappedActivity} = buildView(normalized);

  const grouped = new Map();
  for (const item of visibleRoots) {
    if (!grouped.has(item.repoId)) grouped.set(item.repoId, []);
    grouped.get(item.repoId).push(item);
  }

  const orderedRows = [...grouped.entries()].sort((a, b) => {
    const aHasPrompts = promptRepoIds.has(a[0]) ? 1 : 0;
    const bHasPrompts = promptRepoIds.has(b[0]) ? 1 : 0;
    if (aHasPrompts !== bHasPrompts) return bHasPrompts - aHasPrompts;
    const aLatest = Date.parse(a[1][a[1].length - 1].at) || 0;
    const bLatest = Date.parse(b[1][b[1].length - 1].at) || 0;
    return bLatest - aLatest;
  });

  const promptCount = visibleRoots.filter(item => item.entryType === 'prompt').length;
  const activityCount = visibleRoots.length - promptCount;
  const spawnedCount = visibleRoots.reduce((sum, item) => sum + (childrenByParent.get(item.id)?.length || 0), 0);
  const unlinkedCount = visibleRoots.filter(item => Boolean(item.parentThreadId)).length;
  const unlinkedNote = unlinkedCount ? ` · ${unlinkedCount} unlinked child` : '';
  const activityNote = activityCount ? ` · ${activityCount} repo update${activityCount === 1 ? '' : 's'}` : '';
  $('summary').textContent =
    `${promptCount} prompt${promptCount === 1 ? '' : 's'} · ${spawnedCount} spawned${unlinkedNote}${activityNote} · ${orderedRows.length} active repo${orderedRows.length === 1 ? '' : 's'}`;

  if (!orderedRows.length) {
    state.focusedRepo = null;
    syncRepoFocusUI();
    const empty = el('div', 'empty');
    if (!state.snapshot) {
      empty.append(el('strong', '', 'Snapshot unavailable'), document.createTextNode('Could not read /flightdeck.json. No synthetic rows are shown.'));
    } else if (!allItems.length && t3Source && t3Source.availability !== 'ok') {
      empty.append(el('strong', '', 'Local activity unavailable'), document.createTextNode(`Source status: ${t3Source.availability}${t3Source.error ? ` (${t3Source.error})` : ''}. Missing history is not empty history.`));
    } else {
      empty.append(el('strong', '', 'No activity in this view'), document.createTextNode('Try switching Date to "All loaded", widening the time frame, or clearing search/repository filters.'));
    }
    content.append(empty);
    return;
  }

  orderedRows.forEach(([repoId, items], rowIndex) => {
    const repoName = items[0].repoName;
    const hasPrompts = promptRepoIds.has(repoId);
    const sources = [...new Set(items.map(i => i.sourceRef))].join(', ');
    const row = el('div', `repo-row ${ACCENTS[rowIndex % ACCENTS.length]}`);
    row.dataset.repo = repoId;

    const label = el('div', 'repo-label');
    label.tabIndex = 0;
    label.setAttribute('role', 'button');
    label.setAttribute('aria-label', `Focus on ${repoName}`);
    label.setAttribute('aria-pressed', 'false');
    label.dataset.repoName = repoName;

    const closeBtn = el('button', 'repo-focus-close', '×');
    closeBtn.type = 'button';
    closeBtn.hidden = true;
    closeBtn.setAttribute('aria-label', `Exit ${repoName} focus mode`);
    closeBtn.title = 'Exit repo focus mode (Esc)';
    closeBtn.addEventListener('click', event => {
      event.stopPropagation();
      exitFocusedRepo(label);
    });

    label.addEventListener('click', event => {
      if (event.target.closest('button')) return;
      if (state.focusedRepo !== repoId) setFocusedRepo(repoId);
    });
    label.addEventListener('keydown', event => {
      if (event.target !== label) return;
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        if (state.focusedRepo !== repoId) setFocusedRepo(repoId);
      }
    });

    const countSuffix = repoCappedActivity.has(repoId)
      ? ` (latest ${MAX_ACTIVITY_PER_REPO})`
      : (hasPrompts && state.snapshot?.truncated ? ' (capped)' : '');
    label.append(
      closeBtn,
      el('div', 'repo-mark', initials(repoName)),
      el('h3', '', repoName),
      el('p', '', repoId),
      el('span', 'repo-count', `${items.length} ${hasPrompts ? 'prompt' : 'update'}${items.length === 1 ? '' : 's'}${countSuffix}`),
      el('span', 'repo-sources', sources),
      el('span', 'repo-focus-hint', 'Click to focus'),
    );

    if (state.stories?.enabled) {
      const starred = state.stories.favorites.includes(repoId);
      const star = el('button', 'icon-button repo-star', starred ? '★' : '☆');
      star.type = 'button';
      star.title = `Favorite ${repoName}`;
      star.setAttribute('aria-label', star.title);
      star.setAttribute('aria-pressed', String(starred));
      star.addEventListener('click', () => void updateStory('favorite', {repo_id: repoId, starred: !starred}));
      label.append(star);
    }

    const scrollerWrap = el('div', 'row-scroll-wrap');
    const scroller = el('div', 'row-scroll');
    scroller.dataset.repo = repoId;
    scroller.tabIndex = 0;
    scroller.setAttribute('aria-label', `${repoName} activity; horizontal scrolling`);

    const track = el('div', 'track');
    for (const item of items) {
      track.append(createPromptStack(item, childrenByParent.get(item.id) || []));
    }
    const columns = new Map(items.map((item, index) => [item.id, index + 1]));
    for (const block of state.stories?.blocks || []) {
      if (block.repo_id !== repoId) continue;
      const visible = block.prompt_ids.map(id => columns.get(id)).filter(Boolean);
      if (!visible.length) continue;
      track.classList.add('has-stories');
      const story = el('article', 'story-block');
      story.style.gridColumn = `${Math.min(...visible)} / ${Math.max(...visible) + 1}`;
      const storyContent = el('div', 'story-content');
      const time = `${shortTime(block.start)}–${shortTime(block.end)} · ${block.prompt_ids.length} prompts`;
      if (block.summary) {
        storyContent.append(el('small', '', `AI story · ${block.model} · ${time}`),
          el('strong', '', block.title), el('p', '', block.summary));
        if (nativeSpeech || window.speechSynthesis) {
          const play = el('button', 'icon-button story-speech',
            activeSpeech?.key === block.key ? 'Stop reading' : 'Play summary');
          play.type = 'button';
          play.dataset.story = block.key;
          play.addEventListener('click', () => toggleStorySpeech(block));
          storyContent.append(play);
        }
      } else {
        const generate = el('button', 'icon-button', 'Summarize with Haiku');
        generate.type = 'button';
        generate.disabled = !state.stories.can_generate;
        generate.title = generate.disabled
          ? 'Claude Code is required'
          : 'Send prompt and outcome excerpts for this block to Haiku';
        generate.addEventListener('click', () => void updateStory('story', {repo_id: repoId, key: block.key}));
        storyContent.append(el('small', '', time), generate);
      }
      story.append(storyContent);
      track.append(story);
    }
    scroller.append(track);
    scrollerWrap.append(scroller);
    row.append(label, scrollerWrap);
    content.append(row);
  });
  installRowScrolling();
  syncRepoFocusUI();
}

function activeFilterSummary() {
  const dateLabel = $('dateFilter')?.selectedOptions?.[0]?.textContent || state.date;
  const timeText = $('timeFilter')?.selectedOptions?.[0]?.textContent || state.hours;
  const parts = [dateLabel, timeText];
  if (state.query.trim()) parts.push(`search: “${state.query.trim()}”`);
  parts.push('click a prompt for evidence');
  return parts.join(' · ');
}

function syncRepoFocusUI() {
  const rows = [...document.querySelectorAll('.repo-row')];
  if (state.focusedRepo && !rows.some(row => row.dataset.repo === state.focusedRepo)) {
    state.focusedRepo = null;
  }
  document.body.classList.toggle('repo-focus', Boolean(state.focusedRepo));
  let focusedName = null;
  for (const row of rows) {
    const isFocused = Boolean(state.focusedRepo && row.dataset.repo === state.focusedRepo);
    row.classList.toggle('is-focused', isFocused);
    const label = row.querySelector('.repo-label');
    const closeBtn = row.querySelector('.repo-focus-close');
    if (label) {
      const repoName = label.dataset.repoName || row.dataset.repo || 'repository';
      if (isFocused) focusedName = repoName;
      label.setAttribute('aria-pressed', String(isFocused));
      label.title = isFocused ? '' : `Click to focus on ${repoName}`;
    }
    if (closeBtn) closeBtn.hidden = !isFocused;
  }
  const titleEl = $('timeline-title');
  const subheadEl = $('timelineSubhead');
  const exitBtn = $('exitFocus');
  if (titleEl) titleEl.textContent = focusedName ? `Focused: ${focusedName}` : 'Activity timeline';
  if (subheadEl) subheadEl.textContent = focusedName ? activeFilterSummary() : 'Oldest → latest · click a prompt for evidence';
  if (exitBtn) exitBtn.hidden = !focusedName;
  updateScrollControls();
}

function setFocusedRepo(repoId) {
  const nextRepo = repoId || null;
  const wasFocused = Boolean(state.focusedRepo);
  if (nextRepo && !wasFocused) {
    state.savedWindowScrollY = window.scrollY || 0;
  }
  state.focusedRepo = nextRepo;
  if (state.focusedRepo) {
    state.activeRepo = state.focusedRepo;
    $('repoMenu').hidden = true;
    updateRepoButton();
  }
  syncRepoFocusUI();
  if (!state.focusedRepo && wasFocused) {
    try {
      window.scrollTo({top: state.savedWindowScrollY, behavior: 'instant'});
    } catch {
      window.scrollTo(0, state.savedWindowScrollY);
    }
  } else if (state.focusedRepo) {
    window.scrollTo(0, 0);
  }
}

function exitFocusedRepo(returnLabel) {
  const label = returnLabel || document.querySelector('.repo-row.is-focused .repo-label');
  setFocusedRepo(null);
  if (label) {
    try {
      label.focus({preventScroll: true});
    } catch {
      label.focus();
    }
  }
}

function appendIdentityRows(container, rows) {
  container.replaceChildren();
  for (const [term, value] of rows) {
    container.append(el('dt', '', term), el('dd', '', value));
  }
}

async function copyTextWithFeedback(button, text, defaultLabel) {
  if (!text) return;
  let ok = false;
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      ok = true;
    }
  } catch {
    ok = false;
  }
  button.textContent = ok ? 'Copied ✓' : 'Copy failed';
  button.classList.toggle('copied', ok);
  window.setTimeout(() => {
    button.textContent = defaultLabel;
    button.classList.remove('copied');
  }, 1600);
}

function openDetail(id) {
  const item = state.itemsById.get(id);
  if (!item) return;
  state.detailItem = item;
  const isPrompt = item.entryType === 'prompt';
  const rel = item.parentThreadId ? `${item.relationship || 'subagent'} · ` : '';
  $('detailEyebrow').textContent = `${item.repoName} · ${rel}${shortTime(item.at)} · ${item.provider}`;
  $('detailTitle').textContent = item.thread;

  const copyIdBtn = $('copyDetailId');
  const copyPromptBtn = $('copyDetailPrompt');
  if (copyIdBtn) {
    const idValue = item.t3ThreadId || item.nativeRef || item.id;
    copyIdBtn.textContent = 'Copy ID';
    copyIdBtn.classList.remove('copied');
    copyIdBtn.disabled = !idValue;
  }
  if (copyPromptBtn) {
    copyPromptBtn.textContent = 'Copy prompt';
    copyPromptBtn.classList.remove('copied');
    copyPromptBtn.disabled = !item.promptFull;
  }

  if (isPrompt) {
    const lineageRows = item.parentThreadId
      ? [
          ['Parent thread', `${item.parentThreadId} (${item.relationship || 'subagent'})`],
          ['Parent prompt', item.parentPromptId || 'unlinked (initiating prompt absent or outside window)'],
        ]
      : [['Lineage', 'Top-level thread']];

    appendIdentityRows($('detailIdentity'), [
      ['T3 / session title', item.thread],
      ['IDE / native title', item.nativeTitle || `${item.provider} · title unavailable (not supplied)`],
      ['Native reference', item.nativeRef || 'not supplied'],
      ['Thread / session ID', item.t3ThreadId || 'unavailable'],
      ['Local source', `${item.sourceRef}${item.device ? ` · ${item.device}` : ''}`],
      ...lineageRows,
    ]);
    const basisNote = item.outcomeBasis ? `Basis: ${item.outcomeBasis} (not automatic proof of completion)` : 'Basis: run metadata only';
    const statusNote = item.runStatus ? `Run status: ${item.runStatus}${item.runCompletedAt ? ` · completed ${shortTime(item.runCompletedAt)}` : ''}` : 'Run status: unavailable';
    $('detailOutcome').textContent = `${statusNote}\n${basisNote}\n\n${item.outcome}`;
  } else {
    appendIdentityRows($('detailIdentity'), [
      ['Activity type', item.kindText],
      ['Local source', `${item.sourceRef} (read-only local cache, zero direct GitHub calls)`],
      ['Reference', item.nativeRef || item.thread],
      ['Observed at', item.at],
    ]);
    $('detailOutcome').textContent = `Basis: ${item.outcomeBasis || 'local consumer cache'}\n\n${item.outcome}`;
  }

  $('detailPrompt').textContent = item.promptFull || '(empty)';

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
  if (state.loading) return;
  state.loading = true;
  const refreshBtn = $('refreshSnapshot');
  if (refreshBtn) {
    refreshBtn.disabled = true;
    refreshBtn.textContent = '↻ Refreshing…';
  }
  try {
    const response = await fetch('/flightdeck/timeline.json', {cache: 'no-store'});
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    state.snapshot = data.snapshot;
    if (!state.storyUpdate) {
      state.stories = data.stories;
      if (!state.stories.enabled) $('storyStatus').textContent = 'Git Pulse fleet enrollment is required to save favorites and stories.';
    }
    state.failures = 0;
  } catch {
    state.failures += 1;
  } finally {
    state.loading = false;
    if (refreshBtn) {
      refreshBtn.disabled = false;
      refreshBtn.textContent = '↻ Refresh';
    }
  }
  renderSnapshotHeader();
  renderSources();
  renderRepoMenu();
  updateRepoButton();
  renderTimeline();
}

function applySkin() {
  document.documentElement.dataset.skin = state.skin;
  const btn = $('skinToggle');
  if (btn) {
    btn.textContent = state.skin === 'classic' ? 'Skin: Classic' : 'Skin: Liquid Glass';
    btn.setAttribute('aria-pressed', String(state.skin === 'glass'));
  }
}

function toggleSkin() {
  state.skin = state.skin === 'classic' ? 'glass' : 'classic';
  writeStored(SKIN_KEY, state.skin);
  applySkin();
}

function applyTheme() {
  document.documentElement.dataset.theme = state.theme === 'system' ? '' : state.theme;
  const btn = $('themeToggle');
  if (btn) btn.textContent = `Theme: ${state.theme}`;
}

function cycleTheme() {
  state.theme = state.theme === 'system' ? 'dark' : state.theme === 'dark' ? 'light' : 'system';
  writeStored(THEME_KEY, state.theme);
  applyTheme();
}

function isEditableTarget(target) {
  if (!target) return false;
  const tag = target.tagName;
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || Boolean(target.isContentEditable);
}

$('skinToggle').addEventListener('click', toggleSkin);
$('themeToggle').addEventListener('click', cycleTheme);
$('repoButton').addEventListener('click', () => {
  const opening = $('repoMenu').hidden;
  $('repoMenu').hidden = !opening;
  $('repoButton').setAttribute('aria-expanded', String(opening));
});
$('dateFilter').addEventListener('change', e => { state.date = e.target.value; renderTimeline(); });
$('timeFilter').addEventListener('change', e => { state.hours = e.target.value; renderTimeline(); });
$('search').addEventListener('input', e => { state.query = e.target.value; renderTimeline(); });
$('refreshSnapshot').addEventListener('click', () => { void loadSnapshot(); });
$('exitFocus').addEventListener('click', () => exitFocusedRepo());
$('lockRows').addEventListener('click', () => {
  state.rowsLocked = !state.rowsLocked;
  if (state.rowsLocked) {
    const active = activeRow();
    if (active) alignRows(active);
  }
  updateLockButton();
  updateScrollControls();
});
$('earlier').addEventListener('click', () => scrollRows(-560));
$('later').addEventListener('click', () => scrollRows(560));
$('jumpNow').addEventListener('click', jumpToNow);
$('copyDetailId').addEventListener('click', () => {
  const item = state.detailItem;
  if (!item) return;
  void copyTextWithFeedback($('copyDetailId'), item.t3ThreadId || item.nativeRef || item.id, 'Copy ID');
});
$('copyDetailPrompt').addEventListener('click', () => {
  const item = state.detailItem;
  if (!item) return;
  void copyTextWithFeedback($('copyDetailPrompt'), item.promptFull || '', 'Copy prompt');
});
$('closeDetail').addEventListener('click', () => $('detailDialog').close());
$('detailDialog').addEventListener('click', e => { if (e.target === $('detailDialog')) $('detailDialog').close(); });
document.addEventListener('click', e => {
  if (!e.target.closest('.field')) {
    $('repoMenu').hidden = true;
    updateRepoButton();
  }
});
window.addEventListener('resize', updateScrollControls);
document.addEventListener('keydown', e => {
  if ($('detailDialog').open) return;
  if (e.key === 'Escape' && !e.repeat) {
    if (!$('repoMenu').hidden) {
      e.preventDefault();
      $('repoMenu').hidden = true;
      updateRepoButton();
      $('repoButton').focus();
      return;
    }
    if (e.target === $('search')) {
      e.preventDefault();
      if ($('search').value) {
        $('search').value = '';
        state.query = '';
        renderTimeline();
      } else {
        $('search').blur();
      }
      return;
    }
    if (state.focusedRepo) {
      e.preventDefault();
      exitFocusedRepo();
      return;
    }
  }
  if (e.metaKey || e.ctrlKey || e.altKey || isEditableTarget(e.target)) return;
  if (e.key === '/') {
    e.preventDefault();
    $('search').focus();
    $('search').select();
    return;
  }
  if ((e.key === 'n' || e.key === 'N') && !e.repeat) {
    e.preventDefault();
    jumpToNow();
    return;
  }
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    if (e.target?.classList?.contains('row-scroll')) return;
    e.preventDefault();
    scrollRows(e.key === 'ArrowLeft' ? -280 : 280);
  }
});

applySkin();
applyTheme();
updateLockButton();
void loadSnapshot();
window.setInterval(() => { void loadSnapshot(); }, POLL_MS);
