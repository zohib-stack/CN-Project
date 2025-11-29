import os
import shutil
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, 
                             QLabel, QFileDialog, QTreeWidget, QTreeWidgetItem, QMessageBox,
                             QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QIcon

from core.ftp.ftp_server import FTPServer
from config.database import Database
from utils.logger import setup_logger

logger = setup_logger(__name__)

class FTPWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.ftp_server = None
        self.is_running = False
        self.ftp_dir = os.path.join(os.path.dirname(__file__), "../../../data/ftp_files")
        self.db = Database()
        os.makedirs(self.ftp_dir, exist_ok=True)
        self.init_ui()
    
    def init_ui(self):
        """Initialize FTP UI"""
        layout = QVBoxLayout()
        
        # Server controls
        server_layout = QHBoxLayout()
        
        self.port_input = QLineEdit("21")
        self.port_input.setPlaceholderText("FTP Port")
        self.port_input.setMaximumWidth(100)
        
        self.start_btn = QPushButton("▶️ Start FTP Server")
        self.start_btn.clicked.connect(self.start_ftp_server)
        
        self.stop_btn = QPushButton("⏹️ Stop FTP Server")
        self.stop_btn.clicked.connect(self.stop_ftp_server)
        self.stop_btn.setEnabled(False)
        
        server_layout.addWidget(QLabel("Port:"))
        server_layout.addWidget(self.port_input)
        server_layout.addWidget(self.start_btn)
        server_layout.addWidget(self.stop_btn)
        
        layout.addLayout(server_layout)
        
        # Status display
        self.status_label = QLabel("Status: ⚫ Stopped")
        self.status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        layout.addWidget(self.status_label)
        
        # Files section
        layout.addWidget(QLabel("📁 FTP Files:"))
        
        self.files_tree = QTreeWidget()
        self.files_tree.setHeaderLabels(["Filename", "Size"])
        layout.addWidget(self.files_tree)
        
        # File controls
        file_layout = QHBoxLayout()
        
        self.upload_btn = QPushButton("📤 Upload File")
        self.upload_btn.clicked.connect(self.upload_file)
        
        self.download_btn = QPushButton("📥 Download File")
        self.download_btn.clicked.connect(self.download_file)
        
        self.delete_btn = QPushButton("🗑️ Delete File")
        self.delete_btn.clicked.connect(self.delete_file)
        
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.clicked.connect(self.refresh_files)
        
        file_layout.addWidget(self.upload_btn)
        file_layout.addWidget(self.download_btn)
        file_layout.addWidget(self.delete_btn)
        file_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(file_layout)
        
        # User management
        layout.addWidget(QLabel("👥 User Management:"))
        
        user_layout = QHBoxLayout()
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.add_user_btn = QPushButton("➕ Add User")
        self.add_user_btn.clicked.connect(self.add_ftp_user)
        
        user_layout.addWidget(self.username_input)
        user_layout.addWidget(self.password_input)
        user_layout.addWidget(self.add_user_btn)
        
        layout.addLayout(user_layout)
        
        # Users list
        layout.addWidget(QLabel("Registered Users:"))
        self.users_list = QListWidget()
        layout.addWidget(self.users_list)
        
        self.refresh_users_btn = QPushButton("🔄 Refresh Users")
        self.refresh_users_btn.clicked.connect(self.refresh_users_list)
        layout.addWidget(self.refresh_users_btn)
        
        self.setLayout(layout)
        self.refresh_files()
    
    def start_ftp_server(self):
        """Start FTP server"""
        try:
            port = int(self.port_input.text())
            self.ftp_server = FTPServer(port=port, ftp_dir=self.ftp_dir)
            self.ftp_server.start()
            self.is_running = True
            self.status_label.setText("Status: 🟢 Running")
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.port_input.setEnabled(False)
            logger.info(f"FTP server started on port {port}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start FTP server: {str(e)}")
            logger.error(f"FTP server error: {str(e)}")
    
    def stop_ftp_server(self):
        """Stop FTP server"""
        if self.ftp_server:
            self.ftp_server.stop()
            self.is_running = False
            self.status_label.setText("Status: ⚫ Stopped")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.port_input.setEnabled(True)
            logger.info("FTP server stopped")
    
    def upload_file(self):
        """Upload file to FTP directory"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File to Upload")
        if file_path:
            try:
                os.makedirs(self.ftp_dir, exist_ok=True)
                dest = os.path.join(self.ftp_dir, os.path.basename(file_path))
                shutil.copy(file_path, dest)
                self.refresh_files()
                QMessageBox.information(self, "Success", f"File uploaded: {os.path.basename(file_path)}")
                logger.info(f"File uploaded: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Upload failed: {str(e)}")
    
    def download_file(self):
        """Download selected file"""
        selected = self.files_tree.currentItem()
        if not selected:
            QMessageBox.warning(self, "Error", "Please select a file")
            return
        
        filename = selected.text(0)
        save_path, _ = QFileDialog.getSaveFileName(self, "Save File As", filename)
        
        if save_path:
            try:
                src = os.path.join(self.ftp_dir, filename)
                shutil.copy(src, save_path)
                QMessageBox.information(self, "Success", f"File downloaded to {save_path}")
                logger.info(f"File downloaded: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Download failed: {str(e)}")
    
    def delete_file(self):
        """Delete selected file"""
        selected = self.files_tree.currentItem()
        if not selected:
            QMessageBox.warning(self, "Error", "Please select a file")
            return
        
        filename = selected.text(0)
        reply = QMessageBox.question(self, "Confirm", f"Delete {filename}?")
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                file_path = os.path.join(self.ftp_dir, filename)
                os.remove(file_path)
                self.refresh_files()
                logger.info(f"File deleted: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Delete failed: {str(e)}")
    
    def refresh_files(self):
        """Refresh file list"""
        self.files_tree.clear()
        os.makedirs(self.ftp_dir, exist_ok=True)
        if os.path.exists(self.ftp_dir):
            for file in os.listdir(self.ftp_dir):
                file_path = os.path.join(self.ftp_dir, file)
                if os.path.isfile(file_path):
                    size = os.path.getsize(file_path)
                    QTreeWidgetItem(self.files_tree, [file, f"{size} bytes"])
    
    def add_ftp_user(self):
        """Add FTP user to database"""
        username = self.username_input.text()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
        
        try:
            success = self.db.add_user(username, password)
            if success:
                QMessageBox.information(self, "Success", f"User {username} added successfully")
                self.username_input.clear()
                self.password_input.clear()
                self.refresh_users_list()
                logger.info(f"FTP user added: {username}")
            else:
                QMessageBox.warning(self, "Error", f"User {username} already exists")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add user: {str(e)}")
    
    def refresh_users_list(self):
        """Refresh users list display"""
        self.users_list.clear()
        users = self.db.get_all_users()
        for username, created_at in users:
            item = QListWidgetItem(f"👤 {username} (Added: {created_at})")
            self.users_list.addItem(item)