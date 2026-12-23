import json
import logging
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.monitoring import MonitoringMiddleware, provider_event, record_answer


def events(caplog):
    return [json.loads(r.message) for r in caplog.records if r.message.startswith('{')]


def test_request_trace_and_privacy(caplog):
    app = FastAPI()
    app.add_middleware(MonitoringMiddleware)
    @app.get('/documents/{doc}')
    def get(doc):
        provider_event('failure', .1, code=504)
        provider_event('success', .2, fallback=True, recovered=True)
        record_answer({'status':'SUPPORTED','answer':'secret answer','cache_hit':True})
        return {'ok':True}
    with caplog.at_level(logging.INFO, logger='uvicorn.error'):
        client = TestClient(app)
        a = client.get('/documents/private-id?token=secret', headers={'Authorization':'Bearer private-token','X-Request-ID':'untrusted'})
        b = client.get('/missing-private-id')
    assert a.headers['x-request-id'] != b.headers['x-request-id']
    assert a.headers['x-request-id'] != 'untrusted'
    rows = events(caplog)
    first = [r for r in rows if r['request_id']==a.headers['x-request-id']]
    assert len(first)==4
    assert first[0]['category']=='timeout'
    assert first[1]['recovered'] is True
    assert first[2]['method']=='CACHE'
    assert first[3]['route']=='/documents/{doc}'
    assert rows[-1]['status']==404
    assert rows[-1]['route']=='UNMATCHED'
    for secret in ('private-id','private-token','secret answer','untrusted'):
        assert secret not in json.dumps(rows)


def test_application_error_status(caplog):
    with caplog.at_level(logging.INFO, logger='uvicorn.error'):
        record_answer({'status':'ERROR','answer':'private error'})
    assert events(caplog)[0]['status']=='ERROR'
    assert 'private error' not in json.dumps(events(caplog))


def test_provider_classification(caplog):
    with caplog.at_level(logging.INFO, logger='uvicorn.error'):
        for code in (429,503,403,400):
            provider_event('failure', .1, code=code)
    assert [r['category'] for r in events(caplog)] == ['rate_limit_or_quota','provider_unavailable','permission','invalid_request']
