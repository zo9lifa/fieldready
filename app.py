"""FieldReady: educational expedition equipment checklist."""
from html import escape
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

MAX_QUERY_LENGTH = 4096
MAX_QUERY_FIELDS = 32

ITEMS = {'radio': 'Radio charged and checked', 'water': 'Water supply verified',
         'navigation': 'Offline navigation available', 'power': 'Backup power checked',
         'shelter': 'Emergency shelter packed', 'firstaid': 'First aid kit checked'}


def assess(selected):
    """Report checklist completion, not actual expedition safety."""
    done = set(selected) & ITEMS.keys()
    return len(done), [label for key, label in ITEMS.items() if key not in done]


def page(selected):
    count, missing = assess(selected)
    percentage = round(count / len(ITEMS) * 100)
    rows = ''.join(f'<label class="item"><input type="checkbox" name="item" value="{key}" {"checked" if key in selected else ""}><span>{escape(label)}</span></label>' for key, label in ITEMS.items())
    summary = 'Checklist complete' if not missing else f'{len(missing)} checks remaining'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FieldReady | Expedition checklist</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#101a1b;color:#f4f2e9;font:16px system-ui,sans-serif}}main{{max-width:760px;margin:auto;padding:48px 20px}}header{{display:flex;justify-content:space-between;color:#a6c4b8;font-size:13px;letter-spacing:2px}}h1{{font-size:clamp(36px,8vw,72px);line-height:1;margin:48px 0 12px;letter-spacing:-3px}}p{{color:#b8c7c0;line-height:1.6}}section{{background:#192729;border:1px solid #344747;border-radius:24px;padding:24px;margin:24px 0}}.metric{{font-size:48px;font-weight:700;color:#a6e4bb}}progress{{width:100%;height:15px;accent-color:#a6e4bb}}.item{{display:flex;gap:14px;align-items:center;padding:17px 0;border-bottom:1px solid #344747;cursor:pointer}}input{{width:24px;height:24px;accent-color:#a6e4bb}}button{{margin-top:24px;background:#a6e4bb;color:#10231a;border:0;border-radius:12px;padding:15px 22px;font:inherit;font-weight:700;cursor:pointer}}a{{color:#a6e4bb;margin-left:20px}}small{{color:#b8c7c0}}:focus-visible{{outline:3px solid #f4b66d;outline-offset:4px}}</style><main><header><strong>FIELDREADY / 01</strong><span>EXPEDITION LAB</span></header><h1>Before you<br>leave camp.</h1><p>A simple equipment check for explorers in extreme environments.</p><section aria-label="Checklist progress"><div class="metric">{percentage}%</div><p role="status">{summary} · {count}/{len(ITEMS)}</p><progress aria-label="Completion" value="{count}" max="{len(ITEMS)}"></progress></section><section><form method="get" action="/" aria-label="Equipment checklist">{rows}<button type="submit">Verify checklist</button><a href="/">Reset</a></form></section><small>Educational prototype. Completion does not certify that an expedition is safe.</small></main></html>'''


def application(environ, start_response):
    """Serve the checklist and a health endpoint."""
    path = environ.get('PATH_INFO', '/')
    if environ.get('REQUEST_METHOD', 'GET') != 'GET':
        status, content, body = '405 Method Not Allowed', 'text/plain', 'Method not allowed'
    elif path == '/health':
        status, content, body = '200 OK', 'application/json', '{"status":"up"}'
    elif path == '/':
        query = environ.get('QUERY_STRING', '')
        if len(query) > MAX_QUERY_LENGTH:
            status, content, body = '414 URI Too Long', 'text/plain', 'Query too long'
        else:
            try:
                selected = parse_qs(query, max_num_fields=MAX_QUERY_FIELDS).get('item', [])
            except ValueError:
                status, content, body = '400 Bad Request', 'text/plain', 'Too many query fields'
            else:
                status, content, body = '200 OK', 'text/html', page(selected)
    else:
        status, content, body = '404 Not Found', 'text/plain', 'Not found'
    data = body.encode('utf-8')
    headers = [('Content-Type', content + '; charset=utf-8'),
               ('Content-Length', str(len(data))), ('X-Content-Type-Options', 'nosniff')]
    if status.startswith('405'):
        headers.append(('Allow', 'GET'))
    start_response(status, headers)
    return [data]


def main():
    """Launch local development server."""
    with make_server('127.0.0.1', 8000, application) as server:
        print('FieldReady: http://127.0.0.1:8000')
        server.serve_forever()


if __name__ == '__main__':
    main()
