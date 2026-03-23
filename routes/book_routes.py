from fastapi import APIRouter, HTTPException
from typing import List
from database import books, borrow_records
import math
from models import Book
from schemas import BookCreate, NewBook
from crud import create_book
from fastapi.responses import JSONResponse
from database import books
from utils.helpers import filter_books

router = APIRouter()


@router.post("/books")
def add_book(book: NewBook):
    # reject duplicate titles (case-insensitive)
    if any(b.title.lower() == book.title.lower() for b in books):
        raise HTTPException(status_code=400, detail={"error": "Book with this title already exists"})

    # create a Book instance and append
    new_id = max((b.id for b in books), default=0) + 1
    created = Book(id=new_id, title=book.title, author=book.author, genre=book.genre, total_copies=1, available_copies=1)
    # honor is_available flag by adjusting available_copies
    if not book.is_available:
        created.available_copies = 0
    books.append(created)
    return JSONResponse(status_code=201, content=created.dict())


@router.get("/books/search")
def books_search(keyword: str):
    # required keyword, search title and author case-insensitive
    k = keyword.lower()
    found = [b for b in books if k in b.title.lower() or k in b.author.lower()]
    return {"total_found": len(found), "results": found}


@router.get("/books/sort")
def books_sort(sort_by: str = "title", order: str = "asc"):
    allowed = {"title", "author", "genre"}
    if sort_by not in allowed:
        raise HTTPException(status_code=400, detail={"error": "invalid sort_by"})
    if order not in {"asc", "desc"}:
        raise HTTPException(status_code=400, detail={"error": "invalid order"})

    reverse = order == "desc"
    result = sorted(books, key=lambda x: getattr(x, sort_by), reverse=reverse)
    return {"sort_by": sort_by, "order": order, "count": len(result), "books": result}


@router.get("/books/page")
def books_page(page: int = 1, limit: int = 3):
    total = len(books)
    total_pages = math.ceil(total / limit) if limit > 0 else 1
    start = (page - 1) * limit
    end = start + limit
    return {"total": total, "total_pages": total_pages, "page": page, "limit": limit, "books": books[start:end]}


@router.get("/books")
def get_books_all():
    total = len(books)
    available_count = len([b for b in books if b.available_copies and b.available_copies > 0])
    return {"total": total, "available_count": available_count, "books": books}


@router.get("/books/summary")
def books_summary():
    total = len(books)
    available = len([b for b in books if b.available_copies and b.available_copies > 0])
    borrowed = total - available
    # genre breakdown
    genres = {}
    for b in books:
        genres[b.genre] = genres.get(b.genre, 0) + 1
    return {"total_books": total, "available_count": available, "borrowed_count": borrowed, "by_genre": genres}


@router.get("/books/filter")
def books_filter(genre: str | None = None, author: str | None = None, is_available: bool | None = None):
    result = filter_books(books, genre=genre, author=author, is_available=is_available)
    return {"count": len(result), "books": result}


@router.get("/books/browse")
def books_browse(
    keyword: str | None = None,
    sort_by: str = "title",
    order: str = "asc",
    page: int = 1,
    limit: int = 3,
):
    # filter by keyword across title and author
    result = books
    if keyword:
        k = keyword.lower()
        result = [b for b in result if k in b.title.lower() or k in b.author.lower()]

    # sorting
    allowed = {"title", "author", "genre"}
    if sort_by not in allowed:
        raise HTTPException(status_code=400, detail={"error": "invalid sort_by"})
    if order not in {"asc", "desc"}:
        raise HTTPException(status_code=400, detail={"error": "invalid order"})
    reverse = order == "desc"
    result = sorted(result, key=lambda x: getattr(x, sort_by), reverse=reverse)

    # pagination
    total = len(result)
    total_pages = math.ceil(total / limit) if limit > 0 else 1
    start = (page - 1) * limit
    end = start + limit
    page_slice = result[start:end]

    return {
        "keyword": keyword,
        "sort_by": sort_by,
        "order": order,
        "pagination": {"total": total, "total_pages": total_pages, "page": page, "limit": limit},
        "results": page_slice,
    }


@router.put("/books/{book_id}")
def update_book(book_id: int, genre: str | None = None, is_available: bool | None = None):
    for b in books:
        if b.id == book_id:
            if genre is not None:
                b.genre = genre
            if is_available is not None:
                # set available_copies to 1 if available True and currently 0
                if is_available and (not getattr(b, 'available_copies', 0)):
                    b.available_copies = 1
                if not is_available:
                    b.available_copies = 0
            return b
    raise HTTPException(status_code=404, detail={"error": "Book not found"})


@router.delete("/books/{book_id}")
def delete_book(book_id: int):
    for b in books:
        if b.id == book_id:
            books.remove(b)
            return {"message": f"Deleted '{b.title}'"}
    raise HTTPException(status_code=404, detail={"error": "Book not found"})
