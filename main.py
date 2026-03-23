from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path

# Import routers from the routes package
from routes.book_routes import router as book_router
from routes.user_routes import router as user_router
from routes.borrow_routes import router as borrow_router

# In-memory database lists
from database import users, books, borrow_records

app = FastAPI(title="Library Management System")

TEMPLATES_DIR = Path("templates")

# Static files (CSS)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def home(request: Request):
    index_path = TEMPLATES_DIR / "index.html"
    return HTMLResponse(index_path.read_text(encoding="utf-8"))


@app.get("/routes")
def routes_page(request: Request):
    path = TEMPLATES_DIR / "routes.html"
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/users_page")
def users_page(request: Request):
    path = TEMPLATES_DIR / "users.html"
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/books_page")
def books_page(request: Request):
    path = TEMPLATES_DIR / "books.html"
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/borrow_page")
def borrow_page(request: Request):
    path = TEMPLATES_DIR / "borrow.html"
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/api")
def api_root():
    return {"message": "Welcome to City Public Library"}


# Include routers defined in the routes/ package
app.include_router(book_router)
app.include_router(user_router)
app.include_router(borrow_router)


@app.get("/stats")
def stats():
    return {
        "total_users": len(users),
        "total_books": len(books),
        "borrowed_books": len([b for b in borrow_records if b.status == "borrowed"])
    }