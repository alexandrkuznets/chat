from typing import List

from fastapi import APIRouter, Depends, WebSocket, HTTPException
from fastapi.params import Query
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.websockets import WebSocketDisconnect

from application.dependiences.auth import get_current_user, get_user_from_token
from application.models.user import User
from application.models.db_common import db_common
from application.schemas.chat import ChatCreateSchema, ChatResponseSchema
from application.services.chat import save_chat_in_db, get_user_chats, get_messages_from_db, create_message_in_db
from application.dependiences.chats import check_chat_access
from application.exception.chat import ChatBadRequestForbidden
from application.schemas.message import MessageResponse, MessageCreate
from application.services.websocket_manager import manager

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
        offset: int = Query(ge=0, le=1000, default=0),
        limit: int = Query(ge=0, le=300, default=50),
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(db_common.session_getter)
) -> List[MessageResponse]:
    await check_chat_access(chat_id=chat_id, current_user_id=current_user.id, session=session)
    messages = await get_messages_from_db(
        chat_id=chat_id,
        session=session,
        offset=offset,
        limit=limit
    )
    return messages


@router.post("/{chat_id}/messages/", response_model=MessageResponse)
async def create_messages_in_chat(
        data: MessageCreate,
        chat_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(db_common.session_getter)
) -> MessageResponse:
    await check_chat_access(chat_id=chat_id, current_user_id=current_user.id, session=session)

    message = await create_message_in_db(chat_id=chat_id, text=data.text, current_user_id=current_user.id,
                                         session=session)
    return message


@router.websocket("/{chat_id}/ws/")
async def websocket_chat(websocket: WebSocket, chat_id: int):

    authorization = websocket.headers.get("authorization")

    if not authorization:
        await websocket.close(code=1008)
        return

    parts = authorization.split()

    if len(parts) != 2 or parts[0].lower() != "bearer":
        await websocket.close(code=1008)
        return

    token = parts[1]

    async with db_common.session_factory() as session:
        try:
            current_user = await get_user_from_token(
                token=token,
                session=session
            )

            await check_chat_access(
                chat_id=chat_id,
                current_user_id=current_user.id,
                session=session
            )

        except (HTTPException, ChatBadRequestForbidden):
            await websocket.close(code=1008)
            return

    current_user_id = current_user.id

    await manager.connect(chat_id, websocket)

    try:
        while True:
            try:
                data = await websocket.receive_json()
            except ValueError:
                await websocket.send_json({
                    "error": "Invalid JSON"
                })
                continue

            try:
                message_data = MessageCreate.model_validate(data)
            except ValidationError:
                await websocket.send_json({
                    "error": "Invalid message data"
                })
                continue

            async with db_common.session_factory() as session:

                await check_chat_access(
                    chat_id=chat_id,
                    current_user_id=current_user_id,
                    session=session
                )

                message = await create_message_in_db(
                    chat_id=chat_id,
                    text=message_data.text,
                    current_user_id=current_user_id,
                    session=session
                )

            message_response = {
                "id": message.id,
                "chat_id": message.chat_id,
                "sender_id": message.sender_id,
                "text": message.text,
                "date": message.date.isoformat()
            }

            await manager.broadcast(
                chat_id=chat_id,
                message=message_response
            )

    except WebSocketDisconnect:
        pass

    finally:
        manager.disconnect(chat_id, websocket)
