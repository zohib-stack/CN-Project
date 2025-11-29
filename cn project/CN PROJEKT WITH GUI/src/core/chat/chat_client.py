import socket
import threading
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ChatClient:
    def __init__(self, host, port, username, message_callback=None):
        self.host = host
        self.port = port
        self.username = username
        self.socket = None
        self.connected = False
        self.message_callback = message_callback
        self.receive_thread = None
    
    def start(self):
        """Connect to chat server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.host, self.port))
            
            # Send username to server
            self.socket.send(self.username.encode('utf-8'))
            self.connected = True
            
            logger.info(f"Connected to {self.host}:{self.port} as {self.username}")
            
            # Start receiving messages in background
            self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            self.receive_thread.start()
        except Exception as e:
            logger.error(f"Connection error: {str(e)}")
            self.connected = False
            raise
    
    def send_message(self, message):
        """Send message to server"""
        try:
            if self.connected and self.socket:
                self.socket.send(message.encode('utf-8'))
                logger.info(f"{self.username} sent: {message}")
        except Exception as e:
            logger.error(f"Send error: {str(e)}")
            self.connected = False
    
    def receive_messages(self):
        """Receive messages from server"""
        while self.connected:
            try:
                message = self.socket.recv(1024).decode('utf-8')
                if message:
                    logger.info(f"Received: {message}")
                    if self.message_callback:
                        self.message_callback(message)
                else:
                    break
            except socket.timeout:
                continue
            except Exception as e:
                logger.error(f"Receive error: {str(e)}")
                break
        
        self.connected = False
    
    def disconnect(self):
        """Disconnect from server"""
        try:
            self.connected = False
            if self.socket:
                self.socket.close()
            logger.info(f"{self.username} disconnected")
        except Exception as e:
            logger.error(f"Disconnect error: {str(e)}")