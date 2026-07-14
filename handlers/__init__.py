from aiogram import Router

from .add_transaction import router as add_transaction_router
from .base import router as base_router
from .common import router as common_router

router = Router()

router.include_routers(
    base_router,
    add_transaction_router,
    common_router,
)

__all__ = ["router"]
