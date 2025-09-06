# src/repositories/zonas.py
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from src.models import Zona

class ZonasRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, id_: int):
        return self.db.get(Zona, id_)

    def get_by_nombre(self, nombre: str):
        return self.db.execute(
            select(Zona).where(Zona.nombre_zona == nombre)
        ).scalar_one_or_none()

    def list(self, q: str = None, offset: int = 0, limit: int = 100):
        query = self.db.query(Zona)
        
        if q:
            query = query.filter(
                or_(
                    Zona.nombre_zona.ilike(f"%{q}%"),
                    Zona.descripcion.ilike(f"%{q}%")
                )
            )
        
        total = query.count()
        items = query.offset(offset).limit(limit).all()
        
        return items, total

    def create(self, obj: Zona):
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj: Zona):
        self.db.delete(obj)
        self.db.commit()