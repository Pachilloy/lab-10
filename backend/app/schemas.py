from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    author: str = Field(..., min_length=2, max_length=100)
    genre: str = Field(..., min_length=2, max_length=60)
    price: float = Field(..., gt=0)
    year: int = Field(..., ge=1900, le=2100)
    auto_cleanup: bool = True


class BookUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=150)
    author: str | None = Field(None, min_length=2, max_length=100)
    genre: str | None = Field(None, min_length=2, max_length=60)
    price: float | None = Field(None, gt=0)
    year: int | None = Field(None, ge=1900, le=2100)
    auto_cleanup: bool | None = None


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    genre: str
    price: float
    year: int
    auto_cleanup: bool
    created_at: datetime


class StatsResponse(BaseModel):
    total_books: int
    average_price: float
    temporary_books: int


class SchedulerStatusResponse(BaseModel):
    running: bool
    cleanup_interval_seconds: int
    retention_seconds: int
    last_run: datetime | None = None
    last_deleted_count: int
    next_run: datetime | None = None
