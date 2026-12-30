import os
import uuid

INSTANCE_ID = os.getenv("INSTANCE_ID", uuid.uuid4())
INSTANCE_CHANNELS = os.getenv("CHANNELS", "QGIS,Geotribu").split(",")

MAX_STORED_MESSAGES = int(os.getenv("MAX_STORED_MESSAGES", 5))

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}"

# Host / Origin headers accepted by the MCP endpoint (comma-separated, ":*" suffix = any port)
MCP_ALLOWED_HOSTS = []
for host in os.getenv("MCP_ALLOWED_HOSTS", "localhost:*,127.0.0.1:*").split(","):
    if host.strip():
        MCP_ALLOWED_HOSTS.append(host.strip())

MCP_ALLOWED_ORIGINS = []
for origin in os.getenv(
    "MCP_ALLOWED_ORIGINS", "http://localhost:*,http://127.0.0.1:*"
).split(","):
    if origin.strip():
        MCP_ALLOWED_ORIGINS.append(origin.strip())

MATRIX_CHAT_ENABLED = os.getenv("MATRIX_CHAT_ENABLED", "false").lower() in (
    "true",
    "1",
    "yes",
)

MATRIX_PING_MESSAGE_PREFIX = os.getenv("MATRIX_PING_MESSAGE_PREFIX", "@matrixping")
MATRIX_PING_HOMESERVER = os.getenv("MATRIX_PING_HOMESERVER", "")
MATRIX_PING_ROOMID = os.getenv("MATRIX_PING_ROOMID", "")
MATRIX_PING_TOKEN = os.getenv("MATRIX_PING_TOKEN", "")
