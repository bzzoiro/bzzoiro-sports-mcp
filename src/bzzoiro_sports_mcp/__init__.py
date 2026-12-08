"""Bzzoiro Sports Data MCP server (stdio).

A local MCP server for clients that only speak stdio. Every JSON-RPC message
read from stdin is forwarded to the hosted Bzzoiro Sports Data MCP endpoint
with your API key, and the reply is written to stdout. Tools, schemas and data
all come from the hosted server, so this bridge never needs updating when tools
are added.

Environment:
  BSD_API_KEY   required: your API key from https://sports.bzzoiro.com
  BSD_MCP_URL   optional: endpoint, default https://sports.bzzoiro.com/mcp
                (e.g. https://sports.bzzoiro.com/tennis/mcp for tennis)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

__version__ = '1.0.0'
DEFAULT_URL = 'https://sports.bzzoiro.com/mcp'
TIMEOUT = 60


def _error(req_id, code: int, message: str) -> dict:
    return {'jsonrpc': '2.0', 'id': req_id, 'error': {'code': code, 'message': message}}


def _parse(body: str):
    """The endpoint answers JSON, or a server-sent-events frame carrying JSON."""
    body = body.strip()
    if not body:
        return None
    if body.startswith('{') or body.startswith('['):
        return json.loads(body)
    data = [line[5:].strip() for line in body.splitlines() if line.startswith('data:')]
    return json.loads(data[-1]) if data else None


def forward(message: dict, url: str, key: str, session: dict) -> dict | None:
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json, text/event-stream',
        'User-Agent': f'bzzoiro-sports-mcp/{__version__}',
    }
    if key:
        headers['Authorization'] = f'Token {key}'
    if session.get('id'):
        headers['Mcp-Session-Id'] = session['id']
    req = urllib.request.Request(url, data=json.dumps(message).encode(), headers=headers)
    req_id = message.get('id')
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            sid = resp.headers.get('Mcp-Session-Id')
            if sid:
                session['id'] = sid
            reply = _parse(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        detail = e.read().decode('utf-8', 'replace')[:300]
        try:
            reply = _parse(detail)
        except ValueError:
            reply = None
        if reply is None and req_id is not None:
            hint = ' Set BSD_API_KEY to your key from https://sports.bzzoiro.com.' if e.code in (401, 403) else ''
            return _error(req_id, -32000, f'HTTP {e.code} from {url}: {detail or e.reason}.{hint}')
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return _error(req_id, -32000, f'Could not reach {url}: {e}') if req_id is not None else None
    # Notifications (no id) get no reply on stdio, whatever the server sent.
    return reply if req_id is not None else None


def main() -> None:
    url = os.environ.get('BSD_MCP_URL', DEFAULT_URL).strip() or DEFAULT_URL
    key = os.environ.get('BSD_API_KEY', '').strip()
    if not key:
        print('bzzoiro-sports-mcp: BSD_API_KEY is not set; tool calls will be refused. '
              'Get a free key at https://sports.bzzoiro.com', file=sys.stderr)
    session: dict = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            out = _error(None, -32700, 'Parse error')
        else:
            if isinstance(message, list):
                replies = [r for m in message if (r := forward(m, url, key, session))]
                out = replies or None
            else:
                out = forward(message, url, key, session)
        if out is not None:
            sys.stdout.write(json.dumps(out) + '\n')
            sys.stdout.flush()
