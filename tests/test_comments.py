import pytest
from app import create_app
from app.extensions import db

@pytest.fixture()
def app():
    app = create_app(testing=True)
    with app.app_context():
        yield app

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def create_task(client):
    def _create(title="First Task", description=None):
        res = client.post("/api/tasks", json={"title": title, "description": description})
        assert res.status_code == 201
        return res.get_json()["id"]
    return _create

def test_create_comment_success(client, create_task):
    task_id = create_task()
    res = client.post(f"/api/tasks/{task_id}/comments", json={"content": "hello", "author": "Mayur"})
    assert res.status_code == 201
    body = res.get_json()
    assert body["task_id"] == task_id
    assert body["content"] == "hello"
    assert body["author"] == "Mayur"

def test_list_comments(client, create_task):
    task_id = create_task()
    for i in range(3):
        r = client.post(f"/api/tasks/{task_id}/comments", json={"content": f"c{i}"})
        assert r.status_code == 201
    res = client.get(f"/api/tasks/{task_id}/comments")
    assert res.status_code == 200
    comments = res.get_json()
    assert len(comments) == 3
    assert [c["content"] for c in comments] == ["c0", "c1", "c2"]

def test_update_comment(client, create_task):
    task_id = create_task()
    c = client.post(f"/api/tasks/{task_id}/comments", json={"content": "original"}).get_json()
    cid = c["id"]
    res = client.patch(f"/api/comments/{cid}", json={"content": "updated"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["content"] == "updated"

def test_delete_comment(client, create_task):
    task_id = create_task()
    c = client.post(f"/api/tasks/{task_id}/comments", json={"content": "bye"}).get_json()
    cid = c["id"]
    res = client.delete(f"/api/comments/{cid}")
    assert res.status_code == 200
    assert res.get_json()["message"] == "deleted"
    res2 = client.delete(f"/api/comments/{cid}")
    assert res2.status_code == 404

def test_404_task_not_found_on_comment_routes(client):
    res = client.get("/api/tasks/999/comments")
    assert res.status_code == 404
    res2 = client.post("/api/tasks/999/comments", json={"content": "x"})
    assert res2.status_code == 404

def test_validation_errors(client, create_task):
    task_id = create_task()
    # empty content
    res = client.post(f"/api/tasks/{task_id}/comments", json={"content": "   "})
    assert res.status_code == 400
    # too long
    res2 = client.post(f"/api/tasks/{task_id}/comments", json={"content": "a"*1001})
    assert res2.status_code == 400
    # update invalid
    c = client.post(f"/api/tasks/{task_id}/comments", json={"content": "ok"}).get_json()
    cid = c["id"]
    res3 = client.patch(f"/api/comments/{cid}", json={"content": ""})
    assert res3.status_code == 400

def test_patch_requires_fields(client, create_task):
    task_id = create_task()
    c = client.post(f"/api/tasks/{task_id}/comments", json={"content": "ok"}).get_json()
    cid = c["id"]
    res = client.patch(f"/api/comments/{cid}", json={})
    assert res.status_code == 400
