from sqlalchemy import select
from sqlalchemy.orm import Session
from src.models import Cliente

class ClientesRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, id_: int):
        return self.db.get(Cliente, id_)

    def get_by_email(self, email: str):
        return self.db.execute(
            select(Cliente).where(Cliente.email == email)
        ).scalar_one_or_none()

    def list(self, q: str | None = None, offset: int = 0, limit: int = 20):
        query = self.db.query(Cliente)

        if q:
            like = f"%{q}%"
            query = query.filter(Cliente.nombre.ilike(like))

        total = query.count()
        items = query.offset(offset).limit(limit).all()

        return items, total

    def create(self, obj: Cliente):
        self.db.add(obj)
        self.db.flush()       
        self.db.commit()         
        self.db.refresh(obj)
        return obj

    def delete(self, obj: Cliente):
        self.db.delete(obj)
        self.db.commit()        
