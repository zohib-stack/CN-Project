import sys
import threading
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QPushButton, QStatusBar
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QIcon

from config.settings import APP_TITLE, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT
from ui.main_window import MainWindow
from utils.logger import setup_logger

logger = setup_logger(__name__)

class Application:
    """Master Application Controller"""
    
    def __init__(self, auto_username=None):
        self.app = QApplication(sys.argv)
        self.main_window = None
        self.auto_username = auto_username
        logger.info(f"Initializing {APP_TITLE} v{APP_VERSION}")
    
    def run(self):
        """Start the application"""
        try:
            self.main_window = MainWindow(auto_username=self.auto_username)
            self.main_window.show()
            logger.info("Application started successfully")
            sys.exit(self.app.exec())
        except Exception as e:
            logger.error(f"Application error: {str(e)}")
            sys.exit(1)

def main(auto_username=None):
    application = Application(auto_username=auto_username)
    application.run()

if __name__ == "__main__":
    import sys
    auto_username = sys.argv[1] if len(sys.argv) > 1 else None
    main(auto_username)