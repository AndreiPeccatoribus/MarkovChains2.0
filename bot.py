from nio import *
import asyncio
import random
from getpass import getpass
import json, os

from constants import *
import functions

def save_credentials(path, client):
    data = {"user_id": client.user_id, "device_id": client.device_id,
            "access_token": client.access_token}
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)

class YLBotClient(AsyncClient):
    def __init__(self, homeserver, user):
        super().__init__(homeserver, user)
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
    creds = os.path.join(DATA_DIR, "credentials.json")
    if os.path.exists(creds):
        with open(creds) as f:
            c = json.load(f)
        client.restore_login(c["user_id"], c["device_id"], c["access_token"])
    else:
        pass_file = os.environ.get("PASSWORD_FILE")
        password = open(pass_file).read().strip() if pass_file else getpass("Пароль бота: ")
        resp = await client.login(password, device_name="markovbot")
        if not isinstance(resp, LoginResponse):
            print("Не вошёл:", resp)
            return
        save_credentials(creds, client)
    await client.sync(timeout=30000, full_state=True)   # прочитать старое до подписки
    client.add_event_callback(client.on_invite, InviteMemberEvent)
    client.add_event_callback(client.on_message, RoomMessageText)
    await client.sync_forever(timeout=30000)


asyncio.run(main())