import mongomock
import pytest
import app as flask_app

@pytest.fixture(autouse=True)
def mock_db(monkeypatch):
    mock_client = mongomock.MongoClient()
    mock_database = mock_client["student_db"]
    monkeypatch.setattr(flask_app, "client", mock_client)
    monkeypatch.setattr(flask_app, "db", mock_database)
    monkeypatch.setattr(flask_app, "students_collection", mock_database["students"])

def test_home_route():
    client = flask_app.app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert res.get_json()["service"] == "Student Registration System"

def test_add_student_success():
    client = flask_app.app.test_client()
    res = client.post("/students", json={"name": "Aarav", "roll_no": "101"})
    assert res.status_code == 201
    assert res.get_json()["message"] == "Student added successfully"

def test_add_student_validation_failure():
    client = flask_app.app.test_client()
    res = client.post("/students", json={"name": "Aarav"})
    assert res.status_code == 400
    assert "error" in res.get_json()

def test_health_route():
    client = flask_app.app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "healthy"
