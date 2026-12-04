import pytest
from app import ITEMS, assess, application, page, main
from unittest.mock import patch

@pytest.mark.parametrize('selected,count', [([],0),(['radio'],1),(['radio','radio'],1),(['unknown'],0),(list(ITEMS),6)])
def test_assessment(selected,count):
    completed, missing = assess(selected)
    assert completed == count
    assert len(missing) == len(ITEMS)-count


def test_missing_labels():
    assert ITEMS['radio'] not in assess(['radio'])[1]


def test_page_empty():
    assert '0%' in page([])
    assert '6 checks remaining' in page([])


def test_page_complete():
    assert '100%' in page(list(ITEMS))
    assert 'Checklist complete' in page(list(ITEMS))


def test_page_untrusted_input():
    assert '<script>' not in page(['<script>'])


def request(path='/', query='', method='GET'):
    result = []
    body = b''.join(application({'PATH_INFO':path,'QUERY_STRING':query,'REQUEST_METHOD':method},lambda status, headers: result.extend([status,dict(headers)])))
    assert int(result[1]['Content-Length']) == len(body)
    assert result[1]['X-Content-Type-Options'] == 'nosniff'
    return result[0],body.decode()

@pytest.mark.parametrize('path,query,method,status,expected', [('/', '', 'GET','200 OK','0%'),('/','item=radio&item=water','GET','200 OK','33%'),('/health','','GET','200 OK','{"status":"up"}'),('/missing','','GET','404 Not Found','Not found'),('/','','POST','405 Method Not Allowed','Method not allowed')])
def test_http(path,query,method,status,expected):
    actual,body=request(path,query,method)
    assert actual==status
    assert expected in body


def test_launch():
    with patch('app.make_server') as server:
        main()
        server.assert_called_once_with('127.0.0.1',8000,application)
        server.return_value.__enter__.return_value.serve_forever.assert_called_once()


def test_query_length_limit():
    assert request(query='item=' + 'x' * 4096)[0] == '414 URI Too Long'


def test_query_field_limit():
    assert request(query='&'.join(['item=radio'] * 33))[0] == '400 Bad Request'


def test_method_advertises_allowed_methods():
    result = []
    application({'REQUEST_METHOD': 'POST'}, lambda status, headers: result.extend([status, dict(headers)]))
    assert result[1]['Allow'] == 'GET'


def test_stylesheet_is_served():
    status, body = request('/assets/fieldready.css')
    assert status == '200 OK'
    assert 'box-sizing' in body
    assert '/assets/fieldready.css' in page([])
    assert '<style>' not in page([])


def test_asset_paths_are_not_dynamic():
    assert request('/assets/../app.py')[0] == '404 Not Found'


def test_browser_security_headers():
    result = []
    application({}, lambda status, headers: result.extend([status, dict(headers)]))
    headers = result[1]
    assert "default-src 'none'" in headers['Content-Security-Policy']
    assert "'unsafe-inline'" not in headers['Content-Security-Policy']
    assert headers['X-Frame-Options'] == 'DENY'
    assert headers['Referrer-Policy'] == 'no-referrer'
    assert 'geolocation=()' in headers['Permissions-Policy']


def test_mission_responses_are_not_cached():
    result = []
    application({'QUERY_STRING': 'item=radio'}, lambda status, headers: result.extend([status, dict(headers)]))
    assert result[1]['Cache-Control'] == 'no-store'


def test_document_has_keyboard_skip_link():
    html = page([])
    assert '<head>' in html and '</head><body>' in html
    assert 'href="#content"' in html and 'id="content"' in html


def test_mission_assurance_route():
    status, body = request('/assurance', 'profile=desert&drill=compound&item=radio')
    assert status == '200 OK'
    assert 'Digital Andon' in body and 'STOP' in body
    assert 'Reserve supplies verified' in body
    assert 'Corrective action queue' in body


def test_mission_assurance_rejects_untrusted_markup():
    status, body = request('/assurance', 'profile=%3Cscript%3E&drill=%3Cscript%3E&item=%3Cscript%3E')
    assert status == '200 OK' and '<script>' not in body
    assert 'Emergency shelter verified' in body


def test_brief_download_is_text_attachment():
    result = []
    body = b''.join(application({'PATH_INFO': '/assurance/brief', 'QUERY_STRING': 'profile=polar&drill=comms'}, lambda status, headers: result.extend([status, dict(headers)])))
    assert result[0] == '200 OK'
    assert result[1]['Content-Disposition'] == 'attachment; filename=fieldready-rehearsal.txt'
    assert result[1]['Content-Type'].startswith('text/plain')
    assert b'Primary communication unavailable' in body


def test_wsgi_end_to_end_with_real_http_server():
    from threading import Thread
    from urllib.request import urlopen
    from wsgiref.simple_server import make_server

    with make_server('127.0.0.1', 0, application) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with urlopen(f'http://127.0.0.1:{server.server_port}/assurance?drill=compound', timeout=3) as response:
                assert response.status == 200
                assert b'Digital Andon' in response.read()
        finally:
            server.shutdown()
            worker.join(timeout=3)


def test_assurance_complete_has_no_corrections():
    query = 'profile=polar&drill=normal&' + '&'.join('item=' + key for key in ('radio', 'navigation', 'power', 'water', 'briefing', 'shelter'))
    status, body = request('/assurance', query)
    assert status == '200 OK'
    assert 'CHECKS COMPLETE' in body
    assert 'No unverified controls in this rehearsal.' in body
