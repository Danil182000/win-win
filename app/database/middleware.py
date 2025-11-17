from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from app.database.base import SessionLocal
import logging

logger = logging.getLogger(__name__)

class DatabaseMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        logger.info(f"Middleware: обработка события типа {type(event).__name__}")
        
        db = SessionLocal()
        data['db'] = db
        try:
            result = await handler(event, data)
            logger.info(f"Middleware: обработчик завершился успешно")
            return result
        except Exception as e:
            logger.error(f"Middleware: ошибка в обработчике: {e}")
            db.rollback()
            raise e
        finally:
            db.close()
            logger.info("Middleware: сессия БД закрыта")