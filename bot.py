from nio import *
import asyncio
import random
from getpass import getpass

from constants import *
import functions


class YLBotClient(AsyncClient):
    def __init__(self, homesserver, user):
        super().__init__(homesserver, user)
        self.memory = functions.MarkovMemory("memory.db") 
        
    async def on_invite(self, room, event):
        if event.membership == "invite" and event.state_key == self.user_id:
            await self.join(room.room_id)

    async def on_message(self, room, event):
        if event.sender == self.user_id:
            return
        self.memory.learn(room.room_id, event.body)
        if random.random() <= REPLY_PROBABILITY:
            response = self.memory.generation(room.room_id)
            await self.room_send(room.room_id, "m.room.message", {"msgtype": "m.text", "body": response})
        
        

async def main():
    client = YLBotClient(HOMESERVER, BOT_USER)
    resp = await client.login(getpass("Пароль бота: "))
    if not isinstance(resp, LoginResponse):
        print("Не вошёл:", resp)
        return
    await client.sync(timeout=30000, full_state=True)   # прочитать старое до подписки
    client.add_event_callback(client.on_invite, InviteMemberEvent)
    client.add_event_callback(client.on_message, RoomMessageText)
    await client.sync_forever(timeout=30000)


asyncio.run(main())