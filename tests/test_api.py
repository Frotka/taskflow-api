from unittest.mock import patch

from app.core.security import hash_password
from app.modules.users.models import User


def register_and_login(client, email="user@example.com", password="password123", full_name="Test User"):
    reg_res = client.post(
        "/auth/register",
        json={"email": email, "full_name": full_name, "password": password},
    )
    assert reg_res.status_code == 201

    login_res = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_auth_and_profile(client):
    headers = register_and_login(client, email="nikita@example.com")
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "nikita@example.com"
    assert me.json()["role"] == "user"


def test_rbac_admin_only(client, db_session):
    user_headers = register_and_login(client, email="regular@example.com")
    forbidden = client.get("/users/", headers=user_headers)
    assert forbidden.status_code == 403

    admin = User(
        email="admin@example.com",
        full_name="Admin User",
        hashed_password=hash_password("adminpass123"),
        role="admin",
    )
    db_session.add(admin)
    db_session.commit()

    login_res = client.post(
        "/auth/login",
        data={"username": "admin@example.com", "password": "adminpass123"},
    )
    assert login_res.status_code == 200
    admin_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    allowed = client.get("/users/", headers=admin_headers)
    assert allowed.status_code == 200
    assert len(allowed.json()) == 2


def test_projects_and_tasks_with_celery(client):
    headers = register_and_login(client, email="pm@example.com")

    proj_res = client.post(
        "/projects/",
        json={"title": "KT6 Project", "description": "FastAPI + Celery"},
        headers=headers,
    )
    assert proj_res.status_code == 201
    project_id = proj_res.json()["id"]

    with patch("app.modules.tasks.service.send_task_created_notification.delay") as mock_delay:
        task_res = client.post(
            "/tasks/",
            json={"title": "Deploy to Railway", "project_id": project_id, "status": "todo"},
            headers=headers,
        )
        assert task_res.status_code == 201
        assert task_res.json()["project_id"] == project_id
        mock_delay.assert_called_once()
