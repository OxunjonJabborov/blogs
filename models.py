from sqlalchemy import ForeignKey, String, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
from datetime import datetime

class Author(Base):
    __tablename__ = 'authors'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(length=50))
    last_name: Mapped[str] = mapped_column(String(length=50))
    
    blogs: Mapped['Blog'] = relationship(back_populates='author',
                                         cascade='all, delete-orphan')

class Blog(Base):
    __tablename__ = 'blogs'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(length=100))
    content: Mapped[str] = mapped_column(String(length=1000))
    create_time: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    author_id: Mapped[int] = mapped_column(ForeignKey('authors.id'))
    
    author: Mapped['Author'] = relationship(back_populates='blogs')