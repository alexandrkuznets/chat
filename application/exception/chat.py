from fastapi import status

from application.exception.base import BaseAPIException


class ChatBadRequest(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    message = "Пользователь пытается создать чат с самим собой"


class ChatBadRequestForbidden(BaseAPIException):
    status_code = status.HTTP_403_FORBIDDEN
    message = "Пользователь не состоит в данном чате"