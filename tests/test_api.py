import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

class TestHealthEndpoints:
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestChatEndpoints:
    def test_send_message(self):
        """Test sending a message"""
        response = client.post("/api/v1/chat/message", json={"text": "Tell me about Paris"})
        assert response.status_code == 200
        assert "response" in response.json()
        assert response.json()["status"] == "success"
    
    def test_send_empty_message(self):
        """Test sending an empty message"""
        response = client.post("/api/v1/chat/message", json={"text": ""})
        assert response.status_code == 200
        assert response.json()["status"] == "error"
    
    def test_get_destinations(self):
        """Test getting destinations list"""
        response = client.get("/api/v1/chat/destinations")
        assert response.status_code == 200
        assert "destinations" in response.json()
        assert len(response.json()["destinations"]) > 0
    
    def test_get_destination(self):
        """Test getting a specific destination"""
        response = client.get("/api/v1/chat/destination/1")
        assert response.status_code == 200
        assert "id" in response.json()
        assert "name" in response.json()
