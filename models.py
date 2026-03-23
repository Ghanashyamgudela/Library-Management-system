from pydantic import BaseModel
from datetime import datetime

class User(BaseModel):
    id: int
    name: str
    email: str

class Book(BaseModel):
    id: int
    title: str
    author: str
    genre: str
    total_copies: int
    available_copies: int

class Borrow(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrow_date: datetime
    return_date: datetime | None = None
    status: str
