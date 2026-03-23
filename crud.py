from database import users, books, borrow_records
from models import User, Book, Borrow
from datetime import datetime

# USER
def create_user(data):
    user = User(id=len(users)+1, **data.dict())
    users.append(user)
    return user

def get_users():
    return users

# BOOK
def create_book(data):
    book = Book(
        id=len(books)+1,
        title=data.title,
        author=data.author,
        genre=getattr(data, "genre", "General"),
        total_copies=data.total_copies,
        available_copies=data.total_copies
    )
    books.append(book)
    return book

def get_books():
    return books

# BORROW
def borrow_book(user_id, book_id):
    book = next((b for b in books if b.id == book_id), None)
    if not book or book.available_copies <= 0:
        return {"error": "Book not available"}

    book.available_copies -= 1

    record = Borrow(
        id=len(borrow_records)+1,
        user_id=user_id,
        book_id=book_id,
        borrow_date=datetime.now(),
        status="borrowed"
    )
    borrow_records.append(record)
    return record

def return_book(user_id, book_id):
    record = next(
        (r for r in borrow_records if r.user_id == user_id and r.book_id == book_id and r.status == "borrowed"),
        None
    )

    if not record:
        return {"error": "No active borrow found"}

    record.status = "returned"
    record.return_date = datetime.now()

    book = next((b for b in books if b.id == book_id), None)
    book.available_copies += 1

    return record
