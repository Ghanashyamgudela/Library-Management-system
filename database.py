from models import Book

users = []

# Seed with 6 books (id, title, author, genre, total_copies, available_copies)
books = [
	Book(id=1, title="The Time Machine", author="H. G. Wells", genre="Fiction", total_copies=3, available_copies=3),
	Book(id=2, title="A Brief History of Time", author="Stephen Hawking", genre="Science", total_copies=2, available_copies=2),
	Book(id=3, title="Clean Code", author="Robert C. Martin", genre="Tech", total_copies=4, available_copies=4),
	Book(id=4, title="Sapiens", author="Yuval Noah Harari", genre="History", total_copies=2, available_copies=2),
	Book(id=5, title="The Pragmatic Programmer", author="Andrew Hunt", genre="Tech", total_copies=1, available_copies=1),
	Book(id=6, title="1984", author="George Orwell", genre="Fiction", total_copies=5, available_copies=5),
]

borrow_records = []

# Simple counter to assign IDs to borrow records
record_counter = 1

# Queue for waitlist entries: list of dicts {"member_name": str, "book_id": int}
queue = []