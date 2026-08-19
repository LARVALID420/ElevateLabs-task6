import json

import pytest

import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, 'MESSAGES_FILE', tmp_path / 'messages.jsonl')
    app_module.app.config['TESTING'] = True
    app_module.app.config['WTF_CSRF_ENABLED'] = False
    with app_module.app.test_client() as client:
        yield client


def test_index_renders_project_fields(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'marketpulse' in resp.data
    assert b'proj-slash">/</span>' in resp.data
    assert b'Automated Python pipeline' in resp.data


def test_index_renders_neofetch_identity(client):
    resp = client.get('/')
    assert b'kishan@portfolio' in resp.data
    assert b'open to internships' in resp.data


def test_index_renders_skill_meters(client):
    resp = client.get('/')
    assert b'role="progressbar"' in resp.data
    assert b'aria-valuenow="90"' in resp.data  # Python


def test_contact_form_still_has_csrf_token(client):
    # guards the redesign against dropping the hidden CSRF input
    app_module.app.config['WTF_CSRF_ENABLED'] = True
    try:
        resp = client.get('/contact')
        assert b'name="csrf_token"' in resp.data
    finally:
        app_module.app.config['WTF_CSRF_ENABLED'] = False


def test_about_redirects_to_home_anchor(client):
    resp = client.get('/about')
    assert resp.status_code == 302
    assert resp.headers['Location'].endswith('/#about')


def test_projects_redirects_to_home_anchor(client):
    resp = client.get('/projects')
    assert resp.status_code == 302
    assert resp.headers['Location'].endswith('/#projects')


def test_contact_get(client):
    resp = client.get('/contact')
    assert resp.status_code == 200


def test_contact_post_missing_fields_flashes_error(client):
    resp = client.post('/contact', data={'name': '', 'email': '', 'message': ''})
    assert resp.status_code == 200
    assert b'Please fill in all fields.' in resp.data


def test_contact_post_invalid_email_flashes_error(client):
    resp = client.post(
        '/contact',
        data={'name': 'Jane', 'email': 'not-an-email', 'message': 'Hi'},
    )
    assert resp.status_code == 200
    assert b'valid email address' in resp.data


def test_contact_post_valid_persists_message(client):
    resp = client.post(
        '/contact',
        data={'name': 'Jane', 'email': 'jane@example.com', 'message': 'Hi there'},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b'Thanks Jane!' in resp.data

    saved = app_module.MESSAGES_FILE.read_text(encoding='utf-8').strip().splitlines()
    assert len(saved) == 1
    entry = json.loads(saved[0])
    assert entry['name'] == 'Jane'
    assert entry['email'] == 'jane@example.com'
    assert entry['message'] == 'Hi there'
