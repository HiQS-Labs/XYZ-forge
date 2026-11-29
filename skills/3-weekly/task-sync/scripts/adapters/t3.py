"""Offline normalized T3 planning and injectable native-operation orchestration."""
from datetime import datetime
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
            or row.get('parentThreadId') is not None)


def preview(transport, *, now, timezone, self_id):
    if now.tzinfo is None or not self_id:
        raise core.AdapterError('aware clock and self identity required')
    zone = ZoneInfo(timezone)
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
        if _excluded(row) or row['threadId'] == self_id:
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
            report['renamed'].append({'environmentId': row['environmentId'], 'threadId': row['threadId'], 'old': row['title'], 'new': desired, 'activity': at.isoformat()})
    return report


def apply(transport, proposals):
    results = []
    for p in proposals:
        current = transport.read_thread(p['environmentId'], p['threadId'])
        if (not isinstance(current, dict) or current.get('ok') is not True
                or current.get('complete') is not True
                or 'userActivity' not in current or 'runActivity' not in current):
            raise core.AdapterError('recheck failed')
        if _excluded(current) or current.get('title') != p['old']:
            results.append({'proposal': p, 'status': 'skipped'})
            continue
        dates = [_time(x) for x in (current['userActivity'], current['runActivity']) if x is not None]
        if not dates or max(dates).isoformat() != p['activity']:
            results.append({'proposal': p, 'status': 'skipped'})
            continue
        request_id = hashlib.sha256(repr((p['environmentId'], p['threadId'], p['old'], p['new'], p['activity'])).encode()).hexdigest()
        result = transport.rename_thread(p['environmentId'], p['threadId'], p['new'], clientRequestId=request_id)
        results.append({'proposal': p, 'status': 'requested', 'request_id': request_id, 'result': result})
    return results
