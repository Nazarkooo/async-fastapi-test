import logging
import math
import uuid
from typing import List, Protocol

from celery import Task

from app.core.exceptions.common import NotFoundError
from app.core.worker.functions import delete_image_task, save_image_task
from app.crud.base import CRUD
from app.schemas.label_image import (
    LabelImageCreate,
    LabelImageEntity,
    LabelImageListResponse,
    LabelImageResponse,
    LabelImageUpdate,
    LinkItem,
    PaginationLinks,
)

logger = logging.getLogger(__name__)


class LabelImageService:
    def __init__(
        self, repo: CRUD, delete_task: delete_image_task, save_task: save_image_task
    ) -> None:
        self.repo = repo
        self.delete_task = delete_task
        self.save_task = save_task

    async def get_page(
        self,
        limit: int,
        offset: int,
        base_url: str,
    ) -> LabelImageListResponse:
        try:
            total, entities = await self.repo.get_page(limit=limit, offset=offset)
        except Exception:
            logger.exception("Error while fetching label image page")
            raise

        page = offset // limit + 1
        pages = math.ceil(total / limit) if limit else 1

        def link(p: int | None) -> LinkItem | None:
            if not p or p < 1 or p > pages:
                return None
            return LinkItem(
                href=f"{base_url}?page={p}&page_size={limit}",
            )

        return LabelImageListResponse(
            images=[self._entity_to_response(e) for e in entities],
            total=total,
            page=page,
            pages=pages,
            links=PaginationLinks(
                first=link(1),
                last=link(pages),
                prev=link(page - 1),
                next=link(page + 1),
            ),
        )

    async def get(self, image_id: uuid.UUID) -> LabelImageResponse:
        try:
            entity = await self.repo.get_by_id(image_id)
        except KeyError as e:
            logger.warning(f"Label image not found: {image_id}")
            raise NotFoundError(str(e)) from e
        except Exception:
            logger.exception(f"Error while getting label image {image_id}")
            raise

        return self._entity_to_response(entity)

    async def create(self, data: LabelImageCreate) -> LabelImageResponse:
        try:
            entity = await self.repo.create(data)
            self.save_task.delay(
                b64_string=entity.image_data,
                filename=entity.name,
                content_type=entity.image_content_type,
            )
        except Exception:
            logger.exception("Error while creating label image")
            raise

        return self._entity_to_response(entity)

    async def update(
        self,
        image_id: uuid.UUID,
        data: LabelImageUpdate,
    ) -> LabelImageResponse:
        payload = data.model_dump(exclude_unset=True)
        entity_data = LabelImageUpdate(**payload)

        try:
            entity = await self.repo.update(image_id, entity_data)
        except KeyError as e:
            logger.warning(f"Label image not found for update: {image_id}")
            raise NotFoundError(str(e)) from e
        except Exception:
            logger.exception(f"Error while updating label image {image_id}")
            raise

        return self._entity_to_response(entity)

    async def delete(self, image_id: uuid.UUID) -> bool:
        try:
            return await self.repo.delete(image_id)
        except Exception:
            logger.exception(f"Error while deleting label image {image_id}")
            raise

    async def bulk_create(
        self,
        items: List[LabelImageCreate],
    ) -> List[LabelImageResponse]:
        try:
            entities = await self.repo.bulk_create(items)
        except Exception:
            logger.exception("Error during bulk create label images")
            raise

        return [self._entity_to_response(e) for e in entities]

    async def bulk_delete(self, ids: List[uuid.UUID]) -> None:
        try:
            await self.repo.bulk_delete(ids)
        except Exception:
            logger.exception("Error during bulk delete label images")
            raise

    def _entity_to_response(self, entity: LabelImageEntity) -> LabelImageResponse:
        return LabelImageResponse(
            label_image_id=entity.id,
            name=entity.name,
            is_default=entity.is_default,
            image_content_type=entity.image_content_type,
            image_data=entity.image_data,
            created_at=entity.created_at,
            modified_at=entity.modified_at,
        )
