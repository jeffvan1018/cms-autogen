import os
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Ensure key env var is set for testing start-up
os.environ["GEMINI_API_KEY"] = "mock-test-key"

from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_describe_image_not_an_image():
    # Send a text file instead of an image
    files = {"file": ("test.txt", b"hello world", "text/plain")}
    response = client.post("/describe-image", files=files)
    assert response.status_code == 400
    assert "not a valid image" in response.json()["detail"]

@patch("app.main.genai.Client")
def test_describe_image_success(mock_client_class):
    # Setup mocks
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    
    mock_response = MagicMock()
    mock_response.text = "A beautiful sunset over the mountains."
    mock_client.models.generate_content.return_value = mock_response

    # Prepare dummy image bytes
    image_content = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\x80\x01\x00\x00\x00\x00IEND\xaeB`\x82"
    files = {"file": ("test.png", image_content, "image/png")}

    response = client.post("/describe-image", files=files)
    
    assert response.status_code == 200
    assert response.json() == {"description": "A beautiful sunset over the mountains."}
    
    # Assert model generate_content was called correctly
    mock_client.models.generate_content.assert_called_once()
    args, kwargs = mock_client.models.generate_content.call_args
    assert kwargs["model"] == "gemini-2.5-flash"
    assert len(kwargs["contents"]) == 2
    assert kwargs["contents"][1] == "Generate a highly descriptive text for this image suitable for alt text and CMS image gallery descriptions. Focus on subjects, colors, layout, and mood. Keep it natural."
