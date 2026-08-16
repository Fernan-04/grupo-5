async def test_auth_required_401(client):
    resp = await client.post("/api/projects", json={"name": "P"})
    assert resp.status_code == 401


async def test_auth_valid_200(client, auth_headers):
    resp = await client.get("/api/presets", headers=auth_headers)
    assert resp.status_code == 200


async def test_auth_wrong_key_401(client):
    resp = await client.get("/api/presets", headers={"X-API-Key": "wrong"})
    assert resp.status_code == 401
