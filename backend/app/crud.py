from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from . import models, schemas


def get_books(db: Session):
    return db.query(models.Book).order_by(models.Book.id).all()


def get_book(db: Session, book_id: int):
    return db.query(models.Book).filter(models.Book.id == book_id).first()


def create_book(db: Session, book: schemas.BookCreate):
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def update_book(db: Session, book_id: int, book_data: schemas.BookUpdate):
    db_book = get_book(db, book_id)
    if not db_book:
        return None
    for field, value in book_data.model_dump(exclude_unset=True).items():
        setattr(db_book, field, value)
    db.commit()
    db.refresh(db_book)
    return db_book


def delete_book(db: Session, book_id: int):
    db_book = get_book(db, book_id)
    if not db_book:
        return None
    db.delete(db_book)
    db.commit()
    return db_book


def delete_expired_books(db: Session, retention_seconds: int) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=retention_seconds)
    expired_books = (
        db.query(models.Book)
        .filter(models.Book.auto_cleanup.is_(True), models.Book.created_at < cutoff)
        .all()
    )
    deleted_count = len(expired_books)
    for book in expired_books:
        db.delete(book)
    db.commit()
    return deleted_count
