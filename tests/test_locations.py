import pytest
from httpx import AsyncClient

api_path = "/api/v1/locations"

sample = {
    "name": "London",
    "latitude": 51.5074,
    "longitude": 0.1278,
    "tags": ["city", "capital", "Europe"],
}


async def test_create_locations(client: AsyncClient) -> None:
    r = await client.post(api_path, json=sample)
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == sample["name"]
    assert body["latitude"] == pytest.approx(sample["latitude"])
    assert body["longitude"] == pytest.approx(sample["longitude"])

    # An empty set implies that the 2 sets have the same elements.
    assert set(body["tags"]) - set(sample["tags"]) == set()

    assert "id" in body
    assert "updated_at" in body


async def test_list_locations(client: AsyncClient) -> None:
    r = await client.get(api_path)
    assert r.status_code == 200
    body = r.json()
    assert "locations" in body
    assert "total" in body
    assert body["total"] >= 9


async def test_list_locations_tag_filter(client: AsyncClient) -> None:
    await client.post(api_path, json={**sample, "tags": ["test"]})
    r = await client.get(api_path, params={"tag": "test"})
    assert r.status_code == 200
    for loc in r.json()["locations"]:
        assert "test" in loc["tags"]


async def test_get_location(client: AsyncClient) -> None:
    location_id = (await client.post(api_path, json=sample)).json()["id"]
    r = await client.get(f"{api_path}/{location_id}")
    assert r.status_code == 200
    assert r.json()["id"] == location_id


async def test_get_location_not_found(client: AsyncClient) -> None:
    r = await client.get(f"{api_path}/nonexistent-id")
    assert r.status_code == 404


async def test_update_location(client: AsyncClient) -> None:
    location_id = (await client.post(api_path, json=sample)).json()["id"]

    update_payload = {
        "latitude": 33.43,
        "longitude": -67.40,
    }

    r = await client.patch(
        f"{api_path}/{location_id}",
        json=update_payload,
    )
    assert r.status_code == 200
    assert r.json()["name"] == sample["name"]   # Should be unchanged.
    assert r.json()["latitude"] == pytest.approx(update_payload["latitude"])
    assert r.json()["longitude"] == pytest.approx(update_payload["longitude"])


async def test_delete_location(client: AsyncClient) -> None:
    location_id = (await client.post(api_path, json=sample)).json()["id"]
    r = await client.delete(f"{api_path}/{location_id}")
    assert r.status_code == 204

    r = await client.get(f"{api_path}/{location_id}")
    assert r.status_code == 404
