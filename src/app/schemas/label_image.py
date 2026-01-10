import uuid
from datetime import datetime
from typing import List

from pydantic import AnyHttpUrl, BaseModel, Field


class LabelImageBase(BaseModel):
    name: str | None = Field(default=None, max_length=256)
    is_default: bool = False
    image_content_type: str = Field(max_length=100)
    image_data: str = Field()


class LabelImageEntity(LabelImageBase):
    id: uuid.UUID
    created_at: datetime
    modified_at: datetime
    path: str | None = None


class LabelImageCreate(LabelImageBase):
    pass


class LabelImageResponse(LabelImageBase):
    label_image_id: str
    created_at: datetime
    modified_at: datetime


class LinkItem(BaseModel):
    href: AnyHttpUrl
    type: str = "string"


class PaginationLinks(BaseModel):
    first: LinkItem | None = None
    last: LinkItem | None = None
    prev: LinkItem | None = None
    next: LinkItem | None = None


class LabelImageListResponse(BaseModel):
    images: List[LabelImageResponse]
    total: int
    page: int
    pages: int
    links: PaginationLinks


class LabelImagePublic(LabelImageBase):
    model_config = {"from_attributes": True}


class LabelImageUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=256)
    is_default: bool | None = None
    image_content_type: str | None = Field(default=None, max_length=100)
    image_data: str | None = None


class DeleteResponse(BaseModel):
    deleted: bool = True
    label_image_id: str
