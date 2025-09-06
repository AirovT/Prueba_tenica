def test_crear_producto(client):
    r = client.post("/productos", json={"nombre":"Prod T","precio":"9.99","stock":10})
    assert r.status_code == 201
    body = r.json()
    assert body["precio"] == "9.99"
    assert body["stock"] == 10

def test_listar_filtrado(client):
    client.post("/productos", json={"nombre":"Agua","precio":"1.00","stock":5,"categoria":"bebida"})
    r = client.get("/productos", params={"q":"Agua","categoria":"bebida"})
    assert r.status_code == 200
    data = r.json()
    assert len(data) >= 1
