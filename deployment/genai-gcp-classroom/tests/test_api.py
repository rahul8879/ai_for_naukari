from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
 
client = TestClient(app)
 
def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Customer Support" in response.text
 
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "version" in response.json()
 
@patch("app.main.generate_response", new_callable=AsyncMock)
def test_chat(mock_llm):
    mock_llm.return_value = "This is a test response."
    response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == 200
    assert response.json()["response"] == "This is a test response."
    mock_llm.assert_awaited_once_with("Hello")
 
def test_empty_message():
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 422
 
@patch("app.main.generate_response", new_callable=AsyncMock)
def test_llm_failure(mock_llm):
    mock_llm.side_effect = RuntimeError("LLM unavailable")
    response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == 502
