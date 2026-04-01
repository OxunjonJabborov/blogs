from pydantic import BaseModel, Field
from datetime import datetime

class BlogBase(BaseModel):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)

class BlogCreate(BlogBase):
    pass

class BlogUpdate(BlogBase):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)

class BlogOut(BlogBase):
    id: int = Field(ge=1)
    create_time: datetime = Field(default_factory=datetime.now)