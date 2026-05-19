from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Book Tracker API", version="1.0.0")

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to Book Tracker API"}

# Health endpoint
@app.get("/health")
def health():
    return {"status": "ok"}

# Pydantic models
class BookCreate(BaseModel):
    title: str
    author: str
    status: str = "want_to_read"
    rating: Optional[int] = None

class BookUpdate(BaseModel):
    status: Optional[str] = None
    rating: Optional[int] = None

# In-memory database
books_db = []
next_id = 1

# GET all books
@app.get("/books")
def get_books(status: Optional[str] = None):
    if status:
        return [b for b in books_db if b["status"] == status]
    return books_db

# GET stats
@app.get("/books/stats")
def get_stats():
    total = len(books_db)

    reading = len([b for b in books_db if b["status"] == "reading"])
    read = len([b for b in books_db if b["status"] == "read"])
    want_to_read = len([b for b in books_db if b["status"] == "want_to_read"])

    ratings = [b["rating"] for b in books_db if b["rating"] is not None]

    avg_rating = sum(ratings) / len(ratings) if ratings else 0

    return {
        "total_books": total,
        "reading": reading,
        "read": read,
        "want_to_read": want_to_read,
        "average_rating": avg_rating
    }

# GET one book
@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books_db:
        if book["id"] == book_id:
            return book

    raise HTTPException(status_code=404, detail="Book not found")

# CREATE book
@app.post("/books", status_code=201)
def create_book(book: BookCreate):
    global next_id

    new_book = book.dict()
    new_book["id"] = next_id

    books_db.append(new_book)

    next_id += 1

    return new_book

# UPDATE book
@app.put("/books/{book_id}")
def update_book(book_id: int, updates: BookUpdate):

    for book in books_db:

        if book["id"] == book_id:

            if updates.status is not None:
                book["status"] = updates.status

            if updates.rating is not None:
                book["rating"] = updates.rating

            return book

    raise HTTPException(status_code=404, detail="Book not found")

# DELETE book
@app.delete("/books/{book_id}")
def delete_book(book_id: int):

    for book in books_db:

        if book["id"] == book_id:
            books_db.remove(book)

            return {"message": "Book deleted successfully"}

    raise HTTPException(status_code=404, detail="Book not found")