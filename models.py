from sqlalchemy import String, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base, engine
from datetime import datetime

Base.metadata.create_all(bind=engine)

class Blog(Base):
    __tablename__ = 'blogs'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(length=100))
    content: Mapped[str] = mapped_column(String(length=1000))
    create_time: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())