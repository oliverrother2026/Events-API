import pytest
import requests
from uuid import uuid4


@pytest.fixture
def base_url():
    """Provide the base URL of the running Events API."""

    # Define the central API address for all integration tests
    return "http://localhost:5000"


@pytest.fixture
def auth_token(base_url):
    """Register a test user and return a valid JWT access token."""

    # Generate unique test user credentials
    payload = {
        "username": f"test_user_{uuid4().hex}",
        "password": "TestPassword123!"
    }

    # Register a new test user
    register_response = requests.post(
        f"{base_url}/api/auth/register",
        json=payload,
        timeout=10
    )

    # Verify successful registration
    assert register_response.status_code == 201

    # Log in with the registered credentials
    login_response = requests.post(
        f"{base_url}/api/auth/login",
        json=payload,
        timeout=10
    )

    # Verify successful login
    assert login_response.status_code == 200

    # Extract and return the JWT access token
    return login_response.json()["access_token"]