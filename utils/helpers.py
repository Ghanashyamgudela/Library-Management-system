def find_user(users, user_id):
    return next((u for u in users if u.id == user_id), None)

def find_book(books, book_id):
    return next((b for b in books if b.id == book_id), None)

def check_availability(book):
    return book.available_copies > 0


def calculate_due_date(borrow_days: int, member_type: str = "regular") -> str:
    # Enforce caps: regular 30, premium 60
    max_days = 60 if member_type == "premium" else 30
    days = min(borrow_days, max_days)
    # Simple base day offset for demo purposes
    base = 15
    return f"Return by: Day {base + days}"


def filter_books(books, genre: str | None = None, author: str | None = None, is_available: bool | None = None):
    result = books
    if genre is not None:
        result = [b for b in result if b.genre.lower() == genre.lower()]
    if author is not None:
        result = [b for b in result if author.lower() in b.author.lower()]
    if is_available is not None:
        if is_available:
            result = [b for b in result if b.available_copies and b.available_copies > 0]
        else:
            result = [b for b in result if not (b.available_copies and b.available_copies > 0)]
    return result