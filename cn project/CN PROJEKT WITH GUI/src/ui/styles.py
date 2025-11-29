def apply_stylesheet(app):
    """Apply application stylesheet"""
    stylesheet = """
    QMainWindow {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    
    QTabWidget::pane {
        border: 1px solid #3d3d3d;
    }
    
    QTabBar::tab {
        background-color: #2d2d2d;
        color: #ffffff;
        padding: 8px;
        margin: 2px;
        border-radius: 4px;
    }
    
    QTabBar::tab:selected {
        background-color: #0d47a1;
    }
    
    QPushButton {
        background-color: #0d47a1;
        color: white;
        border: none;
        padding: 8px;
        border-radius: 4px;
        font-weight: bold;
    }
    
    QPushButton:hover {
        background-color: #1565c0;
    }
    
    QPushButton:pressed {
        background-color: #0c3aa0;
    }
    
    QLineEdit, QTextEdit {
        background-color: #2d2d2d;
        color: #ffffff;
        border: 1px solid #3d3d3d;
        padding: 5px;
        border-radius: 4px;
    }
    
    QLabel {
        color: #ffffff;
    }
    """
    app.setStyleSheet(stylesheet)