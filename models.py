from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional
from enum import Enum
import uuid


class Priority(Enum):
    LOW = "低"
    MEDIUM = "中"
    HIGH = "高"


class Category(Enum):
    WORK = "工作"
    LIFE = "生活"
    STUDY = "学习"
    OTHER = "其他"


@dataclass
class TodoItem:
    title: str
    description: str = ""
    category: Category = Category.OTHER
    priority: Priority = Priority.MEDIUM
    is_completed: bool = False
    due_date: Optional[date] = None
    reminder_time: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    order: int = 0
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "priority": self.priority.value,
            "is_completed": self.is_completed,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "reminder_time": self.reminder_time.isoformat() if self.reminder_time else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "order": self.order
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "TodoItem":
        try:
            category = Category(data.get("category", "其他"))
        except ValueError:
            category = Category.OTHER
        
        try:
            priority = Priority(data.get("priority", "中"))
        except ValueError:
            priority = Priority.MEDIUM
        
        due_date = None
        if data.get("due_date"):
            try:
                due_date = date.fromisoformat(data["due_date"])
            except ValueError:
                due_date = None
        
        reminder_time = None
        if data.get("reminder_time"):
            try:
                reminder_time = datetime.fromisoformat(data["reminder_time"])
            except ValueError:
                reminder_time = None
        
        created_at = datetime.now()
        if data.get("created_at"):
            try:
                created_at = datetime.fromisoformat(data["created_at"])
            except ValueError:
                pass
        
        updated_at = datetime.now()
        if data.get("updated_at"):
            try:
                updated_at = datetime.fromisoformat(data["updated_at"])
            except ValueError:
                pass
        
        return cls(
            id=data.get("id", str(uuid.uuid4())),
            title=data.get("title", ""),
            description=data.get("description", ""),
            category=category,
            priority=priority,
            is_completed=data.get("is_completed", False),
            due_date=due_date,
            reminder_time=reminder_time,
            created_at=created_at,
            updated_at=updated_at,
            order=data.get("order", 0)
        )
    
    def mark_completed(self, completed: bool = True):
        self.is_completed = completed
        self.updated_at = datetime.now()
    
    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now()
