from aiogram import Router

from .add_transaction import router as add_transaction_router
from .balance import router as balance_router
from .base import router as base_router
from .common import router as common_router
from .delete_transaction import router as delete_transaction_router
from .history import router as history_router
from .stats import router as stats_router

router = Router()

router.include_routers(
    base_router,
    add_transaction_router,
    balance_router,
    history_router,
    stats_router,
    delete_transaction_router,
    common_router,
)

__all__ = ["router"]
