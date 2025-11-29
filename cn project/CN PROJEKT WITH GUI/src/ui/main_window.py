from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QTabWidget, QStatusBar, QMenuBar, QMenu
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QAction

from .components.chat_widget import ChatWidget
from .components.ftp_widget import FTPWidget
from .components.user_manager_widget import UserManagerWidget
from .styles import apply_stylesheet
from config.settings import APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MainWindow(QMainWindow):
    def __init__(self, auto_username=None):
        super().__init__()
        self.chat_widget = None
        self.ftp_widget = None
        self.user_manager_widget = None
        self.auto_username = auto_username
        self.init_ui()
        logger.info("Main window initialized")
    
    def init_ui(self):
        """Initialize UI components"""
        self.setWindowTitle(APP_TITLE)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Apply styling
        apply_stylesheet(self)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        self.tabs = QTabWidget()
        
        # Initialize widgets
        if self.auto_username:
            # If auto_username, start with chat tab and hide user manager
            self.chat_widget = ChatWidget(auto_username=self.auto_username)
            self.ftp_widget = FTPWidget()
            
            self.tabs.addTab(self.chat_widget, "💬 Chat Portal")
            self.tabs.addTab(self.ftp_widget, "📁 FTP Manager")
        else:
            # Normal mode with user manager
            self.user_manager_widget = UserManagerWidget()
            self.chat_widget = ChatWidget()
            self.ftp_widget = FTPWidget()
            
            self.tabs.addTab(self.user_manager_widget, "👥 User Manager")
            self.tabs.addTab(self.chat_widget, "💬 Chat Portal")
            self.tabs.addTab(self.ftp_widget, "📁 FTP Manager")
        
        layout.addWidget(self.tabs)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Create menu bar
        self.create_menu_bar()
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        exit_action = QAction("&Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def show_about(self):
        """Show about dialog"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self, "About", "Chat Portal with FTP\nVersion 1.0\n\nFeatures:\n- Multi-user chat\n- FTP file management\n- User management")