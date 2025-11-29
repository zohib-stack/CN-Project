import sys
sys.path.insert(0, '.')

from core.chat.chat_server import ChatServer
import time

server = ChatServer(port=9999)
server.start()

print("✅ Chat server running on localhost:9999")
print("Press Ctrl+C to stop")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    server.stop()
    print("\n❌ Server stopped")