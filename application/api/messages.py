from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from application.dependiences.auth import get_current_user
from application.models.db_common import db_common
from application.models.user import User
from application.schemas.message import MessageResponse, MessageCreate
from application.services.messages import save_message_in_db

router = APIRouter(prefix="/conversation", tags=["messages"])


# @router.get("/{user_id}/messages/")
# async def get_messages(
#         user_id: int,
#         offset: int = 0,
#         limit: int = 50,
#         current_user: User = Depends(get_current_user),
#         session: AsyncSession = Depends(db_common.session_getter)
# ) -> List[MessageResponse]:
#     result = await get_messages_from_db(
#         user_id=user_id,
#         current_user_id=current_user.id,
#         offset=offset,
#         limit=limit,
#         session=session)
#     return result


# @router.post("/{user_id}/messages/", responses={
#         404: {"description": "Собеседник не найден"},
#     },
# )
# async def send_messages(
#         user_id: int,
#         message: str,
#         current_user: User = Depends(get_current_user),
#         session: AsyncSession = Depends(db_common.session_getter)
# ) -> MessageCreate:
#     result = await save_message_in_db(receiver=user_id, sender=current_user.id, text=message, session=session)
#     return result
