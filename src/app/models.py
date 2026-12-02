from datetime import date, datetime
import re

from pydantic import BaseModel, field_validator

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class Todo(BaseModel):
    id: int
    title: str
    is_complete: bool
    due_date: date | None = None
    is_overdue: bool = False


class TodoCreate(BaseModel):
    title: str
    due_date: date | None = None

    @field_validator("due_date", mode="before")
    @classmethod
    def validate_due_date(cls, value: object) -> date | None:
        if value is None:
            return None
        if isinstance(value, datetime):
            raise ValueError("due_date must be in YYYY-MM-DD format")
        if isinstance(value, date):
            return value
        if isinstance(value, str) and _ISO_DATE_RE.match(value):
            return date.fromisoformat(value)
        raise ValueError("due_date must be in YYYY-MM-DD format")
