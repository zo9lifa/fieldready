"""FieldReady: educational expedition equipment checklist."""
from html import escape
from pathlib import Path
from assurance_view import assurance_page
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

STYLESHEET = (Path(__file__).resolve().parent / "static" / "fieldready.css").read_text(encoding="utf-8")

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
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FieldReady | Expedition checklist</title><link rel="stylesheet" href="/assets/fieldready.css"></head><body><a class="skip" href="#content">Skip to checklist</a><main id="content"><header><strong>FIELDREADY / 01</strong><span>EXPEDITION LAB</span></header><h1>Before you<br>leave camp.</h1><p>A simple equipment check for explorers in extreme environments.</p><nav><a href="/assurance">Open mission assurance laboratory</a></nav><section aria-label="Checklist progress"><div class="metric">{percentage}%</div><p role="status">{summary} · {count}/{len(ITEMS)}</p><progress aria-label="Completion" value="{count}" max="{len(ITEMS)}"></progress></section><section><form method="get" action="/" aria-label="Equipment checklist">{rows}<button type="submit">Verify checklist</button><a href="/">Reset</a></form></section><small>Educational prototype. Completion does not certify that an expedition is safe.</small></main></body></html>'''


def application(environ, start_response):
    """Serve the checklist and a health endpoint."""
    path = environ.get('PATH_INFO', '/')
    if environ.get('REQUEST_METHOD', 'GET') != 'GET':
        status, content, body = '405 Method Not Allowed', 'text/plain', 'Method not allowed'
    elif path == '/assets/fieldready.css':
        status, content, body = '200 OK', 'text/css', STYLESHEET
    elif path == '/health':
        status, content, body = '200 OK', 'application/json', '{"status":"up"}'
    elif path in ('/', '/assurance'):
        query = environ.get('QUERY_STRING', '')
        if len(query) > MAX_QUERY_LENGTH:
            status, content, body = '414 URI Too Long', 'text/plain', 'Query too long'
        else:
            try:
                fields = parse_qs(query, max_num_fields=MAX_QUERY_FIELDS)
                selected = fields.get('item', [])
            except ValueError:
                status, content, body = '400 Bad Request', 'text/plain', 'Too many query fields'
            else:
                if path == '/assurance':
                    body = assurance_page(fields.get('profile', ['polar'])[0], selected, fields.get('drill', ['normal'])[0])
                else:
                    body = page(selected)
                status, content = '200 OK', 'text/html'
    else:
        status, content, body = '404 Not Found', 'text/plain', 'Not found'
    data = body.encode('utf-8')
    headers = [('Content-Type', content + '; charset=utf-8'),
               ('Content-Length', str(len(data))), ('X-Content-Type-Options', 'nosniff'),
               ('Content-Security-Policy', "default-src 'none'; style-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"),
               ('X-Frame-Options', 'DENY'), ('Referrer-Policy', 'no-referrer'),
               ('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')]
    headers.append(('Cache-Control', 'no-store'))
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
