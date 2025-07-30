import pytest
from fastapi.testclient import TestClient
from p4_dbs import p4_api_db, p4_tests_db
from p4_api import p4_main

# Setup-and-Teardown fixture.
@pytest.fixture(scope="function")
# Since it's injected in every test function, the "autouse" parameter can be simply set to True.
def override_get_session():
    """Overrides the dependency on sessions of the project database with sessions of the test database."""
    with p4_tests_db.get_session() as test_db_session:
        p4_main.pped_app.dependency_overrides[p4_api_db.get_session] = lambda: test_db_session
        yield
        p4_main.pped_app.dependency_overrides.pop(p4_api_db.get_session, None)

client = TestClient(p4_main.pped_app)

# Value returning fixture.
@pytest.fixture(scope="function")
def auth_headers(override_get_session):
    """Creates the authorization headers needed to access the secured endpoints."""
    payload = {"username": "user1@abc.com", "password": "user#1"}

    response = client.request(method="POST", url="/user_login", data=payload)

    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_make_user(override_get_session):
    """Test to check the validity of the endpoint that makes users."""
    payloads = [
        {"user_email": "user1@abc.com", "username": "user1", "password": "user#1"},
        {"user_email": "user2@abc.com", "username": "user2", "password": "user#2"},
        {"user_email": "user3@abc.com", "username": "user3", "password": "user#3"}
    ]

    for payload in payloads:
        response = client.request(method="POST", url="/make_user", json=payload)

        assert response.status_code == 201
        assert "confirmation" in response.json()
        assert payload["username"] in response.json()["confirmation"]

def test_login(override_get_session):
    """Test to check the validity of the endpoint that enables users to log in."""
    payload = {"username": "user1@abc.com", "password": "user#1"}

    response = client.request(method="POST", url="/user_login", data=payload)
    
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "token_type" in response.json()
    assert isinstance(response.json()["access_token"], str)
    assert response.json()["token_type"] == "bearer"

def test_all_users(override_get_session, auth_headers):
    """Test to check the validity of the endpoint that returns the details of all users."""
    response = client.request(method="GET", url="/all_users", headers=auth_headers)

    assert response.status_code == 200
    assert "all_users" in response.json()
    assert "/tables/p4_users.html" in response.json()["all_users"]

def test_get_user(override_get_session, auth_headers):
    """Test to check the validity of the endpoint that returns the details of a specific user."""
    payload = {"user_email": "user2@abc.com"}

    response = client.request(method="POST", url="/get_user", json=payload, headers=auth_headers)

    assert response.status_code == 200
    assert "user_details" in response.json()
    assert "/tables/p4_user.html" in response.json()["user_details"]

def test_update_user(override_get_session, auth_headers):
    """Test to check the validity of the endpoint that updates the details of a specific user."""
    payloads = [
        {"old_email": "user2@abc.com", "new_email": "user4@abc.com", "new_password": "user#4", "new_username": "user4"},
        {"old_email": "user4@abc.com", "new_email": "user2@abc.com", "new_password": "user#2", "new_username": "user2"}
    ]

    for payload in payloads:
        response = client.request(method="PUT", url="/update_user", json=payload, headers=auth_headers)

        assert response.status_code == 202
        assert "confirmation" in response.json()
        assert payload["old_email"] in response.json()["confirmation"]

def test_delete_user(override_get_session, auth_headers):
    """Test to check the validity of the endpoint that deletes a user."""
    payloads = [{"user_email": "user2@abc.com"}, {"user_email": "user3@abc.com"}]

    for payload in payloads:
        response = client.request(method="DELETE", url="/delete_user", json=payload, headers=auth_headers)

        assert response.status_code == 204