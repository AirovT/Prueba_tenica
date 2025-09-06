
from fastapi import FastAPI
from .db import Base, engine
from .routers import clientes as clientes_router
from .routers import zonas as zonas_router
from .routers import vendedores as vendedores_router
from .routers import productos as productos_router
from .routers import ventas as ventas_router
from .routers import reportes as reportes_router
from .ui import router as ui_router  

app = FastAPI(title="Prueba Técnica API", version="1.3.0")

app.include_router(clientes_router.router)
app.include_router(zonas_router.router)
app.include_router(vendedores_router.router)
app.include_router(productos_router.router)
app.include_router(ventas_router.router)
app.include_router(reportes_router.router)
app.include_router(ui_router.router)