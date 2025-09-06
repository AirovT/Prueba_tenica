from sqlalchemy.orm import Session
from src.models import Item

class ItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def get_by_name(self, name: str) -> Item | None:
        return self.db.query(Item).filter(Item.name == name).first()

    def create(self, name: str) -> Item:
        obj = Item(name=name)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def list(self, skip: int = 0, limit: int = 50, q: str | None = None):
        query = self.db.query(Item)
        if q:
            query = query.filter(Item.name.ilike(f"%{q}%"))
        return query.order_by(Item.id).offset(skip).limit(limit).all()
