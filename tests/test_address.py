from fastapi.testclient import TestClient


def test_health(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "db": "connected"}


def test_create_and_list_address(client: TestClient):
    payload = {
        "street": "MG Road",
        "city": "Bangalore",
        "state": "Karnataka",
        "country": "India",
        "latitude": 12.9716,
        "longitude": 77.5946,
    }

    response = client.post("/api/v1/addresses/", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["street"] == payload["street"]
    assert body["city"] == payload["city"]
    assert isinstance(body["id"], str)
    assert len(body["id"]) == 36

    list_response = client.get("/api/v1/addresses/")
    assert list_response.status_code == 200
    assert any(item["id"] == body["id"] for item in list_response.json())


def test_update_address(client: TestClient):
    payload = {
        "street": "Brigade Road",
        "city": "Bangalore",
        "state": "Karnataka",
        "country": "India",
        "latitude": 12.9716,
        "longitude": 77.5946,
    }

    create_response = client.post("/api/v1/addresses/", json=payload)
    address_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/v1/addresses/{address_id}", json={"city": "Chennai"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["city"] == "Chennai"


def test_delete_address(client: TestClient):
    payload = {
        "street": "MG Road",
        "city": "Bangalore",
        "state": "Karnataka",
        "country": "India",
        "latitude": 12.9716,
        "longitude": 77.5946,
    }

    create_response = client.post("/api/v1/addresses/", json=payload)
    address_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/v1/addresses/{address_id}")
    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Address deleted successfully"

    not_found_response = client.get(f"/api/v1/addresses/{address_id}")
    assert not_found_response.status_code == 404


def test_nearby_route_does_not_match_address_id(client: TestClient):
    payload = {
        "street": "Nearby Test",
        "city": "Test City",
        "state": "TC",
        "country": "Testland",
        "latitude": 11.11,
        "longitude": 22.22,
    }

    client.post("/api/v1/addresses/", json=payload)

    response = client.get(
        "/api/v1/addresses/nearby?latitude=11.11&longitude=22.22&distance=11"
    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)
