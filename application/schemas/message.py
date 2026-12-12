from pydantic import BaseModel, field_validator, ConfigDict
from datetime import datetime

class BaseMessageSchema(BaseModel):
    text: str

    model_config = ConfigDict(from_attributes=True)

    @field_validator("text")
    @classmethod
    def check_text_field(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Empty messages are not allowed")
        if not (1 <= len(v) <= 5000):
            raise ValueError("text must be between 1 and 5000 characters")
        return v

class MessageCreate(BaseMessageSchema):
    pass

class MessageResponse(BaseMessageSchema):
    id: int
    chat_id: int
    sender_id: int
    date: datetime

