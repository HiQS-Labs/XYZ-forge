"""Offline T3 planner. normalize_snapshot(snapshot, self_id) returns a transport.

Snapshot has numeric captured_at, environment_id, selected_thread_ids, list_pages
and reads keyed by thread ID. Pages contain actual request and response objects.
recheck(baseline, pages, proposal) returns ready/skipped and native request IDs;
it performs no calls. T3Adapter loads this schema and only plans changes.
"""
from datetime import datetime, timezone as utc, timedelta
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import core


def _time(value):
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if dt.tzinfo is None or dt.utcoffset() is None:
            raise ValueError()
        return dt
    except (ValueError, TypeError, AttributeError) as exc:
        raise core.AdapterError('invalid aware timestamp') from exc


def units(text):
    try:
        return len(text.encode('utf-16-le')) // 2
    except UnicodeEncodeError as exc:
        raise core.AdapterError('unpaired surrogate') from exc


def _excluded(row):
    return (row.get('archived') or row.get('deleted')
            or row.get('relationshipToParent') == 'subagent'
            or row.get('parentThreadId') is not None or row.get('titleRegeneration') is not None)


def preview(transport, *, now, timezone, self_id, hours=None):
    if now.tzinfo is None or not self_id:
        raise core.AdapterError('aware clock and self identity required')
    try:
        zone = ZoneInfo(timezone)
    except (ValueError, TypeError, KeyError) as exc:
        raise core.AdapterError("invalid timezone") from exc
    inventory = transport.list_threads(includeSubagents=False)
    if not isinstance(inventory, dict) or inventory.get('ok') is not True or inventory.get('complete') is not True or not isinstance(inventory.get('threads'), list):
        raise core.AdapterError('inventory failed or incomplete')
    captured = _time(inventory.get('captured_at'))
    if not 0 <= (now - captured).total_seconds() <= 300:
        raise core.AdapterError('inventory stale')
    rows, seen = [], set()
    for row in inventory['threads']:
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k] for k in ('environmentId', 'threadId', 'title')):
            raise core.AdapterError('malformed inventory')
        key = (row['environmentId'], row['threadId'])
        if key in seen:
            raise core.AdapterError('duplicate inventory identity')
        seen.add(key)
        if _excluded(row):
            continue
        rows.append(row)
    report = core.new_ide_report()
    for row in rows:
        data = transport.read_thread(row['environmentId'], row['threadId'])
        if not isinstance(data, dict) or data.get('ok') is not True or data.get('complete') is not True or data.get('title') != row['title'] or 'userActivity' not in data or 'runActivity' not in data:
            raise core.AdapterError('failed, incomplete or drifting read')
        if _excluded(data):
            report['skipped'] += 1
            continue
        activities = [data['userActivity'], data['runActivity']]
        dates = [_time(x) for x in activities if x is not None]
        if any(x > now for x in dates):
            raise core.AdapterError('future activity')
        if not dates:
            report['skipped'] += 1
            continue
        at = max(dates)
        if hours is not None and at < captured - timedelta(hours=hours):
            report['skipped'] += 1
            continue
        base = core.clean_base(row['title'], max_length=None)
        if not base:
            report['skipped'] += 1
            continue
        desired = f'{core.local_stamp(at.astimezone(zone))} {base}'
        if units(desired) > 512:
            report['skipped'] += 1
            continue
        report['swept'] += 1
        if desired != row['title']:
            p = {'environmentId': row['environmentId'], 'threadId': row['threadId'], 'old': row['title'], 'new': desired, 'activity': at.isoformat(), 'timezone': timezone}
            p.update(callerId=self_id, projectId=row.get('projectId'))
            p.update(clientRequestId=request_id(p, 'apply'), undoClientRequestId=request_id(p, 'undo'))
            report['renamed'].append(p)
    return report


def apply(transport, proposals):
    results = []
    for p in proposals:
        current = transport.read_thread(p['environmentId'], p['threadId'])
        if (not isinstance(current, dict) or current.get('ok') is not True
                or current.get('complete') is not True
                or 'userActivity' not in current or 'runActivity' not in current):
            raise core.AdapterError('recheck failed')
        if not _still_applicable(current, p):
            results.append({'proposal': p, 'status': 'skipped'})
            continue
        rid = request_id(p, 'apply')
        result = transport.rename_thread(p['environmentId'], p['threadId'], p['new'], clientRequestId=rid)
        results.append({'proposal': p, 'status': 'requested', 'request_id': rid, 'result': result})
    return results


def request_id(proposal, purpose):
    if purpose not in ('apply', 'undo'):
        raise core.AdapterError('invalid request purpose')
    return hashlib.sha256(repr((purpose,) + tuple(proposal[k] for k in
        ('environmentId', 'threadId', 'old', 'new', 'activity'))).encode()).hexdigest()


def _still_applicable(current, proposal):
    if (_excluded(current) or current.get('threadId') != proposal['threadId']
            or current.get('title') != proposal['old']):
        return False
    dates = [_time(current[k]) for k in ('userActivity', 'runActivity') if current[k] is not None]
    if not dates:
        return False
    planned = _time(proposal['activity'])
    latest = max(dates)
    if not planned <= latest <= datetime.now(utc.utc):
        return False
    # Older proposals did not retain the zone; only their exact instant is verifiable.
    if 'timezone' not in proposal:
        return latest == planned
    zone = ZoneInfo(proposal['timezone'])
    return latest.astimezone(zone).date() == planned.astimezone(zone).date()


def _read(baseline, pages, *, rechecking=False, environment_id=None):
    if not isinstance(pages, list) or not pages:
        raise core.AdapterError('missing read pages')
    fields = ('threadId', 'projectId', 'title', 'latestRunId', 'runCount', 'archived',
              'parentThreadId', 'relationshipToParent')
    first = None
    last = -1
    user = []
    for i, envelope in enumerate(pages):
        try:
            req, res = envelope['request'], envelope['response']
            thread, runs, items = res['thread'], res['recentRuns'], res['items']
            cursor = req.get('afterPosition')
            if (req.get('view') != 'messages' or any(req.get(k) is not None for k in
                    ('beforePosition', 'itemId', 'textOffset')) or res.get('earlierPosition') is not None
                    or (cursor is not None and type(cursor) is not int)
                    or req.get('environmentId') != environment_id
                    or (i and req.get('environmentId') != pages[0]['request'].get('environmentId'))
                    or (i == 0 and cursor not in (None, -1)) or (i and cursor != last)
                    or not isinstance(items, list) or not isinstance(runs, list)):
                raise ValueError()
            if any(k not in thread for k in (*fields, 'activeRunId', 'titleRegeneration', 'status')):
                raise ValueError()
            if (thread['threadId'] != baseline['threadId'] or thread['projectId'] != baseline['projectId']
                    or req.get('threadId') != baseline['threadId']
                    or not isinstance(thread['title'], str) or not thread['title']
                    or type(thread['archived']) is not bool):
                raise ValueError()
            if first is None:
                first = thread
            elif any(first.get(k) != thread.get(k) for k in fields) or _excluded(thread):
                raise ValueError()
            if not rechecking and not _excluded(thread) and any(k in baseline and baseline[k] != thread.get(k) for k in fields):
                raise ValueError()
            count = thread['runCount']
            if type(count) is not int or count < 0:
                raise ValueError()
            if count == 0:
                if thread['latestRunId'] is not None or thread.get('activeRunId') is not None or runs:
                    raise ValueError()
            else:
                if not isinstance(thread['latestRunId'], str) or not thread['latestRunId'] or not runs or len(runs) > count or runs[0].get('runId') != thread['latestRunId']:
                    raise ValueError()
                ordinals = [r['ordinal'] for r in runs]
                if any(type(n) is not int or n <= 0 for n in ordinals) or ordinals[0] < count or any(a <= b for a, b in zip(ordinals, ordinals[1:])):
                    raise ValueError()
            run_dates = [_time(runs[0][k]) for k in ('requestedAt', 'startedAt', 'completedAt') if runs and runs[0].get(k) is not None]
            page_run_activity = max(run_dates).isoformat() if run_dates else None
            if count and not run_dates:
                raise ValueError()
            if i == 0:
                run_activity = page_run_activity
            elif page_run_activity != run_activity:
                raise ValueError()
            for item in items:
                pos = item['position']
                if type(pos) is not int or pos < 0 or pos <= last or item.get('visibility') not in ('local', 'inherited', 'synthetic') or not isinstance(item.get('type'), str) or not item['type'] or not isinstance(item.get('sourceThreadId'), str) or not item['sourceThreadId']:
                    raise ValueError()
                last = pos
                if item.get('type') == 'user_message' and item['visibility'] == 'local' and item['sourceThreadId'] == thread['threadId']:
                    user.append(_time(item['updatedAt']))
            more = res['hasMore']
            if (type(more) is not bool or 'nextPosition' not in res
                    or (res['nextPosition'] is not None and type(res['nextPosition']) is not int)
                    or res['nextPosition'] != (last if last >= 0 else None)
                    or (more and not items)):
                raise ValueError()
            if _excluded(thread):
                if len(pages) != 1:
                    raise ValueError()
                return {'ok': True, 'complete': True, **thread, 'userActivity': None, 'runActivity': None}
            if more != (i < len(pages)-1):
                raise ValueError()
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise core.AdapterError('invalid or incomplete read pages') from exc
    return {'ok': True, 'complete': True, **first, 'userActivity': max(user).isoformat() if user else None, 'runActivity': run_activity}


class _SnapshotTransport:
    def __init__(self, captured, rows, reads):
        self.captured, self.rows, self.reads = captured, rows, reads

    def list_threads(self, **kwargs):
        return {'ok': True, 'complete': True, 'captured_at': self.captured, 'threads': self.rows}

    def read_thread(self, environment_id, thread_id):
        return self.reads[thread_id]


def normalize_snapshot(snapshot, self_id):
    try:
        captured = snapshot['captured_at']
        if isinstance(captured, bool) or not isinstance(captured, (int, float)) or not math.isfinite(captured) or captured <= 0:
            raise ValueError()
        stamp = datetime.fromtimestamp(captured, utc.utc).isoformat()
        env, selected, pages, reads = (snapshot[k] for k in ('environment_id', 'selected_thread_ids', 'list_pages', 'reads'))
        if not isinstance(env, str) or not env or not self_id or not isinstance(selected, list) or len(selected) > 10 or any(not isinstance(x, str) or not x for x in selected) or len(set(selected)) != len(selected) or not isinstance(pages, list) or not 1 <= len(pages) <= 5 or not isinstance(reads, dict):
            raise ValueError()
        rows, ids, scope, identity, cursor = [], set(), None, None, 0
        for i, page in enumerate(pages):
            req, res = page['request'], page['response']
            if (type(req.get('cursor', 0)) is not int or req.get('cursor', 0) != cursor
                    or req.get('includeSubagents') is not False
                    or req.get('environmentId') != env
                    or not isinstance(res['threads'], list)):
                raise ValueError()
            query = {k: v for k, v in req.items() if k != 'cursor'}
            ident = (res['total'], res['projectId'], res['currentThreadId'])
            if (scope is not None and query != scope) or (identity is not None and ident != identity) or (ident[2] != self_id or not isinstance(ident[1], str) or not ident[1]) or type(ident[0]) is not int or ident[0] < 0:
                raise ValueError()
            scope, identity = query, ident
            for row in res['threads']:
                if any(k not in row for k in ('threadId', 'projectId', 'title', 'latestRunId', 'parentThreadId', 'relationshipToParent', 'status')):
                    raise ValueError()
                tid = row['threadId']
                if not isinstance(tid, str) or not tid or tid in ids or not isinstance(row.get('title'), str) or not row['title'] or ('projectId' in row and row['projectId'] != ident[1]):
                    raise ValueError()
                ids.add(tid)
                rows.append({**row, 'environmentId': env})
            next_cursor = res['nextCursor']
            if next_cursor is None:
                if i != len(pages)-1 or len(rows) != ident[0]:
                    raise ValueError()
            elif type(next_cursor) is not int or next_cursor <= cursor or i == len(pages)-1:
                raise ValueError()
            cursor = next_cursor
        if not set(selected) <= ids:
            raise ValueError()
        chosen = [r for r in rows if r['threadId'] in selected]
        eligible = [r for r in chosen if not _excluded(r)]
        if set(reads) != {r['threadId'] for r in eligible}:
            raise ValueError()
        normalized = {r['threadId']: _read(r, reads[r['threadId']], environment_id=env) for r in eligible}
        return _SnapshotTransport(stamp, eligible, normalized)
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError) as exc:
        raise core.AdapterError('invalid or incomplete snapshot') from exc


def recheck(baseline, pages, proposal, *, scope):
    """Bind the fresh native list context and read to the original collector and project."""
    try:
        request, response = scope['request'], scope['response']
        if (not proposal['callerId'] or response['currentThreadId'] != proposal['callerId']
                or not proposal['projectId'] or response['projectId'] != proposal['projectId']
                or baseline['projectId'] != proposal['projectId']
                or request['environmentId'] != proposal['environmentId']
                or request.get('projectId', proposal['projectId']) != proposal['projectId']):
            raise ValueError()
    except (KeyError, TypeError, ValueError) as exc:
        raise core.AdapterError('fresh caller, project or environment mismatch') from exc
    current = _read(baseline, pages, rechecking=True, environment_id=proposal['environmentId'])
    ready = _still_applicable(current, proposal)
    return {'status': 'ready' if ready else 'skipped', 'clientRequestId': request_id(proposal, 'apply'),
            'undoClientRequestId': request_id(proposal, 'undo')}


class T3Adapter:
    def __init__(self, snapshot_path, exclude_thread, timezone, apply=False):
        self.snapshot_path, self.exclude_thread, self.timezone, self.apply = snapshot_path, exclude_thread, timezone, apply

    def _snapshot(self):
        if self.apply:
            raise core.AdapterError('T3 is read-only; use native tools')
        try:
            snapshot = json.loads(Path(self.snapshot_path).read_text(encoding='utf-8'))
        except (OSError, ValueError, TypeError) as exc:
            raise core.AdapterError('T3 snapshot unreadable') from exc
        return normalize_snapshot(snapshot, self.exclude_thread)

    def doctor(self):
        preview(self._snapshot(), now=datetime.now(utc.utc), timezone=self.timezone, self_id=self.exclude_thread)
        return {'ok': True, 'reds': [], 'note': 'read-only native snapshot'}

    def sweep(self, *, hours=24, include_all=False, pin=True, pin_hours=24, unpin_days=None, include_cron=False, group=None):
        if unpin_days is not None or group:
            raise core.AdapterError('T3 does not support groups or unpinning')
        return preview(self._snapshot(), now=datetime.now(utc.utc), timezone=self.timezone, self_id=self.exclude_thread, hours=None if include_all else hours)
