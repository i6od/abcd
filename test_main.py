from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import pytest
from main import app

client = TestClient(app)

@pytest.fixture
def mock_cookie():
    with open("cookie.txt", "w") as f:
        f.write("test_cookie")
    yield
    import os
    os.remove("cookie.txt")

@patch("main.get_asset_info", new_callable=AsyncMock)
@patch("main.get_asset_locations", new_callable=AsyncMock)
@patch("main.get_asset_data", new_callable=AsyncMock)
@patch("main.upload_animation", new_callable=AsyncMock)
def test_reupload_animations_success(mock_upload_animation, mock_get_asset_data, mock_get_asset_locations, mock_get_asset_info, mock_cookie):
    mock_get_asset_info.return_value = [{"assetId": 123}]
    mock_get_asset_locations.return_value = [{"assetId": 123, "locations": [{"location": "test_location"}]}]
    mock_get_asset_data.return_value = b"test_data"
    mock_upload_animation.return_value = 456

    response = client.post("/reupload", json={"animation_ids": [123]})

    assert response.status_code == 200
    assert response.json() == {"results": [{"old_id": 123, "new_id": 456, "status": "Success"}]}

@patch("main.get_asset_info", new_callable=AsyncMock)
def test_reupload_animations_get_asset_info_fails(mock_get_asset_info, mock_cookie):
    import httpx
    mock_get_asset_info.side_effect = httpx.HTTPStatusError("error", request=None, response=httpx.Response(400))

    response = client.post("/reupload", json={"animation_ids": [123]})

    assert response.status_code == 400

def test_reupload_animations_no_cookie():
    response = client.post("/reupload", json={"animation_ids": [123]})

    assert response.status_code == 401
    assert response.json() == {"detail": "Cookie not found. Please create a cookie.txt file with your .ROBLOSECURITY cookie."}
