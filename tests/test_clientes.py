def test_crear_y_listar_clientes(client):
    r = client.post("/clientes", json={"nombre":"Cliente T", "email":"t@demo.test"})
    assert r.status_code == 201
    cid = r.json()["id"]

    r2 = client.get("/clientes", params={"q":"Cliente"})
    assert r2.status_code == 200
    assert any(c["id"] == cid for c in r2.json())

def test_conflict_email_unico(client):
    client.post("/clientes", json={"nombre":"X","email":"dup@demo.test"})
    r = client.post("/clientes", json={"nombre":"Y","email":"dup@demo.test"})
    assert r.status_code == 409
