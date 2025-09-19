
from fastapi.testclient import TestClient
from app.main import app

import io

client = TestClient(app)

def test_coach_photo_success():
    data = io.BytesIO(b"\xff\xd8\xff" + b"0"*1000)
    files = {"file": ("test.jpg", data, "image/jpeg")}
    resp = client.post("/api/coach/photo", files=files)
    assert resp.status_code == 200
    body = resp.json()
    assert "mealId" in body
    assert "items" in body
    assert isinstance(body["items"], list)

def test_coach_photo_fail_non_image():
    data = io.BytesIO(b"not an image")
    files = {"file": ("test.txt", data, "text/plain")}
    resp = client.post("/api/coach/photo", files=files)
    
    assert resp.status_code in (400, 413)

def test_coach_photo_fail_large_file():
    data = io.BytesIO(b"\xff\xd8\xff" + b"0" * (11 * 1024 * 1024))
    files = {"file": ("big.jpg", data, "image/jpeg")}
    resp = client.post("/api/coach/photo", files=files)
    
    assert resp.status_code == 413


def test_vision_upload_reject_non_image():
    data = io.BytesIO(b"not an image")
    files = {"file": ("test.txt", data, "text/plain")}
    resp = client.post("/api/vision/upload", files=files)
    assert resp.status_code == 400 or resp.status_code == 413
