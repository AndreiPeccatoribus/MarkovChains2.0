import json, os

SEPARATOR = "s3p4r4t0r"
STRING_OPENING = "сt4рt"
STRING_ENDING = "3nD"
END_SYMBOLS = ["!", "?", ".", "...", "\n"]

BOT_USER = "@markovbot:pi5manager.tailaf283a.ts.net"
REPLY_PROBABILITY = 1.0
DATA_DIR = os.environ.get("DATA_DIR", ".")
HOMESERVER = os.environ.get("HOMESERVER", HOMESERVER)   # в Docker адрес подменяется
