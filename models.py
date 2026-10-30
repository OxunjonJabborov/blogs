from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from enums import Roles


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(length=50), unique=True)
    first_name: Mapped[str] = mapped_column(String(length=50))
    last_name: Mapped[str] = mapped_column(String(length=50))
    email: Mapped[str] = mapped_column(String(length=100), unique=True)

    hashed_password: Mapped[str] = mapped_column(String(length=100))
    phone_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    author_avatar: Mapped[str | None] = mapped_column(String(length=200), nullable=True)
    role: Mapped[str] = mapped_column(String(length=50), default=Roles.USER.value)

    blogs: Mapped[list["Blog"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
    )


class Blog(Base):
    __tablename__ = "blogs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(length=100))
    content: Mapped[str] = mapped_column(String(length=1000))
    comment: Mapped[str] = mapped_column(String(length=2000), default="")
    like: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))

    author: Mapped["Author"] = relationship(back_populates="blogs")
