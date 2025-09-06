from fastapi import HTTPException
from sqlalchemy.orm import Session
from src.schemas import ClienteIn, ClienteOut, ClienteUpdate
from src.models import Cliente
from src.repositories.clientes import ClientesRepository
from sqlalchemy import or_

class ClientesService:
    def __init__(self, db: Session):
        self.repo = ClientesRepository(db)
        self.db = db

    def create(self, payload: ClienteIn) -> ClienteOut:
        if payload.email and self.repo.get_by_email(payload.email):
            raise HTTPException(status_code=409, detail="Email ya registrado")
        obj = Cliente(
            nombre=payload.nombre,
            email=payload.email,
            telefono=payload.telefono,
            direccion=payload.direccion,
        )
        obj = self.repo.create(obj)
        return ClienteOut.model_validate(obj)

    def get(self, id_: int) -> ClienteOut:
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        return ClienteOut.model_validate(obj)


    def list(self, q: str = None, page: int = 1, limit: int = 100):
        query = self.db.query(Cliente)
        
        if q:
            query = query.filter(
                or_(
                    Cliente.nombre.ilike(f"%{q}%"),
                    Cliente.email.ilike(f"%{q}%")
                )
            )
        
        offset = (page - 1) * limit
        items = query.offset(offset).limit(limit).all()
        total = query.count()
        
        return items, total

    def update(self, id_: int, payload: ClienteUpdate):
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        if payload.email and payload.email != obj.email:
            if self.repo.get_by_email(payload.email):
                raise HTTPException(status_code=409, detail="Email ya registrado")
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        return ClienteOut.model_validate(obj)

    def delete(self, id_: int):
        obj = self.repo.get(id_)
        if not obj:
            raise HTTPException(status_code=404, detail="Cliente no encontrado")
        self.repo.delete(obj)
