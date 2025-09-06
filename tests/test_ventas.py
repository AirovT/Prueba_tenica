def _bootstrap_maestros(client):
    v = client.post("/vendedores", json={"nombre":"Ana","email":"ana@test.com"})
    if v.status_code == 201:
        id_v = v.json()["id"]
    else:
        id_v = client.get("/vendedores").json()[0]["id"]

    z = client.post("/zonas", json={"nombre_zona":"Norte"})
    if z.status_code == 201:
        id_z = z.json()["id"]
    else:
        id_z = client.get("/zonas").json()[0]["id"]

    c = client.post("/clientes", json={"nombre":"C1","email":"c1@test.com"})
    if c.status_code == 201:
        id_c = c.json()["id"]
    else:
        id_c = client.get("/clientes").json()[0]["id"]

    p1 = client.post("/productos", json={"nombre":"P1","precio":"10.00","stock":100})
    id_p1 = p1.json()["id"] if p1.status_code == 201 else client.get("/productos").json()[0]["id"]

    return id_c, id_v, id_z, id_p1

def test_crear_y_obtener_venta(client):
    id_c, id_v, id_z, id_p1 = _bootstrap_maestros(client)
    r = client.post("/ventas", json={
        "id_cliente": id_c,
        "id_vendedor": id_v,
        "id_zona": id_z,
        "detalles": [{"id_producto": id_p1, "cantidad": 2, "precio_unitario": "5.50"}]
    })
    assert r.status_code == 201
    venta = r.json()
    assert venta["monto_total"] == "11.00"

    r2 = client.get(f"/ventas/{venta['id']}")
    assert r2.status_code == 200
    assert r2.json()["id"] == venta["id"]
