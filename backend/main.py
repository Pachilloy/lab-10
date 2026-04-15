import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import Base, SessionLocal, engine, get_db
from app.scheduler import cleanup_old_books, get_scheduler_status, start_scheduler, stop_scheduler
from app.seed import seed_books

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_books(db)
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="Library API with Scheduled Cleanup",
    description="FastAPI-приложение с SQLite и плановой задачей для автоматического удаления устаревших временных записей.",
    version="1.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Library API with scheduled tasks is running"}


@app.get("/books", response_model=list[schemas.BookResponse])
async def read_books(db: Session = Depends(get_db)):
    return crud.get_books(db)


@app.get("/books/{book_id}", response_model=schemas.BookResponse)
async def read_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/books", response_model=schemas.BookResponse, status_code=201)
async def create_new_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    return crud.create_book(db, book)


@app.put("/books/{book_id}", response_model=schemas.BookResponse)
async def update_existing_book(book_id: int, book_data: schemas.BookUpdate, db: Session = Depends(get_db)):
    book = crud.update_book(db, book_id, book_data)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.delete("/books/{book_id}")
async def delete_existing_book(book_id: int, db: Session = Depends(get_db)):
    book = crud.delete_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book deleted successfully", "book_id": book_id}


@app.get("/stats", response_model=schemas.StatsResponse)
async def get_statistics(db: Session = Depends(get_db)):
    total_books = db.query(func.count(models.Book.id)).scalar() or 0
    average_price = db.query(func.avg(models.Book.price)).scalar() or 0.0
    temporary_books = db.query(func.count(models.Book.id)).filter(models.Book.auto_cleanup.is_(True)).scalar() or 0
    return {
        "total_books": total_books,
        "average_price": round(float(average_price), 2),
        "temporary_books": temporary_books,
    }


@app.get("/scheduler/status", response_model=schemas.SchedulerStatusResponse)
async def scheduler_status():
    return get_scheduler_status()


@app.post("/scheduler/run-cleanup")
async def run_cleanup_now():
    deleted_count = cleanup_old_books()
    return {"message": "Cleanup task executed", "deleted_count": deleted_count}
