from fastapi import APIRouter, HTTPException, Query
from schemas import BorrowRequest
from database import borrow_records, books, queue
from utils.helpers import find_book, calculate_due_date
from datetime import datetime
import math

import database as _db

router = APIRouter()


@router.post("/borrow")
def borrow(req: BorrowRequest):
    # find book
    book = find_book(books, req.book_id)
    if not book:
        raise HTTPException(status_code=404, detail={"error": "Book not found"})

    if book.available_copies is None or book.available_copies <= 0:
        raise HTTPException(status_code=400, detail={"error": "Book not available"})

    # enforce member_type caps via calculate_due_date (it also caps days)
    due_msg = calculate_due_date(req.borrow_days, req.member_type)

    # decrement available copies
    book.available_copies -= 1

    # create borrow record
    global record_counter
    rec_id = record_counter
    record = {
        "id": rec_id,
        "member_name": req.member_name,
        "member_id": req.member_id,
        "book_id": req.book_id,
        "borrow_days": req.borrow_days,
        "due": due_msg,
        "borrow_date": datetime.now().isoformat(),
        "status": "borrowed"
    }
    borrow_records.append(record)
    # increment counter in module
    try:
        # safe update
        import database as _db
        _db.record_counter += 1
    except Exception:
        pass

    return {"message": "Book borrowed", "record": record}


@router.post("/return")
def return_b(user_id: int, book_id: int):
    # find active borrow record for this user and book
    rec = next((r for r in borrow_records if r.get("member_id") == str(user_id) and r.get("book_id") == book_id and r.get("status") == "borrowed"), None)
    if not rec:
        # try numeric user id matching member_id
        rec = next((r for r in borrow_records if r.get("member_id") == user_id and r.get("book_id") == book_id and r.get("status") == "borrowed"), None)
    if not rec:
        raise HTTPException(status_code=404, detail={"error": "No active borrow found"})

    rec["status"] = "returned"
    rec["return_date"] = datetime.now().isoformat()

    # restore book availability
    book = find_book(books, book_id)
    if book:
        book.available_copies = (book.available_copies or 0) + 1

    return {"message": "Book returned", "record": rec}


@router.get("/borrow-records/search")
def borrow_records_search(member_name: str):
    k = member_name.lower()
    found = [r for r in borrow_records if k in r.get("member_name", "").lower()]
    return {"total_found": len(found), "records": found}


@router.get("/borrow-records/page")
def borrow_records_page(page: int = 1, limit: int = 5):
    total = len(borrow_records)
    total_pages = math.ceil(total / limit) if limit > 0 else 1
    start = (page - 1) * limit
    end = start + limit
    return {"total": total, "total_pages": total_pages, "page": page, "limit": limit, "records": borrow_records[start:end]}


@router.get("/borrow-records")
def list_borrow_records():
    return {"total": len(borrow_records), "records": borrow_records}


@router.post("/queue/add")
def queue_add(member_name: str = Query(...), book_id: int = Query(...)):
    # only add if book exists and is unavailable
    book = find_book(books, book_id)
    if not book:
        raise HTTPException(status_code=404, detail={"error": "Book not found"})
    if book.available_copies and book.available_copies > 0:
        return {"message": "Book is available; no need to queue"}
    queue.append({"member_name": member_name, "book_id": book_id})
    return {"message": "Added to queue", "queue_len": len(queue)}


@router.get("/queue")
def get_queue():
    return {"queue": queue}


@router.post("/return/{book_id}")
def return_and_maybe_reassign(book_id: int):
    # mark book returned (available)
    book = find_book(books, book_id)
    if not book:
        raise HTTPException(status_code=404, detail={"error": "Book not found"})
    book.available_copies = (book.available_copies or 0) + 1

    # check queue for this book
    for idx, entry in enumerate(queue):
        if entry.get("book_id") == book_id:
            # assign to this member
            member_name = entry.get("member_name")
            # create a borrow record with placeholder member_id
            rec = {
                "id": _db.record_counter,
                "member_name": member_name,
                "member_id": f"queued_{_db.record_counter}",
                "book_id": book_id,
                "borrow_days": 14,
                "due": calculate_due_date(14, "regular"),
                "borrow_date": datetime.now().isoformat(),
                "status": "borrowed"
            }
            borrow_records.append(rec)
            _db.record_counter += 1
            # reduce availability since assigned
            book.available_copies = max((book.available_copies or 1) - 1, 0)
            # remove from queue
            queue.pop(idx)
            return {"message": "returned and re-assigned", "record": rec}

    return {"message": "returned and available"}
