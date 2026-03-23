from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=3)
    email: EmailStr

class BookCreate(BaseModel):
    title: str
    author: str
    total_copies: int = Field(gt=0)


class NewBook(BaseModel):
    title: str = Field(min_length=2)
    author: str = Field(min_length=2)
    genre: str = Field(min_length=2)
    is_available: bool = True


class BorrowRequest(BaseModel):
    member_name: str = Field(min_length=2)
    member_id: str = Field(min_length=4)
    book_id: int = Field(gt=0)
    borrow_days: int = Field(gt=0, le=60)
    member_type: str = "regular"