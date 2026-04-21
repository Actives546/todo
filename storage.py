import json
import os
from typing import List, Optional
from datetime import date, datetime

from models import TodoItem, Category, Priority


class TodoStorage:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            project_dir = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(project_dir, "data")
        
        self.data_dir = data_dir
        self.data_file = os.path.join(data_dir, "todos.json")
        self.settings_file = os.path.join(data_dir, "settings.json")
        
        self._ensure_data_dir_exists()
    
    def _ensure_data_dir_exists(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def load_todos(self) -> List[TodoItem]:
        if not os.path.exists(self.data_file):
            return []
        
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            todos = [TodoItem.from_dict(item) for item in data]
            todos.sort(key=lambda x: (x.order, x.created_at))
            return todos
        except (json.JSONDecodeError, KeyError, TypeError):
            return []
    
    def save_todos(self, todos: List[TodoItem]):
        self._ensure_data_dir_exists()
        
        data = [todo.to_dict() for todo in todos]
        
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_todo(self, todo: TodoItem) -> TodoItem:
        todos = self.load_todos()
        todo.order = len(todos)
        todos.append(todo)
        self.save_todos(todos)
        return todo
    
    def update_todo(self, todo: TodoItem) -> TodoItem:
        todos = self.load_todos()
        for i, t in enumerate(todos):
            if t.id == todo.id:
                todo.updated_at = datetime.now()
                todos[i] = todo
                break
        self.save_todos(todos)
        return todo
    
    def delete_todo(self, todo_id: str) -> bool:
        todos = self.load_todos()
        original_len = len(todos)
        todos = [t for t in todos if t.id != todo_id]
        
        if len(todos) < original_len:
            for i, t in enumerate(todos):
                t.order = i
            self.save_todos(todos)
            return True
        return False
    
    def get_todo_by_id(self, todo_id: str) -> Optional[TodoItem]:
        todos = self.load_todos()
        for t in todos:
            if t.id == todo_id:
                return t
        return None
    
    def reorder_todos(self, new_order: List[str]):
        todos = self.load_todos()
        todo_map = {t.id: t for t in todos}
        
        new_todos = []
        for i, todo_id in enumerate(new_order):
            if todo_id in todo_map:
                todo = todo_map[todo_id]
                todo.order = i
                new_todos.append(todo)
        
        remaining = [t for t in todos if t.id not in new_order]
        for i, t in enumerate(remaining):
            t.order = len(new_todos) + i
        new_todos.extend(remaining)
        
        self.save_todos(new_todos)
    
    def load_settings(self) -> dict:
        default_settings = {
            "theme": "light",
            "auto_save": True,
            "reminder_enabled": True
        }
        
        if not os.path.exists(self.settings_file):
            return default_settings
        
        try:
            with open(self.settings_file, "r", encoding="utf-8") as f:
                settings = json.load(f)
                default_settings.update(settings)
                return default_settings
        except (json.JSONDecodeError, KeyError, TypeError):
            return default_settings
    
    def save_settings(self, settings: dict):
        self._ensure_data_dir_exists()
        
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
