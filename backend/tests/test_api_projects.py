from tests._helpers import png_bytes


async def _new_project(client, auth_headers, name="P") -> int:
    resp = await client.post("/api/projects", json={"name": name}, headers=auth_headers)
    return resp.json()["id"]


async def test_create_project_201(client, auth_headers):
    resp = await client.post(
        "/api/projects", json={"name": "My Project"}, headers=auth_headers
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "My Project"


async def test_create_project_422_validation(client, auth_headers):
    resp = await client.post("/api/projects", json={"name": ""}, headers=auth_headers)
    assert resp.status_code == 422


async def test_analyze_image_200(client, auth_headers):
    pid = await _new_project(client, auth_headers)
    resp = await client.post(
        f"/api/projects/{pid}/analyze",
        files={"file": ("ref.png", png_bytes(), "image/png")},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert "palette" in resp.json()["attributes"]


async def test_analyze_no_image_400(client, auth_headers):
    pid = await _new_project(client, auth_headers)
    resp = await client.post(f"/api/projects/{pid}/analyze", headers=auth_headers)
    assert resp.status_code == 400


async def test_generate_202_async(client, auth_headers):
    pid = await _new_project(client, auth_headers)
    await client.post(
        f"/api/projects/{pid}/analyze",
        files={"file": ("ref.png", png_bytes(), "image/png")},
        headers=auth_headers,
    )
    resp = await client.post(
        f"/api/projects/{pid}/generate",
        json={"prompt": "a cat", "preset_slug": "retrato"},
        headers=auth_headers,
    )
    assert resp.status_code == 202
    body = resp.json()
    assert body["status"] == "completed"
    assert body["image_url"].startswith("http")


async def test_generate_no_analysis_400(client, auth_headers):
    pid = await _new_project(client, auth_headers)
    resp = await client.post(
        f"/api/projects/{pid}/generate",
        json={"prompt": "a cat"},
        headers=auth_headers,
    )
    assert resp.status_code == 400


async def test_list_generations_200(client, auth_headers):
    pid = await _new_project(client, auth_headers)
    await client.post(
        f"/api/projects/{pid}/analyze",
        files={"file": ("ref.png", png_bytes(), "image/png")},
        headers=auth_headers,
    )
    await client.post(
        f"/api/projects/{pid}/generate", json={"prompt": "x"}, headers=auth_headers
    )
    resp = await client.get(f"/api/projects/{pid}/generations", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


async def test_list_presets_200(client, auth_headers):
    resp = await client.get("/api/presets", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 4
