from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.worker.functions import delete_image_task, save_image_task
from app.crud.crud_label_image import LabelImageCRUD
from app.services.LabelImageService import LabelImageService


async def get_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    session_maker = request.app.state.session_maker
    async with session_maker() as session:
        yield session


async def get_label_image_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> LabelImageService:
    repo = LabelImageCRUD(session)

    return LabelImageService(
        repo=repo, save_task=save_image_task, delete_task=delete_image_task
    )
