from fastapi import APIRouter


def get_router() -> APIRouter:
    from app.api.v1 import label_image

    router = APIRouter(prefix='/v1')
    router.include_router(label_image.router)
    return router
