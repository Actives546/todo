import sys
from PyQt6.QtWidgets import QApplication

from main_window import MainWindow
from themes import ThemeManager


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    from storage import TodoStorage
    storage = TodoStorage()
    settings = storage.load_settings()
    theme = settings.get("theme", "light")
    
    ThemeManager.apply_theme(app, theme)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
