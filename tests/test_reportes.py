def test_reportes_zonas_sin_ventas(client):
    # metemos una venta en un rango anterior para no interferir
    from datetime import datetime
    id_c, id_v, id_z, id_p1 = (
        client.post("/clientes", json={"nombre":"RC","email":"rc@test.com"}).json()["id"],
        client.post("/vendedores", json={"nombre":"RV","email":"rv@test.com"}).json()["id"],
        client.post("/zonas", json={"nombre_zona":"RZ"}).json()["id"],
        client.post("/productos", json={"nombre":"RP","precio":"1.00","stock":5}).json()["id"],
    )
    client.post("/ventas", json={
        "id_cliente": id_c,
        "id_vendedor": id_v,
        "id_zona": id_z,
        "fecha": "2023-01-01T00:00:00",
        "detalles": [{"id_producto": id_p1, "cantidad": 1, "precio_unitario": "1.00"}]
    })

    r = client.get("/reportes/zonas-sin-ventas", params={"fecha_desde":"2024-01-01","fecha_hasta":"2024-12-31"})
    assert r.status_code == 200
    assert isinstance(r.json(), list)
