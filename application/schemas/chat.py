from pydantic import BaseModel


class ChatCreateSchema(BaseModel):
    companion_id: int


class ChatCompanion(BaseModel):
    id: int
    username: str


class ChatResponseSchema(BaseModel):
    chat_id: int
    companion: ChatCompanion
