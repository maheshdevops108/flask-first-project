from app import app

def test_home_success():
    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert res.get_json()["service"] == "flask-first-project"

def test_health_endpoint():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "healthy"}

def test_get_item_success():
    client = app.test_client()
    res = client.get("/items/1")
    assert res.status_code == 200
    assert res.get_json()["name"] == "Docker"

def test_get_item_not_found():
    client = app.test_client()
    res = client.get("/items/999")
    assert res.status_code == 404
    assert "error" in res.get_json()
assert False
