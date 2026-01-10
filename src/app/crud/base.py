import uuid
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

EntityT = TypeVar("EntityT")
UpdateEntityT = TypeVar("UpdateEntityT")
CreateEntityT = TypeVar("CreateEntityT")


class CRUD(ABC, Generic[EntityT, UpdateEntityT, CreateEntityT]):

    @abstractmethod
    async def get_page(self, limit: int, offset: int) -> tuple[int, list[EntityT]]:
        pass

    @abstractmethod
    async def get_all(self) -> list[EntityT]:
        pass

    @abstractmethod
    async def get_by_id(self, _id: uuid.UUID) -> EntityT:
        pass

    @abstractmethod
    async def create(self, entity: CreateEntityT) -> EntityT:
        pass

    @abstractmethod
    async def update(self, _id: uuid.UUID, entity: UpdateEntityT) -> EntityT:
        pass

    @abstractmethod
    async def delete(self, _id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def bulk_create(self, entities: list[CreateEntityT]) -> list[EntityT]:
        pass

    @abstractmethod
    async def bulk_delete(self, _ids: list[uuid.UUID]) -> None:
        pass
