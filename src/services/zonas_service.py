
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from src.schemas import ZonaIn, ZonaOut, ZonaUpdate
from src.models import Zona
from src.repositories.zonas import ZonasRepository

class ZonasService:
    def __init__(self, db: Session):
        self.repo = ZonasRepository(db)
        self.db = db  

    def create(self, payload: ZonaIn) -> ZonaOut:
        if self.repo.get_by_nombre(payload.nombre_zona):
            raise HTTPException(status_code=409, detail="Zona ya existe")
        obj = Zona(nombre_zona=payload.nombre_zona, descripcion=payload.descripcion)
        obj = self.repo.create(obj)
        return ZonaOut.model_validate(obj)

    def get(self, id_: int) -> ZonaOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Zona no encontrada")
        return ZonaOut.model_validate(obj)

    def list(self, q: str = None, page: int = 1, limit: int = 100):
        offset = (page - 1) * limit
        query = self.db.query(Zona)
        
        if q:
            query = query.filter(Zona.nombre_zona.ilike(f"%{q}%"))
        
        items = query.offset(offset).limit(limit).all()
        total = query.count()
        
        return items, total

    def update(self, id_: int, payload: ZonaUpdate) -> ZonaOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Zona no encontrada")
        data = payload.model_dump(exclude_unset=True)
        if "nombre_zona" in data and data["nombre_zona"] != obj.nombre_zona:
            if self.repo.get_by_nombre(data["nombre_zona"]):
                raise HTTPException(status_code=409, detail="Zona ya existe")
        for k, v in data.items():
            setattr(obj, k, v)
        self.db.commit()
        self.db.refresh(obj)
        return ZonaOut.model_validate(obj)

    def delete(self, id_: int):
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Zona no encontrada")
        self.repo.delete(obj)