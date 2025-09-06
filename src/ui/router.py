
from fastapi import APIRouter, Depends, Request, Query, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from src.db import get_db
from src.services.clientes_service import ClientesService
from src.services.productos_service import ProductosService
from src.services.ventas_service import VentasService
from src.services.reportes_service import ReportesService
from src.schemas import ClienteIn, ClienteUpdate
from datetime import datetime
from src.services.vendedores_service import VendedoresService
from decimal import Decimal

router = APIRouter(tags=["UI"])
templates = Jinja2Templates(directory="templates")

# ---------- HOME / DASH ----------
@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("base.html", {"request": request, "page": "home"})

# ---------- CLIENTES ----------
@router.get("/ui/clientes", response_class=HTMLResponse)
def ui_clientes(
    request: Request,
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    svc = ClientesService(db)
    items, total = svc.list(q=q, page=page, limit=limit) 
    ctx = {"request": request, "items": items, "total": total, "q": q or "", "page": page, "limit": limit}
    if request.headers.get("HX-Request") == "true":
        return templates.TemplateResponse("_clientes_table.html", ctx)
    return templates.TemplateResponse("clientes.html", ctx)

@router.post("/ui/clientes/crear", response_class=HTMLResponse)
def ui_clientes_crear(
    request: Request,
    nombre: str = Form(...),
    email: str | None = Form(None),
    telefono: str | None = Form(None),
    direccion: str | None = Form(None),
    db: Session = Depends(get_db),
):
    svc = ClientesService(db)
    payload = ClienteIn(
            nombre=nombre,
            email=email,
            telefono=telefono,
            direccion=direccion
        )
    svc.create(payload)
    return ui_clientes(request, q=None, page=1, limit=10, db=db)

@router.get("/ui/clientes/{cliente_id}/editar", response_class=HTMLResponse)
def ui_clientes_editar(
    request: Request,
    cliente_id: int,
    db: Session = Depends(get_db)
):
    svc = ClientesService(db)
    cliente = svc.get(cliente_id)
    return templates.TemplateResponse(
        "clientes_editar.html",
        {"request": request, "cliente": cliente}
    )


@router.post("/ui/clientes/{cliente_id}/eliminar", response_class=HTMLResponse, response_model=None)
def ui_clientes_eliminar(
    request: Request,
    cliente_id: int,
    db: Session = Depends(get_db)
):
    svc = ClientesService(db)
    svc.delete(cliente_id)

    return RedirectResponse(url="/ui/clientes", status_code=303)

# ---------- REPORTES ----------
@router.get("/ui/reportes", response_class=HTMLResponse)
def ui_reportes(request: Request):
    return templates.TemplateResponse("reportes.html", {"request": request})

@router.get("/ui/reportes/zonas-top", response_class=HTMLResponse)
def ui_reportes_zonas_top(
    request: Request,
    top_n: int = Query(3, ge=1, le=50),
    fecha_desde: str = Query(None),
    fecha_hasta: str = Query(None),
    db: Session = Depends(get_db),
):
    if not fecha_desde or not fecha_hasta:
        return templates.TemplateResponse("_reportes_zonas_top.html", 
                                        {"request": request, "rows": []})
    

    fecha_desde_date = datetime.strptime(fecha_desde, "%Y-%m-%d").date()
    fecha_hasta_date = datetime.strptime(fecha_hasta, "%Y-%m-%d").date()
    svc = ReportesService(db)
    rows = svc.zonas_top_por_vendedor(top_n=top_n, fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
    return templates.TemplateResponse("_reportes_zonas_top.html", {"request": request, "rows": rows})

@router.get("/ui/reportes/zonas-sin", response_class=HTMLResponse)
def ui_reportes_zonas_sin(
    request: Request,
    fecha_desde: str = Query(...),
    fecha_hasta: str = Query(...),
    db: Session = Depends(get_db),
):
    if not fecha_desde or not fecha_hasta:
        return templates.TemplateResponse("_reportes_zonas_top.html", 
                                        {"request": request, "rows": []})
    

    fecha_desde_date = datetime.strptime(fecha_desde, "%Y-%m-%d").date()
    fecha_hasta_date = datetime.strptime(fecha_hasta, "%Y-%m-%d").date()
    svc = ReportesService(db)
    rows = svc.zonas_sin_ventas(fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
    return templates.TemplateResponse("_reportes_zonas_sin.html", {"request": request, "rows": rows})

@router.get("/ui/reportes/vendedores-sin", response_class=HTMLResponse)
def ui_reportes_vendedores_sin(
    request: Request,
    fecha_desde: str = Query(...),
    fecha_hasta: str = Query(...),
    db: Session = Depends(get_db),
):
    if not fecha_desde or not fecha_hasta:
        return templates.TemplateResponse("_reportes_zonas_top.html", 
                                        {"request": request, "rows": []})
    
 
    fecha_desde_date = datetime.strptime(fecha_desde, "%Y-%m-%d").date()
    fecha_hasta_date = datetime.strptime(fecha_hasta, "%Y-%m-%d").date()
    svc = ReportesService(db)
    rows = svc.vendedores_sin_ventas(fecha_desde=fecha_desde, fecha_hasta=fecha_hasta)
    return templates.TemplateResponse("_reportes_vendedores_sin.html", {"request": request, "rows": rows})

@router.get("/ui/reportes/clientes-anio", response_class=HTMLResponse)
def ui_reportes_clientes_anio(
    request: Request,
    db: Session = Depends(get_db),
):
    svc = ReportesService(db)
    rows = svc.ventas_por_cliente_por_anio()
    return templates.TemplateResponse("_reportes_clientes_anio.html", {"request": request, "rows": rows})

# ---------- VENTAS (CRUD COMPLETO) ----------
@router.get("/ui/ventas", response_class=HTMLResponse)
def ui_ventas_lista(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    try:
        offset = (page - 1) * limit
        
        ventas = VentasService(db).list(skip=offset, limit=limit)
        
        return templates.TemplateResponse("ventas_lista.html", {
            "request": request,
            "ventas": ventas,
            "page": page,
            "limit": limit,
            "total": len(ventas)  
        })
    except Exception as e:
        print(f"Error al obtener ventas: {str(e)}")
        return templates.TemplateResponse("ventas_lista.html", {
            "request": request,
            "ventas": [],
            "page": page,
            "limit": limit,
            "total": 0
        })

@router.get("/ui/ventas/nueva", response_class=HTMLResponse)
def ui_ventas_nueva(request: Request, db: Session = Depends(get_db)):
    from src.services.zonas_service import ZonasService
    from src.services.vendedores_service import VendedoresService
    
    clientes = ClientesService(db).list(q=None, page=1, limit=100)[0]
    vendedores = VendedoresService(db).list(q=None, page=1, limit=100)[0]
    zonas = ZonasService(db).list(q=None, page=1, limit=100)[0]
    productos = ProductosService(db).list(skip=0, limit=100, q=None, categoria=None)
    
    return templates.TemplateResponse("ventas_nueva.html", {
        "request": request, 
        "clientes": clientes, 
        "vendedores": vendedores, 
        "zonas": zonas, 
        "productos": productos
    })

@router.get("/ui/ventas/editar/{venta_id}", response_class=HTMLResponse)
def ui_ventas_editar(
    request: Request,
    venta_id: int,
    db: Session = Depends(get_db),
):
    venta = VentasService(db).get(venta_id)
    from src.services.zonas_service import ZonasService
    from src.services.vendedores_service import VendedoresService
    clientes = ClientesService(db).list(q=None, page=1, limit=100)[0]
    vendedores = VendedoresService(db).list(q=None, page=1, limit=100)[0]
    zonas = ZonasService(db).list(q=None, page=1, limit=100)[0]
    productos = ProductosService(db).list(skip=0, limit=100, q=None, categoria=None)
    
    return templates.TemplateResponse("ventas_editar.html", {
        "request": request,
        "venta": venta,
        "clientes": clientes,
        "vendedores": vendedores,
        "zonas": zonas,
        "productos": productos
    })

@router.post("/ui/ventas/editar/{venta_id}", response_class=HTMLResponse)
async def ui_ventas_editar_post(
    request: Request,
    venta_id: int,
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    
    id_cliente = form_data.get("id_cliente")
    id_vendedor = form_data.get("id_vendedor")
    id_zona = form_data.get("id_zona")
    
    detalles = []
    i = 0
    while f"id_producto_{i}" in form_data:
        id_producto_val = form_data.get(f"id_producto_{i}")
        cantidad_val = form_data.get(f"cantidad_{i}")
        precio_val = form_data.get(f"precio_unitario_{i}")
        
        if id_producto_val and cantidad_val and precio_val and id_producto_val != "":
            try:
                detalles.append({
                    "id_producto": int(id_producto_val),
                    "cantidad": int(cantidad_val),
                    "precio_unitario": Decimal(precio_val)
                })
            except (ValueError, TypeError):
                pass
        i += 1
    
    payload = {
        "id_cliente": int(id_cliente),
        "id_vendedor": int(id_vendedor),
        "id_zona": int(id_zona),
        "detalles": detalles
    }
    
    try:
        venta = VentasService(db).update(venta_id, payload)
        return RedirectResponse(url=f"/ui/ventas/{venta_id}?success=true", status_code=303)
    except Exception as e:
        return RedirectResponse(url=f"/ui/ventas/editar/{venta_id}?error=actualizacion", status_code=303)

@router.post("/ui/ventas/eliminar/{venta_id}", response_class=HTMLResponse)
def ui_ventas_eliminar(
    request: Request,
    venta_id: int,
    db: Session = Depends(get_db),
):
    try:
        VentasService(db).delete(venta_id)
        return RedirectResponse(url="/ui/ventas?success=eliminada", status_code=303)
    except Exception as e:
        return RedirectResponse(url="/ui/ventas?error=eliminacion", status_code=303)