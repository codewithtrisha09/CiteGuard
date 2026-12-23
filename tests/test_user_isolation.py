import pytest
import pymupdf
from fastapi.testclient import TestClient
from src.auth import AuthStore
import api.app as api

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api, 'ROOT', tmp_path)
    monkeypatch.setattr(api, 'AUTH', AuthStore(tmp_path / 'auth.db'))
    return TestClient(api.app)

def account(client, name):
    body = {'username': name, 'password': 'long-test-password'}
    assert client.post('/auth/register', json=body).status_code == 201
    response = client.post('/auth/login', json=body)
    assert response.status_code == 200
    return {'Authorization': 'Bearer ' + response.json()['access_token']}

def test_protected_routes(client):
    for path in ['/documents', '/stats', '/history', '/cache/stats', '/registry/status', '/documents/x/pdf', '/documents/x/pages/1']:
        assert client.get(path).status_code == 401
    assert client.post('/ask', json={'question':'hello'}).status_code == 401
    assert client.delete('/cache').status_code == 401
    assert client.delete('/history').status_code == 401
    assert client.delete('/documents/x').status_code == 401

def test_private_workspaces(client):
    a, b = account(client, 'alice'), account(client, 'bob')
    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((50, 70), 'Private scientific evidence belongs to Alice only.')
        content = pdf.tobytes()
    response = client.post('/documents/upload', headers=a, files={'file': ('private.pdf', content, 'application/pdf')})
    assert response.status_code == 200, response.text
    doc = response.json()['document']['id']
    assert client.get('/stats', headers=a).json()['documents'] == 1
    assert client.get('/documents', headers=b).json() == []
    assert client.get(f'/documents/{doc}/pdf', headers=a).status_code == 200
    for path in [f'/documents/{doc}/pdf', f'/documents/{doc}/pages/1']:
        assert client.get(path, headers=b).status_code == 404
    assert client.post(f'/documents/{doc}/pages/1/highlight', headers=b, json={'quote':'Private'}).status_code == 404
    assert client.delete(f'/documents/{doc}', headers=b).status_code == 404
    assert client.post('/ask', headers=b, json={'question':'What is private evidence?'}).json()['status'] == 'ABSTAINED'
    uid = client.get('/auth/me', headers=a).json()['user_id']
    ws = api.Workspace(uid)
    ws.history.add('private question', {'answer':'private answer','status':'SUPPORTED','citations':[]})
    assert client.get('/history', headers=b).json() == []
    client.delete('/history', headers=b)
    assert len(client.get('/history', headers=a).json()) == 1
    assert client.post('/auth/logout', headers=a).status_code == 200
    assert client.get('/documents', headers=a).status_code == 401
