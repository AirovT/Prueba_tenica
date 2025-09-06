
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from src.schemas import VendedorIn, VendedorOut, VendedorUpdate
from src.models import Vendedor
from src.repositories.vendedores import VendedoresRepository

class VendedoresService:
    def __init__(self, db: Session):
        self.repo = VendedoresRepository(db)
        self.db = db  

    def create(self, payload: VendedorIn) -> VendedorOut:
        if payload.email and self.repo.get_by_email(payload.email):
            raise HTTPException(status_code=409, detail="Email ya registrado")
        obj = Vendedor(nombre=payload.nombre, email=payload.email)
        obj = self.repo.create(obj)
        return VendedorOut.model_validate(obj)

    def get(self, id_: int) -> VendedorOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Vendedor no encontrado")
        return VendedorOut.model_validate(obj)

    def list(self, q: str = None, page: int = 1, limit: int = 100):
        query = self.db.query(Vendedor)
        
        if q:
            query = query.filter(
                or_(
                    Vendedor.nombre.ilike(f"%{q}%"),
                    Vendedor.email.ilike(f"%{q}%")
                )
            )
        
        offset = (page - 1) * limit
        
        items = query.offset(offset).limit(limit).all()
        total = query.count()
        
        return items, total

    def update(self, id_: int, payload: VendedorUpdate):
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Vendedor no encontrado")
        data = payload.model_dump(exclude_unset=True)
        if "email" in data and data["email"] and data["email"] != obj.email:
            if self.repo.get_by_email(data["email"]):
                raise HTTPException(status_code=409, detail="Email ya registrado")
        for k, v in data.items():
            setattr(obj, k, v)
        self.db.commit()
        self.db.refresh(obj)
        return VendedorOut.model_validate(obj)

    def delete(self, id_: int):
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Vendedor no encontrado")
        self.repo.delete(obj)