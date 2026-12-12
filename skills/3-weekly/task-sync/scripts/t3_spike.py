"""Opt-in synthetic native-shaped transport; no external I/O."""
import html
import json
import re
from adapters.t3 import units
import core


class Mock:
    def __init__(self, rows, captured_at, *, emit=True):
        self.rows = {(r['environmentId'], r['threadId']): dict(r) for r in rows}
        self.sidebar = {k: r['title'] for k, r in self.rows.items()}
        self.captured_at, self.emit = captured_at, emit
        self.sequence = 0
        self.requests, self.reads, self.calls = {}, [], 0

    def list_threads(self, *, includeSubagents):
        return {'ok': True, 'complete': True, 'captured_at': self.captured_at, 'threads': [dict(r) for r in self.rows.values() if includeSubagents or r.get('relationshipToParent') != 'subagent']}

    def read_thread(self, environmentId, threadId):
        self.reads.append((environmentId, threadId))
        return {'ok': True, 'complete': True, **self.rows[(environmentId, threadId)]}

    def rename_thread(self, environmentId, threadId, title, *, clientRequestId):
        if not isinstance(clientRequestId, str) or not clientRequestId or units(clientRequestId) > 256:
            raise core.AdapterError('invalid request ID')
        if not isinstance(title, str) or not title.strip() or units(title) > 512:
            raise core.AdapterError('invalid title')
        operation = (environmentId, threadId, title)
        if clientRequestId in self.requests:
            if self.requests[clientRequestId][0] != operation:
                raise core.AdapterError('request ID reused')
            return self.requests[clientRequestId][1]
        self.calls += 1
        title = next(line.strip() for line in re.split(r'[\r\n\u2028\u2029]', title) if line.strip())
        key = (environmentId, threadId)
        self.rows[key]['title'] = title
        if self.emit:
            self.sequence += 1
            self.sidebar[key] = title
        result = {'ok': True, 'sequence': self.sequence}
        self.requests[clientRequestId] = (operation, result)
        return result

    def render(self):
        return ''.join('<div data-key="' + html.escape(json.dumps(key), quote=True) + '">'
                       + html.escape(title) + '</div>' for key, title in self.sidebar.items())


def verify(mock, proposal):
    key = (proposal['environmentId'], proposal['threadId'])
    assert mock.read_thread(*key)['title'] == proposal['new'], 'readback differs'
    expected = '<div data-key="' + html.escape(json.dumps(key), quote=True) + '">'
    assert expected + html.escape(proposal['new']) + '</div>' in mock.render(), 'sidebar event missing'
