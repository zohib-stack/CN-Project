import socket
import threading
import time
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ChatServer:
    def __init__(self, host="0.0.0.0", port=9999):
        self.host = host
        self.port = port
        self.socket = None
        self.clients = {}  # {socket: {'username': str, 'thread': Thread}}
        self.running = False
        self.lock = threading.Lock()
    
    def start(self):
        """Start chat server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(10)
            self.running = True
            logger.info(f"Chat server started on {self.host}:{self.port}")
            print(f"✅ Chat server listening on {self.host}:{self.port}")
            
            thread = threading.Thread(target=self.accept_connections, daemon=True)
            thread.start()
        except Exception as e:
            logger.error(f"Server start error: {str(e)}")
            print(f"❌ Server start error: {str(e)}")
    
    def accept_connections(self):
        """Accept incoming connections"""
        while self.running:
            try:
                client, addr = self.socket.accept()
                client.settimeout(5)
                logger.info(f"Client connected: {addr}")
                
                # Get username
                try:
                    username = client.recv(1024).decode('utf-8').strip()
                except:
                    client.close()
                    continue
                
                if not username:
                    client.close()
                    continue
                
                with self.lock:
                    self.clients[client] = {'username': username, 'addr': addr}
                
                logger.info(f"User registered: {username}")
                
                # Notify all clients about join
                self.broadcast(f"✅ {username} joined the chat", sender=client)
                
                # Handle client in separate thread
                thread = threading.Thread(target=self.handle_client, args=(client, username), daemon=True)
                thread.start()
            except Exception as e:
                logger.error(f"Accept error: {str(e)}")
    
    def handle_client(self, client, username):
        """Handle individual client messages"""
        try:
            while self.running:
                try:
                    message = client.recv(1024).decode('utf-8').strip()
                    if message:
                        formatted_msg = f"{username}: {message}"
                        logger.info(formatted_msg)
                        self.broadcast(formatted_msg, sender=None)
                    else:
                        break
                except socket.timeout:
                    continue
                except:
                    break
        except Exception as e:
            logger.error(f"Client error for {username}: {str(e)}")
        finally:
            # Client disconnected
            with self.lock:
                if client in self.clients:
                    del self.clients[client]
            
            self.broadcast(f"❌ {username} left the chat", sender=None)
            logger.info(f"User disconnected: {username}")
            try:
                client.close()
            except:
                pass
    
    def broadcast(self, message, sender=None):
        """Send message to all connected clients"""
        with self.lock:
            clients_list = list(self.clients.keys())
        
        for client in clients_list:
            if sender is None or client != sender:
                try:
                    client.send(message.encode('utf-8'))
                except Exception as e:
                    logger.error(f"Broadcast error: {str(e)}")
    
    def get_online_users(self):
        """Get list of online users"""
        with self.lock:
            return [info['username'] for info in self.clients.values()]
    
    def stop(self):
        """Stop chat server"""
        self.running = False
        with self.lock:
            for client in list(self.clients.keys()):
                try:
                    client.close()
                except:
                    pass
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        logger.info("Chat server stopped")