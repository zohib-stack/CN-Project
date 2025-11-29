import sys
import os
import time
import threading

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.chat.chat_server import ChatServer
from src.main import Application

def start_server():
    """Start chat server in background"""
    server = ChatServer()
    server.start()
    print("✅ Chat server started on localhost:5000")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.stop()
        print("❌ Chat server stopped")

# Start server in background thread
server_thread = threading.Thread(target=start_server, daemon=True)
server_thread.start()

time.sleep(2)

# Start GUI
print("🚀 Launching GUI...")
app = Application()
app.run()