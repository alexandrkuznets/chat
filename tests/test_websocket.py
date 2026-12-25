import asyncio
import json
import websockets


URL = "ws://127.0.0.1:3535/api/chats/2/ws/"

TOKEN_1 = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJBIiwiZXhwIjoxNzk4MjI3NzcwfQ.yY2VHKwjXxy8jK2WZ937EKwlIWkiDFAbhWVFFuZEuwg"
TOKEN_2 = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJCIiwiZXhwIjoxNzk4MjI3ODQxfQ.IVuyZ0rRB_EF7S0WdwW5OtVH0zN9wAbyUNgD504f0ec"


async def main():

    headers_1 = {"Authorization": f"Bearer {TOKEN_1}"}
    headers_2 = {"Authorization": f"Bearer {TOKEN_2}"}

    async with (
        websockets.connect(URL, additional_headers=headers_1) as ws1,
        websockets.connect(URL, additional_headers=headers_2) as ws2
    ):
        print("Оба пользователя подключились")

        await ws1.send(json.dumps({
            "text": "Привет! Проверяем WebSocket."
        }))

        message_1 = await asyncio.wait_for(ws1.recv(), timeout=5)
        message_2 = await asyncio.wait_for(ws2.recv(), timeout=5)

        print("Первый пользователь получил:", message_1)
        print("Второй пользователь получил:", message_2)


asyncio.run(main())