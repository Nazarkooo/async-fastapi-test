import logging
import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUD
from app.models.label_image import LabelImage
from app.schemas.label_image import LabelImageCreate, LabelImageEntity, LabelImageUpdate

logger = logging.getLogger(__name__)


class LabelImageCRUD(CRUD[LabelImageEntity, LabelImageUpdate, LabelImageCreate]):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_page(
        self, limit: int, offset: int
    ) -> tuple[int, list[LabelImageEntity]]:
        total_stmt = select(func.count()).select_from(LabelImage)
        total = int(await self.session.scalar(total_stmt) or 0)

        stmt = (
            select(LabelImage)
            .order_by(LabelImage.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        res = await self.session.scalars(stmt)
        items = [
            LabelImageEntity.model_validate(model, from_attributes=True)
            for model in res.all()
        ]
        return total, items

    async def get_all(self) -> list[LabelImageEntity]:
        stmt = select(LabelImage).order_by(LabelImage.created_at.desc())
        res = await self.session.scalars(stmt)
        return [
            LabelImageEntity.model_validate(model, from_attributes=True)
            for model in res.all()
        ]

    async def get_by_id(self, _id: uuid.UUID) -> LabelImageEntity:
        stmt = select(LabelImage).where(LabelImage.id == _id)
        model = await self.session.scalar(stmt)
        if model is None:
            logger.error(f"LabelImage not found: {_id}")
            raise KeyError(f"LabelImage not found: {_id}")
        return LabelImageEntity.model_validate(model, from_attributes=True)

    async def create(self, entity: LabelImageCreate) -> LabelImageEntity:
        model = LabelImage(**entity.model_dump(exclude_unset=True))

        async with self.session.begin():
            self.session.add(model)

        await self.session.refresh(model)
        return LabelImageEntity.model_validate(model, from_attributes=True)

    async def update(
        self, _id: uuid.UUID, entity: LabelImageUpdate
    ) -> LabelImageEntity:
        async with self.session.begin():
            stmt = select(LabelImage).where(LabelImage.id == _id)
            model = await self.session.scalar(stmt)
            if model is None:
                logger.error(f"LabelImage not found for update:{_id}")
                raise KeyError(f"LabelImage not found: {_id}")

            data = entity.model_dump(exclude_unset=True, exclude={"id"})
            for key, value in data.items():
                setattr(model, key, value)

        await self.session.refresh(model)
        return LabelImageEntity.model_validate(model, from_attributes=True)

    async def delete(self, _id: uuid.UUID) -> bool:
        async with self.session.begin():
            stmt = delete(LabelImage).where(LabelImage.id == _id)
            res = await self.session.execute(stmt)
            deleted = (res.rowcount or 0) > 0

        if not deleted:
            logger.error(f"LabelImage not found for delete: {_id}")

        return deleted

    async def bulk_create(
        self, entities: list[LabelImageCreate]
    ) -> list[LabelImageEntity]:
        models = [
            LabelImage(**entity.model_dump(exclude_unset=True)) for entity in entities
        ]

        async with self.session.begin():
            self.session.add_all(models)

        for model in models:
            await self.session.refresh(model)

        return [
            LabelImageEntity.model_validate(model, from_attributes=True)
            for model in models
        ]

    async def bulk_delete(self, _ids: list[uuid.UUID]) -> None:
        if not _ids:
            return

        async with self.session.begin():
            stmt = delete(LabelImage).where(LabelImage.id.in_(_ids))
            await self.session.execute(stmt)
