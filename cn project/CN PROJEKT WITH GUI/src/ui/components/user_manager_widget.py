import subprocess
import os
import threading
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit,
                             QLabel, QTableWidget, QTableWidgetItem, QMessageBox, QSpinBox, QInputDialog)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QColor

from utils.logger import setup_logger

logger = setup_logger(__name__)

class UserManagerWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.active_users = {}  # {username: process}
        self.init_ui()
    
    def init_ui(self):
        """Initialize User Manager UI"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("👥 Multi-User Chat Manager")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Create single user section
        single_layout = QHBoxLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username for new user")
        
        self.create_btn = QPushButton("➕ Create & Launch User")
        self.create_btn.clicked.connect(self.create_user)
        self.create_btn.setMinimumHeight(40)
        
        single_layout.addWidget(QLabel("Username:"))
        single_layout.addWidget(self.username_input)
        single_layout.addWidget(self.create_btn)
        
        layout.addLayout(single_layout)
        
        # Batch create section
        batch_layout = QHBoxLayout()
        
        self.batch_count = QSpinBox()
        self.batch_count.setMinimum(1)
        self.batch_count.setMaximum(10)
        self.batch_count.setValue(3)
        self.batch_count.setMinimumHeight(35)
        
        self.batch_btn = QPushButton("🚀 Create Multiple Users")
        self.batch_btn.clicked.connect(self.create_multiple_users)
        self.batch_btn.setMinimumHeight(40)
        
        batch_layout.addWidget(QLabel("Number of users:"))
        batch_layout.addWidget(self.batch_count)
        batch_layout.addWidget(self.batch_btn)
        batch_layout.addStretch()
        
        layout.addLayout(batch_layout)
        
        # Active users table
        layout.addWidget(QLabel("🟢 Active Users:"))
        
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(["Username", "Status", "PID", "Action"])
        self.users_table.setColumnWidth(0, 150)
        self.users_table.setColumnWidth(1, 100)
        self.users_table.setColumnWidth(2, 100)
        self.users_table.setColumnWidth(3, 150)
        
        layout.addWidget(self.users_table)
        
        # Control buttons
        control_layout = QHBoxLayout()
        
        self.stop_all_btn = QPushButton("⏹️ Stop All Users")
        self.stop_all_btn.clicked.connect(self.stop_all_users)
        self.stop_all_btn.setStyleSheet("background-color: #d32f2f;")
        self.stop_all_btn.setMinimumHeight(35)
        
        self.refresh_btn = QPushButton("🔄 Refresh Status")
        self.refresh_btn.clicked.connect(self.refresh_users_status)
        self.refresh_btn.setMinimumHeight(35)
        
        control_layout.addWidget(self.refresh_btn)
        control_layout.addWidget(self.stop_all_btn)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
        # Info label
        self.info_label = QLabel("Ready to create users")
        self.info_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        layout.addWidget(self.info_label)
        
        self.setLayout(layout)
    
    def create_user(self):
        """Create and launch a single user with custom name"""
        username = self.username_input.text().strip()
        
        if not username:
            QMessageBox.warning(self, "Error", "Please enter a username")
            return
        
        if username in self.active_users:
            QMessageBox.warning(self, "Error", f"User '{username}' already active")
            return
        
        try:
            self.launch_user_terminal(username)
            self.add_user_to_table(username)
            self.username_input.clear()
            self.info_label.setText(f"✅ User '{username}' created and launched")
            logger.info(f"User created: {username}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create user: {str(e)}")
            logger.error(f"Create user error: {str(e)}")
    
    def create_multiple_users(self):
        """Create multiple users - ask for name for each one"""
        count = self.batch_count.value()
        
        thread = threading.Thread(target=self._create_multiple_users_thread, args=(count,), daemon=True)
        thread.start()
    
    def _create_multiple_users_thread(self, count):
        """Thread to create multiple users with individual names"""
        created_count = 0
        
        for i in range(count):
            # Ask for username for each user
            username, ok = QInputDialog.getText(
                self, 
                f"Create User {i+1}/{count}", 
                f"Enter username for user {i+1}:"
            )
            
            if not ok or not username.strip():
                self.info_label.setText(f"❌ Cancelled at user {i+1}")
                continue
            
            username = username.strip()
            
            if username in self.active_users:
                QMessageBox.warning(self, "Error", f"User '{username}' already active")
                continue
            
            try:
                self.launch_user_terminal(username)
                self.add_user_to_table(username)
                created_count += 1
                logger.info(f"Created user: {username}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create '{username}': {str(e)}")
                logger.error(f"Failed to create {username}: {str(e)}")
            
            threading.Event().wait(0.5)  # Delay between launches
        
        self.info_label.setText(f"✅ Created {created_count} user(s) successfully")
    
    def launch_user_terminal(self, username):
        """Launch a user in a new terminal"""
        project_path = "C:\\Users\\786 COMPUTERS\\Desktop\\cn project\\CN PROJEKT WITH GUI"
        
        # Launch in new terminal with username as argument
        if os.name == 'nt':  # Windows
            process = subprocess.Popen(
                f'start cmd /k "cd /d {project_path} && python src/main.py {username}"',
                shell=True
            )
        else:  # Linux/Mac
            process = subprocess.Popen(
                f'cd {project_path} && python src/main.py {username}',
                shell=True
            )
        
        self.active_users[username] = process
        logger.info(f"Launched terminal for {username}, PID: {process.pid}")
    
    def add_user_to_table(self, username):
        """Add user to the table"""
        row = self.users_table.rowCount()
        self.users_table.insertRow(row)
        
        # Username
        username_item = QTableWidgetItem(username)
        username_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.users_table.setItem(row, 0, username_item)
        
        # Status
        status_item = QTableWidgetItem("🟢 Running")
        status_item.setForeground(QColor("green"))
        self.users_table.setItem(row, 1, status_item)
        
        # PID
        pid = self.active_users[username].pid
        pid_item = QTableWidgetItem(str(pid))
        self.users_table.setItem(row, 2, pid_item)
        
        # Action button
        stop_btn = QPushButton("🛑 Stop")
        stop_btn.clicked.connect(lambda: self.stop_user(username, row))
        self.users_table.setCellWidget(row, 3, stop_btn)
    
    def stop_user(self, username, row):
        """Stop a specific user"""
        try:
            if username in self.active_users:
                process = self.active_users[username]
                process.terminate()
                del self.active_users[username]
                
                # Update table
                self.users_table.removeRow(row)
                self.info_label.setText(f"✅ User '{username}' stopped")
                logger.info(f"User stopped: {username}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to stop user: {str(e)}")
    
    def stop_all_users(self):
        """Stop all active users"""
        reply = QMessageBox.question(self, "Confirm", "Stop all active users?")
        
        if reply == QMessageBox.StandardButton.Yes:
            for username in list(self.active_users.keys()):
                try:
                    process = self.active_users[username]
                    process.terminate()
                    logger.info(f"Terminated user: {username}")
                except:
                    pass
            
            self.active_users.clear()
            self.users_table.setRowCount(0)
            self.info_label.setText("✅ All users stopped")
    
    def refresh_users_status(self):
        """Refresh status of all users"""
        dead_users = []
        
        for username, process in list(self.active_users.items()):
            if process.poll() is not None:  # Process dead
                dead_users.append(username)
        
        # Remove dead users from table
        for username in dead_users:
            for row in range(self.users_table.rowCount()):
                if self.users_table.item(row, 0).text() == username:
                    self.users_table.removeRow(row)
                    break
            del self.active_users[username]
        
        if dead_users:
            self.info_label.setText(f"⚠️ {len(dead_users)} user(s) stopped")
        else:
            self.info_label.setText(f"✅ All {len(self.active_users)} users running")