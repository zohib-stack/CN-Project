from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton, 
                             QLineEdit, QLabel, QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from core.chat.chat_client import ChatClient
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ChatWidget(QWidget):
    def __init__(self, auto_username=None):
        super().__init__()
        self.chat_client = None
        self.is_connected = False
        self.auto_username = auto_username
        self.init_ui()
        
        # Auto-connect if username provided
        if auto_username:
            QTimer.singleShot(500, self.auto_connect)
    
    def init_ui(self):
        """Initialize chat UI"""
        layout = QVBoxLayout()
        
        # Connection controls
        conn_layout = QHBoxLayout()
        
        self.host_input = QLineEdit("localhost")
        self.host_input.setPlaceholderText("Host")
        self.host_input.setMaximumWidth(120)
        
        self.port_input = QLineEdit("9999")  # Changed from 5000
        self.port_input.setPlaceholderText("Port")
        self.port_input.setMaximumWidth(80)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setMaximumWidth(150)
        
        self.connect_btn = QPushButton("🔗 Connect")
        self.connect_btn.clicked.connect(self.connect_to_server)
        self.connect_btn.setMaximumWidth(120)
        
        conn_layout.addWidget(QLabel("Host:"))
        conn_layout.addWidget(self.host_input)
        conn_layout.addWidget(QLabel("Port:"))
        conn_layout.addWidget(self.port_input)
        conn_layout.addWidget(QLabel("Username:"))
        conn_layout.addWidget(self.username_input)
        conn_layout.addWidget(self.connect_btn)
        conn_layout.addStretch()
        
        layout.addLayout(conn_layout)
        
        # Status label
        self.status_label = QLabel("Status: ⚫ Disconnected")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        layout.addWidget(self.status_label)
        
        # Main chat area with users list
        chat_layout = QHBoxLayout()
        
        # Messages display
        messages_layout = QVBoxLayout()
        messages_layout.addWidget(QLabel("💬 Messages:"))
        
        self.message_display = QTextEdit()
        self.message_display.setReadOnly(True)
        self.message_display.setFont(QFont("Courier", 10))
        messages_layout.addWidget(self.message_display)
        
        # Message input
        input_layout = QHBoxLayout()
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Type a message...")
        self.message_input.returnPressed.connect(self.send_message)
        
        self.send_btn = QPushButton("📤 Send")
        self.send_btn.clicked.connect(self.send_message)
        self.send_btn.setEnabled(False)
        self.send_btn.setMaximumWidth(100)
        
        input_layout.addWidget(self.message_input)
        input_layout.addWidget(self.send_btn)
        messages_layout.addLayout(input_layout)
        
        chat_layout.addLayout(messages_layout, 3)
        
        # Users list sidebar
        users_layout = QVBoxLayout()
        users_layout.addWidget(QLabel("👥 Online Users:"))
        
        self.users_list = QListWidget()
        users_layout.addWidget(self.users_list)
        
        chat_layout.addLayout(users_layout, 1)
        
        layout.addLayout(chat_layout)
        
        self.setLayout(layout)
    
    def auto_connect(self):
        """Auto-connect with provided username"""
        if self.auto_username:
            self.username_input.setText(self.auto_username)
            self.connect_to_server()
    
    def connect_to_server(self):
        """Connect to chat server"""
        if not self.is_connected:
            host = self.host_input.text().strip()
            try:
                port = int(self.port_input.text().strip())
            except ValueError:
                self.add_message("⚠️ Invalid port number")
                return
            
            username = self.username_input.text().strip()
            
            if not username:
                self.add_message("⚠️ Please enter a username")
                return
            
            try:
                self.chat_client = ChatClient(host, port, username, self.on_message_received)
                self.chat_client.start()
                self.is_connected = True
                self.connect_btn.setText("🔌 Disconnect")
                self.send_btn.setEnabled(True)
                self.username_input.setEnabled(False)
                self.host_input.setEnabled(False)
                self.port_input.setEnabled(False)
                self.status_label.setText(f"Status: 🟢 Connected as {username}")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
                self.add_message(f"✅ Connected to server as {username}")
                logger.info(f"Connected to {host}:{port} as {username}")
            except Exception as e:
                self.add_message(f"❌ Connection failed: {str(e)}")
                self.status_label.setText(f"Status: 🔴 Connection failed")
                self.status_label.setStyleSheet("color: red; font-weight: bold;")
                logger.error(f"Connection error: {str(e)}")
        else:
            self.disconnect_from_server()
    
    def disconnect_from_server(self):
        """Disconnect from chat server"""
        if self.chat_client:
            self.chat_client.disconnect()
            self.is_connected = False
            self.connect_btn.setText("🔗 Connect")
            self.send_btn.setEnabled(False)
            self.username_input.setEnabled(True)
            self.host_input.setEnabled(True)
            self.port_input.setEnabled(True)
            self.status_label.setText("Status: ⚫ Disconnected")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            self.add_message("✅ Disconnected from server")
            self.users_list.clear()
    
    def send_message(self):
        """Send message to server"""
        message = self.message_input.text().strip()
        if message and self.chat_client and self.is_connected:
            self.chat_client.send_message(message)
            self.message_input.clear()
    
    def on_message_received(self, message):
        """Callback when message is received"""
        self.add_message(message)
        self.update_users_list(message)
    
    def add_message(self, message):
        """Add message to display"""
        self.message_display.append(message)
        self.message_display.verticalScrollBar().setValue(
            self.message_display.verticalScrollBar().maximum()
        )
    
    def update_users_list(self, message):
        """Update online users list based on join/leave messages"""
        if "✅" in message and "joined" in message:
            username = message.split("✅")[1].split("joined")[0].strip()
            if not self.user_exists_in_list(username):
                self.users_list.addItem(f"🟢 {username}")
        
        elif "❌" in message and "left" in message:
            username = message.split("❌")[1].split("left")[0].strip()
            for i in range(self.users_list.count()):
                if username in self.users_list.item(i).text():
                    self.users_list.takeItem(i)
                    break
    
    def user_exists_in_list(self, username):
        """Check if user already in list"""
        for i in range(self.users_list.count()):
            if username in self.users_list.item(i).text():
                return True
        return False