"""
Test main application endpoints
"""

import pytest
from fastapi.testclient import TestClient


class TestMainEndpoints:
    """Test main application endpoints"""
    
    def test_root_endpoint(self, test_client: TestClient):
        """Test root endpoint returns correct info"""
        response = test_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["service"] == "Echo Translation API"
        assert data["status"] == "healthy"
        assert "version" in data
        assert "environment" in data
    
    def test_health_check_endpoint(self, test_client: TestClient):
        """Test health check endpoint"""
        response = test_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert "services" in data
        assert "database" in data["services"]
        assert "redis" in data["services"]
        assert "translation" in data["services"]
        assert "environment" in data
        assert "version" in data
    
    def test_cors_headers(self, test_client: TestClient):
        """Test CORS headers are present"""
        response = test_client.options("/")
        
        assert response.status_code == 200
        # In test environment, CORS allows all origins
        assert "access-control-allow-origin" in response.headers
        assert "access-control-allow-methods" in response.headers
    
    def test_docs_endpoint_in_test_env(self, test_client: TestClient):
        """Test API docs are available in test environment"""
        response = test_client.get("/docs")
        
        # Should be accessible in non-production environments
        assert response.status_code == 200
        assert "swagger" in response.text.lower()
    
    def test_invalid_endpoint_404(self, test_client: TestClient):
        """Test invalid endpoint returns 404"""
        response = test_client.get("/nonexistent")
        
        assert response.status_code == 404