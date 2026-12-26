from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from application.models.chat import Chat, ChatParticipant
from application.exception.chat import ChatBadRequestForbidden


async def check_chat_access(
    chat_id: int,
    current_user_id: int,
    session: AsyncSession
) -> Chat:
    query = (select(Chat).
        join(ChatParticipant, Chat.id == ChatParticipant.chat_id).
        where(ChatParticipant.chat_id == chat_id, ChatParticipant.user_id == current_user_id))
    result = await session.execute(query)
    chat = result.scalar()
    if chat is None:
        raise ChatBadRequestForbidden
    return chat

