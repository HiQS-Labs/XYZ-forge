// Pure timeline view logic (no DOM, no globals) so it can be exercised directly in Node.

export const MAX_ACTIVITY_PER_REPO = 24;

export function dayStart(date) {
  const d = new Date(date);
  d.setHours(0, 0, 0, 0);
  return d;
}

export function addDays(date, count) {
  const d = new Date(date);
  d.setDate(d.getDate() + count);
  return d;
}

export function sameDay(a, b) {
  return dayStart(a).getTime() === dayStart(b).getTime();
}

export function repoLinks(repoId, issues = [], prs = [], prTargets = []) {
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
  // A PR linked to a thread keeps the repository it names (often a fork), never the project's own.
  for (const target of prTargets) {
    const repo = target && typeof target.repo_id === 'string' && /^github\.com\/[^/\s]+\/[^/\s]+$/.test(target.repo_id) ? target.repo_id : null;
    if (!repo || !Number.isInteger(target.number) || target.number <= 0) continue;
    out.push([repo === repoId ? `PR #${target.number}` : `PR ${repo.slice('github.com/'.length)}#${target.number}`, `https://${repo}/pull/${target.number}`]);
  }
  return out;
}

export function windowBounds(state, now) {
  const selected = state.date === 'yesterday' ? addDays(now, -1) : now;
  const start = dayStart(selected);
  const end = addDays(start, 1);
  if (state.date === 'all') {
    if (state.hours === 'day') return {start: null, end: null};
    return {start: new Date(now.getTime() - Number(state.hours) * 3600000), end: now};
  }
  if (state.hours === 'day') return {start, end};
  const windowEnd = sameDay(selected, now) ? now : end;
  // The trailing-hours frame is an intersection with the selected calendar day, never a spill into the prior one.
  const trailing = windowEnd.getTime() - Number(state.hours) * 3600000;
  return {start: new Date(Math.max(trailing, start.getTime())), end: windowEnd};
}

export function matchesSearch(item, children, needle) {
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

export function buildView({promptRecords, activityRecords}, state, now = new Date()) {
  const {start, end} = windowBounds(state, now);
  const inWindow = item => {
    const at = new Date(item.at);
    if (start && at < start) return false;
    if (end && at >= end) return false;
    if (state.repos.size && !state.repos.has(item.repoId)) return false;
    return true;
  };

  const windowPrompts = promptRecords.filter(inWindow);
  const promptsById = new Map(windowPrompts.map(item => [item.id, item]));
  // Walk a child's exact parent links up to the first prompt that has no visible parent, so a
  // grandchild stays attached to its chain (A -> B -> C) instead of surfacing as unlinked.
  const chainTop = item => {
    const seen = new Set([item.id]);
    let current = item;
    while (current.parentThreadId && current.parentPromptId && promptsById.has(current.parentPromptId)) {
      const next = promptsById.get(current.parentPromptId);
      if (seen.has(next.id)) break;
      seen.add(next.id);
      current = next;
    }
    return current;
  };
  const roots = [];
  const childrenByParent = new Map();

  for (const item of windowPrompts) {
    const top = chainTop(item);
    if (top.id === item.id) {
      roots.push(item);
      continue;
    }
    if (!childrenByParent.has(top.id)) childrenByParent.set(top.id, []);
    childrenByParent.get(top.id).push(item);
  }
  for (const children of childrenByParent.values()) {
    children.sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  }

  const needle = state.query.trim().toLowerCase();
  const visiblePrompts = roots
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
