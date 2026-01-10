from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.api.dependencies import get_label_image_service
from app.core.exceptions.common import NotFoundError, ValidationError
from app.schemas.label_image import (
    LabelImageCreate,
    LabelImageListResponse,
    LabelImageResponse,
    LabelImageUpdate,
)
from app.services.LabelImageService import LabelImageService

router = APIRouter(prefix="/label-images", tags=["Label Images"])


@router.post("", response_model=LabelImageResponse, status_code=status.HTTP_201_CREATED)
async def create_label_image(
    payload: LabelImageCreate,
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        return await service.create(payload)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post(
    "/bulk",
    response_model=List[LabelImageResponse],
    status_code=status.HTTP_201_CREATED,
)
async def bulk_create_label_images(
    payloads: List[LabelImageCreate],
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        return await service.bulk_create(payloads)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{image_id}", response_model=LabelImageResponse)
async def get_label_image(
    image_id: UUID,
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        return await service.get(image_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("", response_model=LabelImageListResponse)
async def list_label_images(
    request: Request,
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        base_url = str(request.url.replace(query=""))
        return await service.get_page(limit=limit, offset=offset, base_url=base_url)
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{image_id}", response_model=LabelImageResponse)
async def update_label_image(
    image_id: UUID,
    payload: LabelImageUpdate,
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        return await service.update(image_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{image_id}", response_model=bool)
async def delete_label_image(
    image_id: UUID,
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        return await service.delete(image_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/bulk", response_model=None)
async def bulk_delete_label_images(
    ids: List[UUID],
    service: LabelImageService = Depends(get_label_image_service),
):
    try:
        await service.bulk_delete(ids)
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
