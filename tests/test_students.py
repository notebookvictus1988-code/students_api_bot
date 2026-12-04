from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pytest

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_students.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

ADMIN_HEADERS = {"x-api-key": "admin-key-123"}


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_student():
    payload = {
        "first_name": "Ali",
        "last_name": "Valiyev",
        "email": "ali@example.com",
        "birth_date": "2004-05-12",
        "group_name": "CS-101",
    }
    response = client.post("/students", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "Ali"
    assert data["email"] == "ali@example.com"
    assert "id" in data


def test_create_student_duplicate_email():
    payload = {
        "first_name": "Ali",
        "last_name": "Valiyev",
        "email": "ali@example.com",
        "birth_date": "2004-05-12",
        "group_name": "CS-101",
    }
    client.post("/students", json=payload, headers=ADMIN_HEADERS)
    response = client.post("/students", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 409


def test_create_student_invalid_data():
    payload = {
        "first_name": "",
        "last_name": "Valiyev",
        "email": "not-email",
        "birth_date": str(date.today() + timedelta(days=1)),
        "group_name": "CS-101",
    }
    response = client.post("/students", json=payload, headers=ADMIN_HEADERS)
    assert response.status_code == 422


def test_get_students_filter_search_pagination():
    client.post(
        "/students",
        json={
            "first_name": "Ali",
            "last_name": "Valiyev",
            "email": "ali@example.com",
            "birth_date": "2004-05-12",
            "group_name": "CS-101",
        },
        headers=ADMIN_HEADERS,
    )
    client.post(
        "/students",
        json={
            "first_name": "Vali",
            "last_name": "Aliyev",
            "email": "vali@example.com",
            "birth_date": "2003-01-10",
            "group_name": "CS-102",
        },
        headers=ADMIN_HEADERS,
    )
    client.post(
        "/students",
        json={
            "first_name": "Sardor",
            "last_name": "Valiyev",
            "email": "sardor@example.com",
            "birth_date": "2004-09-01",
            "group_name": "CS-101",
        },
        headers=ADMIN_HEADERS,
    )

    res_all = client.get("/students")
    assert res_all.status_code == 200
    assert len(res_all.json()) == 3

    res_group = client.get("/students", params={"group_name": "CS-101"})
    assert res_group.status_code == 200
    assert len(res_group.json()) == 2

    res_search = client.get("/students", params={"search": "Ali"})
    assert res_search.status_code == 200
    assert len(res_search.json()) == 3

    res_page = client.get("/students", params={"limit": 1, "offset": 1})
    assert res_page.status_code == 200
    assert len(res_page.json()) == 1


def test_get_student_by_id_and_not_found():
    created = client.post(
        "/students",
        json={
            "first_name": "Ali",
            "last_name": "Valiyev",
            "email": "ali@example.com",
            "birth_date": "2004-05-12",
            "group_name": "CS-101",
        },
        headers=ADMIN_HEADERS,
    ).json()

    res = client.get(f"/students/{created['id']}")
    assert res.status_code == 200
    assert res.json()["email"] == "ali@example.com"

    not_found = client.get("/students/99999")
    assert not_found.status_code == 404


def test_update_student():
    created = client.post(
        "/students",
        json={
            "first_name": "Ali",
            "last_name": "Valiyev",
            "email": "ali@example.com",
            "birth_date": "2004-05-12",
            "group_name": "CS-101",
        },
        headers=ADMIN_HEADERS,
    ).json()
    student_id = created["id"]

    res = client.put(
        f"/students/{student_id}",
        json={
            "first_name": "Ali Updated",
            "last_name": "Valiyev",
            "email": "ali@example.com",
            "birth_date": "2004-05-12",
            "group_name": "CS-201",
        },
        headers=ADMIN_HEADERS,
    )
    assert res.status_code == 200
    assert res.json()["first_name"] == "Ali Updated"
    assert res.json()["group_name"] == "CS-201"


def test_delete_student():
    created = client.post(
        "/students",
        json={
            "first_name": "Ali",
            "last_name": "Valiyev",
            "email": "ali@example.com",
            "birth_date": "2004-05-12",
            "group_name": "CS-101",
        },
        headers=ADMIN_HEADERS,
    ).json()
    student_id = created["id"]

    res = client.delete(f"/students/{student_id}", headers=ADMIN_HEADERS)
    assert res.status_code == 204

    check = client.get(f"/students/{student_id}")
    assert check.status_code == 404