from fastapi.testclient import TestClient
import pytest
from unittest.mock import patch, mock_open
from p4_dbs import p4_api_db, p4_tests_db
from p4_api import p4_main

@pytest.fixture(scope="function")
def override_get_session():
    """Fixture to override the dependency on sessions of the project database with sessions of the test database."""
    with p4_tests_db.get_session() as test_db_session:
        p4_main.pped_app.dependency_overrides[p4_api_db.get_session] = lambda: test_db_session
        yield
        p4_main.pped_app.dependency_overrides.pop(p4_api_db.get_session, None)

client = TestClient(p4_main.pped_app)

@pytest.fixture(scope="function")
def auth_headers(override_get_session):
    """Fixture to generate the authorization headers needed to access secured endpoints."""
    payload = {"username": "user1@abc.com", "password": "user#1"}

    response = client.request(method="POST", url="/user_login", data=payload)

    return {"Authorization": f"Bearer {response.json()['access_token']}"}

@patch("p4_api.p4_routers.p4_routers_pped.yolo_fine_tuning.construct_file_paths")
@patch("p4_api.p4_routers.p4_routers_pped.yolo_fine_tuning.fine_tune_yolo_model")
@patch("p4_api.p4_routers.p4_routers_pped.Jinja2Templates")
@patch("builtins.open", new_callable=mock_open)
def test_fine_tune(mock_open, mock_jinja_templates, mock_fine_tune, mock_construct_file_paths, override_get_session, auth_headers):
    """Test to check the validity of the endpoint that performs fine-tuning."""
    mock_construct_file_paths.return_value = "construct_file_paths called successfully."
    mock_fine_tune.return_value = "fine_tune_yolo_model called sucessfully."
    mock_jinja_templates.return_value.get_template.return_value.render.return_value = "render called successfully."
    mock_open.return_value.read.return_value = b"mock_bytes"

    payload = {
        "run_name": "mock_run",
        "model_name": "mock_model.pt",
        "epochs": 10,
        "device": "mock_device",
        "imgsz": 640,
        "patience": 5,
        "user_email": "user1@abc.com"
    }

    response = client.request(method="POST", url="/fine_tune", json=payload, headers=auth_headers)

    assert response.status_code == 201
    assert "fine_tuning_results" in response.json()
    assert "/tables/p4_ft_results.html" in response.json()["fine_tuning_results"]
    
    mock_construct_file_paths.assert_called_once()
    mock_fine_tune.assert_called_once()
    mock_jinja_templates.assert_called_once()
    mock_jinja_templates.return_value.get_template.return_value.render.assert_called_once()
    mock_open.assert_called()

@patch("p4_api.p4_routers.p4_routers_pped.yolo_fine_tuning.detect_ppe")
def test_detect_ppe(mock_detect_ppe, override_get_session, auth_headers):
    """Test to check the validity of the endpoint that performs PPE detection."""
    mock_detect_ppe.return_value = "detect_ppe called successfully."

    payload = {"run_name": "mock_run"}

    response = client.request(method="POST", url="/detect_ppe", json=payload, headers=auth_headers)

    assert response.status_code == 200
    assert "detect_ppe" in response.json()
    assert "PPE detection in progress" in response.json()["detect_ppe"]
    mock_detect_ppe.assert_called()

@patch("p4_api.p4_routers.p4_routers_pped.Jinja2Templates")
@patch("builtins.open", new_callable=mock_open)
def test_all_ft_runs(mock_open, mock_jinja_templates, override_get_session, auth_headers):
    """Test to check the validity of the endpoint that returns the details of all fine-tuning runs."""
    mock_jinja_templates.return_value.get_template.return_value.return_value = "render called successfully."

    response = client.request(method="GET", url="all_ft_runs", headers=auth_headers)

    assert response.status_code == 200
    assert "all_runs" in response.json()
    assert "/tables/p4_all_runs.html" in response.json()["all_runs"]

    mock_jinja_templates.assert_called_once()
    mock_jinja_templates.return_value.get_template.return_value.render.assert_called_once()
    mock_open.assert_called()

@patch("p4_api.p4_routers.p4_routers_pped.shutil.rmtree")
def test_delete_run(mock_rmtree, override_get_session, auth_headers):
    """Test to checkthe validity of the endpoint that deletes a fine-tuning run."""
    payload = {"run_name": "mock_run"}

    response = client.request(method="DELETE", url="/delete_run", json=payload, headers=auth_headers)

    assert response.status_code == 204
    mock_rmtree.assert_called()