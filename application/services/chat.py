from typing import List

from sqlalchemy import select, func, insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from application.exception.chat import ChatBadRequest
from application.exception.messages import ConversationNotFound
from application.models.user import User
from application.models.chat import Chat, ChatParticipant
from application.models import Message
from application.schemas.message import MessageResponse


async def save_chat_in_db(user_id: int, companion_id: int, session: AsyncSession):
    if user_id == companion_id:
        raise ChatBadRequest
    try:
        query = select(User).where(User.id == companion_id)
        result = await session.execute(query)
        companion = result.scalar_one_or_none()

        if companion is None:
            raise ConversationNotFound

        query = (select(
            ChatParticipant.chat_id).
                 where(ChatParticipant.user_id.in_([user_id, companion_id])).
                 group_by(ChatParticipant.chat_id).
                 having(func.count(ChatParticipant.user_id) == 2)
                 )
        result = await session.execute(query)
        chat_participant = result.scalar_one_or_none()
        if chat_participant:
            return chat_participant

        chat = Chat()
        session.add(chat)
        await session.flush()

        user = ChatParticipant(chat_id=chat.id, user_id=user_id)
        companion = ChatParticipant(chat_id=chat.id, user_id=companion_id)
        session.add(user)
        session.add(companion)

        await session.commit()
        return chat.id
    except SQLAlchemyError as e:
        await session.rollback()
        raise


async def get_user_chats(user_id: int, session: AsyncSession):
    current_user = aliased(ChatParticipant, name="current_user_cp")
    companion = aliased(ChatParticipant, name="companion_cp")

    user_chats = (
        select(current_user.chat_id)
        .where(current_user.user_id == user_id)
    )

    final_query = (
        select(companion.chat_id, User.id, User.username)
        .join_from(User, companion, User.id == companion.user_id)
        .where(companion.chat_id.in_(user_chats))
        .where(companion.user_id != user_id)
    )
    result = await session.execute(final_query)
    chats = result.all()
    chat_result = []
    for elem in chats:
        chat_result.append({
            "chat_id": elem.chat_id,
            "companion": {
                "id": elem.id,
                "username": elem.username
            }
        })

    return chat_result


async def get_messages_from_db(
        chat_id: int,
        offset: int,
        limit: int,
        session: AsyncSession,
) -> List[MessageResponse]:
    query = select(Message).where(Message.chat_id == chat_id).order_by(Message.date.desc()).offset(offset).limit(limit)
    result = await session.execute(query)
    return list(result.scalars().all())


async def create_message_in_db(
        chat_id: int,
        text: str,
        current_user_id: int,
        session: AsyncSession
) -> Message:
    message = Message(sender_id=current_user_id, chat_id=chat_id, text=text)
    session.add(message)
    await session.commit()
    return message