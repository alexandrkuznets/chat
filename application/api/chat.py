from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from application.dependiences.auth import get_current_user
from application.models.user import User
from application.models.db_common import db_common
from application.schemas.chat import ChatCreateSchema, ChatResponseSchema
from application.services.chat import save_chat_in_db, get_user_chats
from dependiences.chats import check_chat_access

router = APIRouter(prefix="/chats", tags=["chat"])


@router.post("/")
async def create_chat(
        chat: ChatCreateSchema,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(db_common.session_getter)
):
    result = await save_chat_in_db(user_id=current_user.id, companion_id=chat.companion_id, session=session)
    return {"chat_id": result}


@router.get("/")
async def get_chats(
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(db_common.session_getter)
) -> list[ChatResponseSchema]:
    result = await get_user_chats(user_id=current_user.id, session=session)
    return result


@router.get("/{chat_id}/messages/")
async def get_messages_in_chat(
        chat_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(db_common.session_getter)
):
    chat = await check_chat_access(chat_id=chat_id, current_user_id=current_user.id, session=session)
    messages = await get_messages()