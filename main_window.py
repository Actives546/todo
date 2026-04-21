import json
from datetime import datetime, date, timedelta
from typing import Optional, List
from enum import Enum

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QLabel,
    QLineEdit, QTextEdit, QComboBox, QCheckBox, QDateEdit,
    QTimeEdit, QDialog, QDialogButtonBox, QFormLayout,
    QSplitter, QFrame, QMessageBox, QFileDialog, QMenu,
    QToolBar, QStatusBar, QGroupBox, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QSize, QPoint, pyqtSignal
from PyQt6.QtGui import QAction, QFont, QColor, QCursor

from models import TodoItem, Category, Priority
from storage import TodoStorage
from themes import ThemeManager


class FilterStatus(Enum):
    ALL = "全部"
    ACTIVE = "未完成"
    COMPLETED = "已完成"


class FilterDate(Enum):
    ALL = "全部"
    TODAY = "今天"
    TOMORROW = "明天"
    THIS_WEEK = "本周"
    OVERDUE = "已过期"


class TodoItemWidget(QWidget):
    deleted = pyqtSignal(str)
    edited = pyqtSignal(str)
    completed = pyqtSignal(str, bool)
    
    def __init__(self, todo: TodoItem, is_dark: bool = False, parent=None):
        super().__init__(parent)
        self.todo = todo
        self.is_dark = is_dark
        self._init_ui()
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)
        
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self.todo.is_completed)
        self.checkbox.stateChanged.connect(self._on_check_changed)
        layout.addWidget(self.checkbox)
        
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        
        title_row = QHBoxLayout()
        
        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setBold(True)
        if self.todo.is_completed:
            title_font.setStrikeOut(True)
        
        self.title_label = QLabel(self.todo.title)
        self.title_label.setFont(title_font)
        self.title_label.setWordWrap(True)
        title_row.addWidget(self.title_label)
        
        title_row.addStretch()
        
        status_text = "已完成" if self.todo.is_completed else "未完成"
        status_color = "#27AE60" if self.todo.is_completed else "#E67E22"
        self.status_label = QLabel(f"[{status_text}]")
        self.status_label.setStyleSheet(f"color: {status_color}; font-size: 10px; font-weight: bold;")
        title_row.addWidget(self.status_label)
        
        text_layout.addLayout(title_row)
        
        info_layout = QHBoxLayout()
        info_layout.setSpacing(12)
        
        category_color = ThemeManager.get_category_color(self.todo.category.value, self.is_dark)
        priority_color = ThemeManager.get_priority_color(self.todo.priority.value, self.is_dark)
        
        category_label = QLabel(self.todo.category.value)
        category_label.setStyleSheet(f"""
            background-color: {category_color};
            color: white;
            padding: 2px 10px;
            border-radius: 3px;
            font-size: 10px;
        """)
        info_layout.addWidget(category_label)
        
        priority_label = QLabel(f"优先级: {self.todo.priority.value}")
        priority_label.setStyleSheet(f"""
            background-color: {priority_color};
            color: white;
            padding: 2px 10px;
            border-radius: 3px;
            font-size: 10px;
        """)
        info_layout.addWidget(priority_label)
        
        if self.todo.due_date:
            due_str = self.todo.due_date.strftime("%Y-%m-%d")
            today = date.today()
            is_overdue = self.todo.due_date < today and not self.todo.is_completed
            is_today = self.todo.due_date == today and not self.todo.is_completed
            
            if is_overdue:
                due_bg = "#E74C3C"
                due_text = f"已过期: {due_str}"
            elif is_today:
                due_bg = "#F39C12"
                due_text = f"今天: {due_str}"
            else:
                due_bg = "#3498DB"
                due_text = f"截止: {due_str}"
            
            due_label = QLabel(due_text)
            due_label.setStyleSheet(f"""
                background-color: {due_bg};
                color: white;
                padding: 2px 10px;
                border-radius: 3px;
                font-size: 10px;
            """)
            info_layout.addWidget(due_label)
        
        info_layout.addStretch()
        text_layout.addLayout(info_layout)
        
        layout.addLayout(text_layout, stretch=1)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(6)
        
        self.edit_btn = QPushButton("编辑")
        self.edit_btn.setMinimumWidth(60)
        self.edit_btn.setToolTip("编辑待办")
        self.edit_btn.clicked.connect(lambda: self.edited.emit(self.todo.id))
        button_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setMinimumWidth(60)
        self.delete_btn.setToolTip("删除待办")
        self.delete_btn.clicked.connect(lambda: self.deleted.emit(self.todo.id))
        button_layout.addWidget(self.delete_btn)
        
        layout.addLayout(button_layout)
        
        self.setAutoFillBackground(True)
        self._update_background()
    
    def _on_check_changed(self, state):
        is_checked = state == Qt.CheckState.Checked.value
        self.completed.emit(self.todo.id, is_checked)
        
        title_font = self.title_label.font()
        title_font.setStrikeOut(is_checked)
        self.title_label.setFont(title_font)
        
        status_text = "已完成" if is_checked else "未完成"
        status_color = "#27AE60" if is_checked else "#E67E22"
        self.status_label.setText(f"[{status_text}]")
        self.status_label.setStyleSheet(f"color: {status_color}; font-size: 10px; font-weight: bold;")
        
        self.todo.is_completed = is_checked
        self._update_background()
    
    def _update_background(self):
        if self.todo.is_completed:
            bg_color = "#E8F5E9" if not self.is_dark else "#1B5E20"
        else:
            bg_color = "#FFFFFF" if not self.is_dark else "#2D2D2D"
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {bg_color};
                border-radius: 6px;
                border: 1px solid {'#E0E0E0' if not self.is_dark else '#404040'};
            }}
        """)
    
    def update_todo(self, todo: TodoItem, is_dark: bool = False):
        self.todo = todo
        self.is_dark = is_dark
        
        self.checkbox.setChecked(todo.is_completed)
        
        title_font = self.title_label.font()
        title_font.setStrikeOut(todo.is_completed)
        self.title_label.setText(todo.title)
        self.title_label.setFont(title_font)
        
        status_text = "已完成" if todo.is_completed else "未完成"
        status_color = "#27AE60" if todo.is_completed else "#E67E22"
        self.status_label.setText(f"[{status_text}]")
        self.status_label.setStyleSheet(f"color: {status_color}; font-size: 10px; font-weight: bold;")
        
        self._update_background()


class TodoDialog(QDialog):
    def __init__(self, todo: Optional[TodoItem] = None, is_dark: bool = False, parent=None):
        super().__init__(parent)
        self.todo = todo
        self.is_dark = is_dark
        self.setWindowTitle("新建待办" if todo is None else "编辑待办")
        self.setMinimumSize(400, 350)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("请输入待办标题...")
        if self.todo:
            self.title_edit.setText(self.todo.title)
        form_layout.addRow("标题:", self.title_edit)
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("请输入待办描述（可选）...")
        self.desc_edit.setMaximumHeight(100)
        if self.todo and self.todo.description:
            self.desc_edit.setText(self.todo.description)
        form_layout.addRow("描述:", self.desc_edit)
        
        self.category_combo = QComboBox()
        for cat in Category:
            self.category_combo.addItem(cat.value, cat)
        if self.todo:
            idx = self.category_combo.findData(self.todo.category)
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
        form_layout.addRow("分类:", self.category_combo)
        
        self.priority_combo = QComboBox()
        for pri in Priority:
            self.priority_combo.addItem(pri.value, pri)
        if self.todo:
            idx = self.priority_combo.findData(self.todo.priority)
            if idx >= 0:
                self.priority_combo.setCurrentIndex(idx)
        form_layout.addRow("优先级:", self.priority_combo)
        
        date_layout = QHBoxLayout()
        self.due_date_check = QCheckBox("截止日期")
        self.due_date_check.setChecked(self.todo is not None and self.todo.due_date is not None)
        date_layout.addWidget(self.due_date_check)
        
        self.due_date_edit = QDateEdit()
        self.due_date_edit.setCalendarPopup(True)
        self.due_date_edit.setDate(date.today())
        if self.todo and self.todo.due_date:
            self.due_date_edit.setDate(self.todo.due_date)
        self.due_date_edit.setEnabled(self.due_date_check.isChecked())
        self.due_date_check.stateChanged.connect(lambda s: self.due_date_edit.setEnabled(s == Qt.CheckState.Checked.value))
        date_layout.addWidget(self.due_date_edit)
        form_layout.addRow(date_layout)
        
        reminder_layout = QHBoxLayout()
        self.reminder_check = QCheckBox("提醒时间")
        self.reminder_check.setChecked(self.todo is not None and self.todo.reminder_time is not None)
        reminder_layout.addWidget(self.reminder_check)
        
        self.reminder_date_edit = QDateEdit()
        self.reminder_date_edit.setCalendarPopup(True)
        self.reminder_date_edit.setDate(date.today())
        if self.todo and self.todo.reminder_time:
            self.reminder_date_edit.setDate(self.todo.reminder_time.date())
        self.reminder_date_edit.setEnabled(self.reminder_check.isChecked())
        reminder_layout.addWidget(self.reminder_date_edit)
        
        self.reminder_time_edit = QTimeEdit()
        self.reminder_time_edit.setDisplayFormat("HH:mm")
        if self.todo and self.todo.reminder_time:
            self.reminder_time_edit.setTime(self.todo.reminder_time.time())
        self.reminder_time_edit.setEnabled(self.reminder_check.isChecked())
        reminder_layout.addWidget(self.reminder_time_edit)
        
        self.reminder_check.stateChanged.connect(
            lambda s: (self.reminder_date_edit.setEnabled(s == Qt.CheckState.Checked.value),
                      self.reminder_time_edit.setEnabled(s == Qt.CheckState.Checked.value))
        )
        form_layout.addRow(reminder_layout)
        
        layout.addLayout(form_layout)
        
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
    
    def get_todo_data(self) -> dict:
        data = {
            "title": self.title_edit.text().strip(),
            "description": self.desc_edit.toPlainText().strip(),
            "category": self.category_combo.currentData(),
            "priority": self.priority_combo.currentData(),
        }
        
        if self.due_date_check.isChecked():
            data["due_date"] = self.due_date_edit.date().toPyDate()
        else:
            data["due_date"] = None
        
        if self.reminder_check.isChecked():
            reminder_date = self.reminder_date_edit.date().toPyDate()
            reminder_time = self.reminder_time_edit.time().toPyTime()
            data["reminder_time"] = datetime.combine(reminder_date, reminder_time)
        else:
            data["reminder_time"] = None
        
        return data


class DraggableListWidget(QListWidget):
    item_reordered = pyqtSignal(list)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self._drag_item = None
    
    def startDrag(self, actions):
        self._drag_item = self.currentItem()
        super().startDrag(actions)
    
    def dropEvent(self, event):
        if event.source() == self and self._drag_item:
            target_item = self.itemAt(event.position().toPoint())
            if target_item and target_item != self._drag_item:
                super().dropEvent(event)
                self._emit_reorder()
        else:
            super().dropEvent(event)
    
    def _emit_reorder(self):
        order = []
        for i in range(self.count()):
            item = self.item(i)
            widget = self.itemWidget(item)
            if widget and hasattr(widget, 'todo'):
                order.append(widget.todo.id)
        
        if order:
            self.item_reordered.emit(order)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.storage = TodoStorage()
        self.settings = self.storage.load_settings()
        self.current_theme = self.settings.get("theme", "light")
        self.is_dark = self.current_theme == ThemeManager.DARK_THEME
        
        self.todos = []
        self.filter_status = FilterStatus.ALL
        self.filter_category = "全部"
        self.filter_priority = "全部"
        self.filter_date = FilterDate.ALL
        
        self._init_ui()
        self._load_todos()
        self._setup_reminder_timer()
    
    def _init_ui(self):
        self.setWindowTitle("待办清单")
        self.setMinimumSize(800, 600)
        self.resize(900, 700)
        
        self._create_menu_bar()
        self._create_tool_bar()
        self._create_central_widget()
        self._create_status_bar()
    
    def _create_menu_bar(self):
        menu_bar = self.menuBar()
        
        file_menu = menu_bar.addMenu("文件(&F)")
        
        new_action = QAction("新建待办(&N)", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self._new_todo)
        file_menu.addAction(new_action)
        
        file_menu.addSeparator()
        
        export_menu = file_menu.addMenu("导出(&E)")
        
        export_json_action = QAction("导出为 JSON", self)
        export_json_action.triggered.connect(lambda: self._export_todos("json"))
        export_menu.addAction(export_json_action)
        
        export_txt_action = QAction("导出为 TXT", self)
        export_txt_action.triggered.connect(lambda: self._export_todos("txt"))
        export_menu.addAction(export_txt_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        view_menu = menu_bar.addMenu("视图(&V)")
        
        theme_menu = view_menu.addMenu("主题(&T)")
        
        self.light_action = QAction("浅色主题", self)
        self.light_action.setCheckable(True)
        self.light_action.setChecked(not self.is_dark)
        self.light_action.triggered.connect(lambda: self._switch_theme(ThemeManager.LIGHT_THEME))
        theme_menu.addAction(self.light_action)
        
        self.dark_action = QAction("深色主题", self)
        self.dark_action.setCheckable(True)
        self.dark_action.setChecked(self.is_dark)
        self.dark_action.triggered.connect(lambda: self._switch_theme(ThemeManager.DARK_THEME))
        theme_menu.addAction(self.dark_action)
        
        from PyQt6.QtGui import QActionGroup
        theme_group = QActionGroup(self)
        theme_group.addAction(self.light_action)
        theme_group.addAction(self.dark_action)
        theme_group.setExclusive(True)
        
        help_menu = menu_bar.addMenu("帮助(&H)")
        
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _create_tool_bar(self):
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        new_btn = QPushButton("+ 新建待办")
        new_btn.setMinimumHeight(32)
        new_btn.clicked.connect(self._new_todo)
        toolbar.addWidget(new_btn)
        
        toolbar.addSeparator()
        
        self.filter_status_combo = QComboBox()
        for status in FilterStatus:
            self.filter_status_combo.addItem(status.value, status)
        self.filter_status_combo.currentIndexChanged.connect(self._on_filter_changed)
        toolbar.addWidget(QLabel("状态:"))
        toolbar.addWidget(self.filter_status_combo)
        
        self.filter_category_combo = QComboBox()
        self.filter_category_combo.addItem("全部")
        for cat in Category:
            self.filter_category_combo.addItem(cat.value)
        self.filter_category_combo.currentIndexChanged.connect(self._on_filter_changed)
        toolbar.addWidget(QLabel("分类:"))
        toolbar.addWidget(self.filter_category_combo)
        
        self.filter_priority_combo = QComboBox()
        self.filter_priority_combo.addItem("全部")
        for pri in Priority:
            self.filter_priority_combo.addItem(pri.value)
        self.filter_priority_combo.currentIndexChanged.connect(self._on_filter_changed)
        toolbar.addWidget(QLabel("优先级:"))
        toolbar.addWidget(self.filter_priority_combo)
        
        self.filter_date_combo = QComboBox()
        for date_filter in FilterDate:
            self.filter_date_combo.addItem(date_filter.value, date_filter)
        self.filter_date_combo.currentIndexChanged.connect(self._on_filter_changed)
        toolbar.addWidget(QLabel("日期:"))
        toolbar.addWidget(self.filter_date_combo)
    
    def _create_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 搜索待办...")
        self.search_edit.textChanged.connect(self._on_search_changed)
        main_layout.addWidget(self.search_edit)
        
        self.todo_list = DraggableListWidget()
        self.todo_list.setSpacing(6)
        self.todo_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.todo_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                border: none;
                margin-bottom: 4px;
            }
        """)
        self.todo_list.item_reordered.connect(self._on_items_reordered)
        
        main_layout.addWidget(self.todo_list)
        
        stats_layout = QHBoxLayout()
        
        self.total_label = QLabel("总计: 0")
        stats_layout.addWidget(self.total_label)
        
        self.active_label = QLabel("未完成: 0")
        stats_layout.addWidget(self.active_label)
        
        self.completed_label = QLabel("已完成: 0")
        stats_layout.addWidget(self.completed_label)
        
        stats_layout.addStretch()
        
        clear_completed_btn = QPushButton("清除已完成")
        clear_completed_btn.clicked.connect(self._clear_completed)
        stats_layout.addWidget(clear_completed_btn)
        
        main_layout.addLayout(stats_layout)
    
    def _create_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._update_status_bar()
    
    def _load_todos(self):
        self.todos = self.storage.load_todos()
        self._refresh_display()
    
    def _refresh_display(self):
        self.todo_list.clear()
        
        filtered_todos = self._apply_filters(self.todos)
        
        for todo in filtered_todos:
            item = QListWidgetItem(self.todo_list)
            widget = TodoItemWidget(todo, self.is_dark)
            widget.deleted.connect(self._delete_todo)
            widget.edited.connect(self._edit_todo)
            widget.completed.connect(self._toggle_completed)
            
            item.setSizeHint(widget.sizeHint())
            self.todo_list.setItemWidget(item, widget)
        
        self._update_stats()
        self._update_status_bar()
    
    def _apply_filters(self, todos: List[TodoItem]) -> List[TodoItem]:
        filtered = todos
        
        status = self.filter_status_combo.currentData()
        if status == FilterStatus.ACTIVE:
            filtered = [t for t in filtered if not t.is_completed]
        elif status == FilterStatus.COMPLETED:
            filtered = [t for t in filtered if t.is_completed]
        
        category = self.filter_category_combo.currentText()
        if category != "全部":
            filtered = [t for t in filtered if t.category.value == category]
        
        priority = self.filter_priority_combo.currentText()
        if priority != "全部":
            filtered = [t for t in filtered if t.priority.value == priority]
        
        date_filter = self.filter_date_combo.currentData()
        today = date.today()
        if date_filter == FilterDate.TODAY:
            filtered = [t for t in filtered if t.due_date == today]
        elif date_filter == FilterDate.TOMORROW:
            tomorrow = today + timedelta(days=1)
            filtered = [t for t in filtered if t.due_date == tomorrow]
        elif date_filter == FilterDate.THIS_WEEK:
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            filtered = [t for t in filtered if t.due_date and week_start <= t.due_date <= week_end]
        elif date_filter == FilterDate.OVERDUE:
            filtered = [t for t in filtered if t.due_date and t.due_date < today and not t.is_completed]
        
        search_text = self.search_edit.text().lower().strip()
        if search_text:
            filtered = [t for t in filtered if 
                       search_text in t.title.lower() or 
                       search_text in t.description.lower()]
        
        return filtered
    
    def _update_stats(self):
        total = len(self.todos)
        active = len([t for t in self.todos if not t.is_completed])
        completed = total - active
        
        self.total_label.setText(f"总计: {total}")
        self.active_label.setText(f"未完成: {active}")
        self.completed_label.setText(f"已完成: {completed}")
    
    def _update_status_bar(self):
        today = date.today()
        overdue = len([t for t in self.todos if t.due_date and t.due_date < today and not t.is_completed])
        
        if overdue > 0:
            self.status_bar.showMessage(f"⚠️ 有 {overdue} 个待办已过期")
        else:
            self.status_bar.showMessage("✓ 所有待办状态正常")
    
    def _new_todo(self):
        dialog = TodoDialog(is_dark=self.is_dark, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_todo_data()
            if not data["title"]:
                QMessageBox.warning(self, "警告", "请输入待办标题")
                return
            
            todo = TodoItem(
                title=data["title"],
                description=data["description"],
                category=data["category"],
                priority=data["priority"],
                due_date=data["due_date"],
                reminder_time=data["reminder_time"]
            )
            
            self.storage.add_todo(todo)
            self._load_todos()
            self.status_bar.showMessage("✓ 待办已添加")
    
    def _edit_todo(self, todo_id: str):
        todo = self.storage.get_todo_by_id(todo_id)
        if not todo:
            return
        
        dialog = TodoDialog(todo=todo, is_dark=self.is_dark, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_todo_data()
            if not data["title"]:
                QMessageBox.warning(self, "警告", "请输入待办标题")
                return
            
            todo.update(**data)
            self.storage.update_todo(todo)
            self._load_todos()
            self.status_bar.showMessage("✓ 待办已更新")
    
    def _delete_todo(self, todo_id: str):
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这个待办吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.storage.delete_todo(todo_id)
            self._load_todos()
            self.status_bar.showMessage("✓ 待办已删除")
    
    def _toggle_completed(self, todo_id: str, completed: bool):
        todo = self.storage.get_todo_by_id(todo_id)
        if todo:
            todo.mark_completed(completed)
            self.storage.update_todo(todo)
            self._load_todos()
    
    def _on_filter_changed(self, index):
        self._refresh_display()
    
    def _on_search_changed(self, text):
        self._refresh_display()
    
    def _on_items_reordered(self, new_order: List[str]):
        self.storage.reorder_todos(new_order)
        self._load_todos()
    
    def _clear_completed(self):
        completed = [t for t in self.todos if t.is_completed]
        if not completed:
            QMessageBox.information(self, "提示", "没有已完成的待办")
            return
        
        reply = QMessageBox.question(
            self, "确认清除",
            f"确定要清除 {len(completed)} 个已完成的待办吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            for t in completed:
                self.storage.delete_todo(t.id)
            self._load_todos()
            self.status_bar.showMessage(f"✓ 已清除 {len(completed)} 个已完成的待办")
    
    def _switch_theme(self, theme: str):
        from PyQt6.QtWidgets import QApplication
        
        self.current_theme = theme
        self.is_dark = theme == ThemeManager.DARK_THEME
        self.settings["theme"] = theme
        self.storage.save_settings(self.settings)
        
        self.light_action.setChecked(not self.is_dark)
        self.dark_action.setChecked(self.is_dark)
        
        app = QApplication.instance()
        ThemeManager.apply_theme(app, theme)
        self._refresh_display()
        self.status_bar.showMessage(f"已切换到{'深色' if self.is_dark else '浅色'}主题")
    
    def _export_todos(self, format: str):
        if not self.todos:
            QMessageBox.information(self, "提示", "没有待办可导出")
            return
        
        default_name = f"todos_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if format == "json":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出为 JSON",
                f"{default_name}.json",
                "JSON Files (*.json)"
            )
        else:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出为 TXT",
                f"{default_name}.txt",
                "Text Files (*.txt)"
            )
        
        if not file_path:
            return
        
        try:
            if format == "json":
                data = [t.to_dict() for t in self.todos]
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            else:
                lines = []
                for i, t in enumerate(self.todos, 1):
                    status = "[X]" if t.is_completed else "[ ]"
                    lines.append(f"{status} {i}. {t.title}")
                    if t.description:
                        lines.append(f"    描述: {t.description}")
                    lines.append(f"    分类: {t.category.value} | 优先级: {t.priority.value}")
                    if t.due_date:
                        lines.append(f"    截止日期: {t.due_date.strftime('%Y-%m-%d')}")
                    lines.append(f"    创建时间: {t.created_at.strftime('%Y-%m-%d %H:%M')}")
                    lines.append("")
                
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines))
            
            QMessageBox.information(self, "成功", f"已成功导出到:\n{file_path}")
            self.status_bar.showMessage("✓ 导出成功")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败:\n{str(e)}")
    
    def _show_about(self):
        QMessageBox.about(
            self, "关于",
            """
            <h3>待办清单</h3>
            <p>一个功能完整的桌面待办管理工具</p>
            <p><b>功能特性:</b></p>
            <ul>
                <li>待办新增、编辑、删除、完成</li>
                <li>分类管理（工作、生活、学习、其他）</li>
                <li>截止日期与提醒</li>
                <li>多条件筛选</li>
                <li>拖拽排序</li>
                <li>导出为 JSON/TXT</li>
                <li>浅色/深色主题</li>
            </ul>
            <p>技术栈: Python + PyQt6</p>
            """
        )
    
    def _setup_reminder_timer(self):
        self.reminder_timer = QTimer()
        self.reminder_timer.timeout.connect(self._check_reminders)
        self.reminder_timer.start(60000)
        self._check_reminders()
    
    def _check_reminders(self):
        if not self.settings.get("reminder_enabled", True):
            return
        
        now = datetime.now()
        for todo in self.todos:
            if todo.reminder_time and not todo.is_completed:
                time_diff = (todo.reminder_time - now).total_seconds() / 60
                
                if 0 <= time_diff < 1:
                    self._show_reminder(todo)
    
    def _show_reminder(self, todo: TodoItem):
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("⏰ 待办提醒")
        msg.setText(f"<b>{todo.title}</b>")
        if todo.description:
            msg.setInformativeText(todo.description)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
