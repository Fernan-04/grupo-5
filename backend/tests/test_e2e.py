from tests._helpers import png_bytes


async def test_e2e_full_flow(client, auth_headers):
    # 1. create project
    pid = (
        await client.post("/api/projects", json={"name": "E2E"}, headers=auth_headers)
    ).json()["id"]

    # 2. analyze reference image
    analyze = await client.post(
        f"/api/projects/{pid}/analyze",
        files={"file": ("ref.png", png_bytes(size=16), "image/png")},
        headers=auth_headers,
    )
    assert analyze.status_code == 200

    # 3. generate
    gen = await client.post(
        f"/api/projects/{pid}/generate",
        json={"prompt": "a mountain", "preset_slug": "producto"},
        headers=auth_headers,
    )
    assert gen.status_code == 202

    # 4. list generations
    listing = await client.get(
        f"/api/projects/{pid}/generations", headers=auth_headers
    )
    assert listing.status_code == 200
    data = listing.json()
    assert len(data) == 1
    assert data[0]["image_url"].startswith("http")
    assert data[0]["status"] == "completed"
