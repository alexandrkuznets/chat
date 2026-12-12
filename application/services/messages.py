from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from application.models.message import Message
from application.models.user import User
from application.exception.messages import ConversationNotFound


async def save_message_in_db(sender: int, receiver: int, text: str, session: AsyncSession):
    query = select(User).where(User.id == receiver)
    result = await session.execute(query)
    if result.scalar_one_or_none() is None:
        raise ConversationNotFound
    try:
        message = Message(sender_id=sender, receiver_id=receiver, text=text)
        session.add(message)
        await session.commit()
        await session.refresh(message)
        return message
    except Exception as ex:
        await session.rollback()
        raise ex
