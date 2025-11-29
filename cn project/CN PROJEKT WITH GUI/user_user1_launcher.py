
import sys
sys.path.insert(0, 'C:\Users\786 COMPUTERS\Desktop\cn project\CN PROJEKT WITH GUI')

from src.main import Application
from src.ui.main_window import MainWindow

# Override username in the GUI
app = Application()
main_window = app.main_window if hasattr(app, 'main_window') else MainWindow()

# Auto-fill username
if hasattr(main_window, 'tabs'):
    chat_widget = main_window.tabs.widget(0)
    if chat_widget and hasattr(chat_widget, 'username_input'):
        chat_widget.username_input.setText('user1')

main_window.setWindowTitle(f'Chat Portal - {username}')
main_window.show()

import sys
sys.exit(app.app.exec())
