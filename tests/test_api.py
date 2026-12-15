import requests
from uuid import uuid4


def test_health_endpoint_returns_healthy(base_url):
    """Test that the API health endpoint returns a healthy status."""

    # Act: Send a GET request to the health endpoint
    response = requests.get(f"{base_url}/api/health", timeout=10)

    # Assert: Verify the status code and response body
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user_creates_new_user(base_url):
    """Test that a new user can register successfully."""

    # Arrange: Generate a unique username
    username = f"test_user_{uuid4().hex}"

    # Arrange: Prepare user registration data
    payload = {
        "username": username,
        "password": "TestPassword123!"
    }

    # Act: Send a registration request
    response = requests.post(
        f"{base_url}/api/auth/register",
        json=payload,
        timeout=10
    )

    # Assert: Verify successful registration
    assert response.status_code == 201

    # Assert: Verify the returned user data
    data = response.json()

    assert "user" in data
    assert data["user"]["username"] == username


def test_login_returns_jwt_token(base_url):
    """Test that a registered user can log in and receive a JWT token."""

    # Arrange: Generate a unique username
    username = f"test_user_{uuid4().hex}"

    # Arrange: Prepare user credentials
    payload = {
        "username": username,
        "password": "TestPassword123!"
    }

    # Arrange: Register a new test user
    register_response = requests.post(
        f"{base_url}/api/auth/register",
        json=payload,
        timeout=10
    )

    assert register_response.status_code == 201

    # Act: Log in with the registered credentials
    login_response = requests.post(
        f"{base_url}/api/auth/login",
        json=payload,
        timeout=10
    )

    # Assert: Verify successful login
    assert login_response.status_code == 200

    # Assert: Verify the access token and returned user data
    data = login_response.json()

    assert "access_token" in data
    assert isinstance(data["access_token"], str)
    assert data["access_token"]
    assert data["user"]["username"] == username


def test_create_event_with_authentication(base_url, auth_token):
    """Test that an authenticated user can create an event."""

    # Arrange: Prepare valid event data
    payload = {
        "title": "Test Event",
        "description": "Automated integration test",
        "date": "2027-01-20T18:00:00",
        "location": "Berlin",
        "capacity": 50,
        "is_public": True,
        "requires_admin": False
    }

    # Arrange: Prepare authentication headers
    headers = {
        "Authorization": f"Bearer {auth_token}"
    }

    # Act: Send an authenticated event creation request
    response = requests.post(
        f"{base_url}/api/events",
        json=payload,
        headers=headers,
        timeout=10
    )

    # Assert: Verify successful event creation
    assert response.status_code == 201

    # Assert: Verify the returned event data
    data = response.json()

    assert data["title"] == payload["title"]
    assert data["date"] == payload["date"]


def test_anonymous_rsvp_to_public_event(base_url, auth_token):
    """Test that an anonymous user can RSVP to a public event."""

    # Arrange: Prepare a public event
    event_payload = {
        "title": "Public RSVP Test Event",
        "date": "2027-01-21T18:00:00",
        "location": "Berlin",
        "capacity": 50,
        "is_public": True,
        "requires_admin": False
    }

    # Arrange: Prepare authentication headers
    headers = {
        "Authorization": f"Bearer {auth_token}"
    }

    # Arrange: Create the public event
    event_response = requests.post(
        f"{base_url}/api/events",
        json=event_payload,
        headers=headers,
        timeout=10
    )

    assert event_response.status_code == 201

    # Arrange: Extract the event ID
    event_id = event_response.json()["id"]

    # Act: RSVP to the event without authentication
    rsvp_response = requests.post(
        f"{base_url}/api/rsvps/event/{event_id}",
        json={"attending": True},
        timeout=10
    )

    # Assert: Verify successful RSVP
    assert rsvp_response.status_code in (200, 201)

    # Assert: Verify the RSVP data and anonymous user status
    data = rsvp_response.json()

    assert data["event_id"] == event_id
    assert data["attending"] is True
    assert data["user_id"] is None


def test_register_duplicate_username_returns_400(base_url):
    """Test that duplicate usernames are rejected."""

    # Arrange: Generate unique user credentials
    payload = {
        "username": f"test_user_{uuid4().hex}",
        "password": "TestPassword123!"
    }

    # Act: Register the user for the first time
    first_response = requests.post(
        f"{base_url}/api/auth/register",
        json=payload,
        timeout=10
    )

    # Assert: Verify successful registration
    assert first_response.status_code == 201

    # Act: Register the same user again
    second_response = requests.post(
        f"{base_url}/api/auth/register",
        json=payload,
        timeout=10
    )

    # Assert: Verify that duplicate registration is rejected
    assert second_response.status_code == 400
    assert second_response.json()["error"] == "Username already exists"


def test_create_event_without_auth_returns_401(base_url):
    """Test that creating an event requires authentication."""

    # Arrange: Prepare valid event data
    payload = {
        "title": "Unauthorized Test Event",
        "date": "2027-01-22T18:00:00",
        "location": "Berlin",
        "capacity": 50,
        "is_public": True,
        "requires_admin": False
    }

    # Act: Send a request without an authentication token
    response = requests.post(
        f"{base_url}/api/events",
        json=payload,
        timeout=10
    )

    # Assert: Verify that unauthorized access is rejected
    assert response.status_code == 401


def test_protected_rsvp_without_auth_returns_401(base_url, auth_token):
    """Test that protected events require authentication for RSVP."""

    # Arrange: Prepare a protected event
    event_payload = {
        "title": "Protected RSVP Test Event",
        "date": "2027-01-23T18:00:00",
        "location": "Berlin",
        "capacity": 50,
        "is_public": False,
        "requires_admin": False
    }

    # Arrange: Prepare authentication headers
    headers = {
        "Authorization": f"Bearer {auth_token}"
    }

    # Arrange: Create the protected event
    event_response = requests.post(
        f"{base_url}/api/events",
        json=event_payload,
        headers=headers,
        timeout=10
    )

    assert event_response.status_code == 201

    # Arrange: Extract the event ID
    event_id = event_response.json()["id"]

    # Act: Attempt to RSVP without authentication
    rsvp_response = requests.post(
        f"{base_url}/api/rsvps/event/{event_id}",
        json={"attending": True},
        timeout=10
    )

    # Assert: Verify that unauthorized RSVP is rejected
    assert rsvp_response.status_code == 401
    assert rsvp_response.json()["error"] == "Authentication required for this event"

