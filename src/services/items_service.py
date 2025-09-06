from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.repositories.items import ItemRepository
from src.schemas import ItemIn, ItemOut

class ItemsService:
    def __init__(self, db: Session):
        self.repo = ItemRepository(db)

    def create(self, payload: ItemIn) -> ItemOut:
        if self.repo.get_by_name(payload.name):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Item ya existe")
        obj = self.repo.create(payload.name)
        return ItemOut.model_validate(obj)

    def get(self, item_id: int) -> ItemOut:
        obj = self.repo.get(item_id)
        if not obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No encontrado")
        return ItemOut.model_validate(obj)

    def list(self, skip: int, limit: int, q: str | None):
        objs = self.repo.list(skip=skip, limit=limit, q=q)
        return [ItemOut.model_validate(o) for o in objs]
