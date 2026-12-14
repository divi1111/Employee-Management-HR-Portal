import os
os.environ["SECRET_KEY"] = "test-only-secret-key"
os.environ["DATABASE_URL"] = "sqlite:///./test_hr_portal.db"
import pytest
from fastapi.testclient import TestClient
from werkzeug.security import generate_password_hash
from backend.database import Base, engine, SessionLocal
from backend.models import User
from backend.main import app

@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(username="admin", email="admin@example.com",
                hashed_password=generate_password_hash("adminpass123"), role="admin"))
    db.commit()
    db.close()
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)

def token(client, username="admin", password="adminpass123"):
    response = client.post("/api/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]

def test_login_and_me(client):
    access = token(client)
    response = client.get("/api/me", headers={"Authorization": f"Bearer {access}"})
    assert response.status_code == 200
    assert response.json()["role"] == "admin"

def test_employee_create_list_update(client):
    headers = {"Authorization": f"Bearer {token(client)}"}
    payload = {"username":"jane01","password":"employee123","full_name":"Jane Doe",
      "email":"jane@example.com","phone":"12345","department":"Engineering",
      "job_title":"Developer","joining_date":"2025-01-10"}
    created = client.post("/api/employees", json=payload, headers=headers)
    assert created.status_code == 201
    employee_id = created.json()["id"]
    assert len(client.get("/api/employees", headers=headers).json()) == 1
    update = {"full_name":"Jane Smith","email":"jane@example.com","phone":"99999",
      "department":"Engineering","job_title":"Senior Developer","joining_date":"2025-01-10"}
    changed = client.put(f"/api/employees/{employee_id}", json=update, headers=headers)
    assert changed.status_code == 200
    assert changed.json()["full_name"] == "Jane Smith"

def test_leave_create_and_review(client):
    headers = {"Authorization": f"Bearer {token(client)}"}
    employee = client.post("/api/employees", headers=headers, json={
      "username":"jane01","password":"employee123","full_name":"Jane Doe","email":"jane@example.com",
      "phone":"","department":"Engineering","job_title":"Developer","joining_date":"2025-01-10"}).json()
    emp_login = client.post("/api/login", json={"username":"jane01","password":"employee123"}).json()["access_token"]
    leave = client.post("/api/leaves", headers={"Authorization":f"Bearer {emp_login}"}, json={
      "leave_type":"Casual","start_date":"2026-12-20","end_date":"2026-12-21","reason":"Family event"})
    assert leave.status_code == 201
    leave_id = leave.json()["id"]
    reviewed = client.patch(f"/api/leaves/{leave_id}/status", headers=headers, json={"status":"approved"})
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "approved"

def test_access_restrictions(client):
    assert client.get("/api/employees").status_code == 401
    admin_headers = {"Authorization": f"Bearer {token(client)}"}
    client.post("/api/employees", headers=admin_headers, json={
      "username":"jane01","password":"employee123","full_name":"Jane Doe","email":"jane@example.com",
      "phone":"","department":"Engineering","job_title":"Developer","joining_date":"2025-01-10"})
    employee_token = client.post("/api/login", json={"username":"jane01","password":"employee123"}).json()["access_token"]
    employee_headers = {"Authorization": f"Bearer {employee_token}"}
    assert client.get("/api/employees", headers=employee_headers).status_code == 403
    assert client.post("/api/employees", headers=employee_headers, json={}).status_code == 403
