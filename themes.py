from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtCore import Qt


class ThemeManager:
    LIGHT_THEME = "light"
    DARK_THEME = "dark"
    
    @staticmethod
    def apply_light_theme(app: QApplication):
        palette = QPalette()
        
        palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Base, QColor(250, 250, 250))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(245, 245, 245))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 220))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.Text, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(66, 133, 244))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(150, 150, 150))
        
        app.setPalette(palette)
        app.setStyle("Fusion")
    
    @staticmethod
    def apply_dark_theme(app: QApplication):
        palette = QPalette()
        
        palette.setColor(QPalette.ColorRole.Window, QColor(32, 32, 32))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Base, QColor(24, 24, 24))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(40, 40, 40))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(50, 50, 50))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 100, 100))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(66, 133, 244))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, QColor(35, 35, 35))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(120, 120, 120))
        
        app.setPalette(palette)
        app.setStyle("Fusion")
    
    @staticmethod
    def apply_theme(app: QApplication, theme_name: str):
        if theme_name == ThemeManager.DARK_THEME:
            ThemeManager.apply_dark_theme(app)
        else:
            ThemeManager.apply_light_theme(app)
    
    @staticmethod
    def get_priority_color(priority: str, is_dark: bool = False) -> str:
        if priority == "高":
            return "#E74C3C" if is_dark else "#C0392B"
        elif priority == "中":
            return "#F39C12" if is_dark else "#E67E22"
        else:
            return "#27AE60" if is_dark else "#229954"
    
    @staticmethod
    def get_category_color(category: str, is_dark: bool = False) -> str:
        colors = {
            "工作": {"light": "#3498DB", "dark": "#2980B9"},
            "生活": {"light": "#E91E63", "dark": "#C2185B"},
            "学习": {"light": "#9C27B0", "dark": "#7B1FA2"},
            "其他": {"light": "#607D8B", "dark": "#455A64"}
        }
        
        theme = "dark" if is_dark else "light"
        return colors.get(category, {}).get(theme, "#607D8B" if is_dark else "#78909C")
