import pytest
from unittest.mock import patch, MagicMock
from app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


@patch('repositories.user_repo.get_by_username')
def test_login_success(mock_get, client):
    user = MagicMock()
    user.id = 1
    user.role = 'user'
    user.password_hash = 'hash'
    mock_get.return_value = user
    with patch('app.check_password_hash', return_value=True):
        r = client.post('/api/login', json={'username': 'a', 'password': 'b'})
    assert r.status_code == 200
    assert 'access_token' in r.get_json()


@patch('repositories.user_repo.get_by_username', return_value=None)
def test_login_fail(mock_get, client):
    r = client.post('/api/login', json={'username': 'x', 'password': 'y'})
    assert r.status_code == 401


def test_tasks_without_token(client):
    r = client.get('/api/tasks')
    assert r.status_code == 401


@patch('repositories.task_repo.get_by_user', return_value=[])
def test_tasks_with_token(mock_get, client):
    with app.app_context():
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity='1')
    r = client.get('/api/tasks', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200


@patch('repositories.task_repo.update_status')
def test_update_task(mock_update, client):
    mock_update.return_value = MagicMock(id=1, title='t', status='done')
    with app.app_context():
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity='1')
    r = client.put('/api/tasks/1', json={'status': 'done'},
                   headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200


@patch('repositories.task_repo.create_task')
def test_create_task(mock_create, client):
    mock_create.return_value = MagicMock(id=2, title='new', status='todo')
    with app.app_context():
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity='1')
    r = client.post('/api/tasks', json={'title': 'new'},
                    headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 201