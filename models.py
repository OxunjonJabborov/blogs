from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Author(Base):
    __tablename__='authors'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(length=50), unique=True)
    first_name: Mapped[str] = mapped_column(String(length=50)) 
    last_name: Mapped[str] = mapped_column(String(length=50))
    email: Mapped[str] = mapped_column(String(length=100), unique=True)
    
    blogs: Mapped["Blog"] = relationship(back_populates='author', cascade="all, delete-orphan")

    hashed_password: Mapped[str] = mapped_column(String(length=100))
    phone_number: Mapped[str] = mapped_column(String(20), nullable=True)
    author_avatar: Mapped[str] = mapped_column(String(length=200), nullable=True)

class Blog(Base):
    __tablename__='blogs'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(length=100))
    description: Mapped[str] = mapped_column(String(length=200))
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    author_id: Mapped[int] = mapped_column(ForeignKey('authors.id'), nullable=False)
    
    author: Mapped["Author"] = relationship(back_populates='blogs')