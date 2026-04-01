from pydantic import BaseModel, Field
from datetime import datetime

class AuthorBase(BaseModel):
    first_name: str = Field(max_length=50)
    last_name: str = Field(max_length=50)

class AuthorCreate(AuthorBase):
    pass

class AuthorOut(AuthorBase):
    id: int = Field(ge=1)

class BlogBase(BaseModel):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)
    author_id: int = Field(ge=1)

class BlogCreate(BlogBase):
    pass

class BlogUpdate(BlogBase):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)

class BlogOut(BlogBase):
    id: int = Field(ge=1)
    create_time: datetime = Field(default_factory=datetime.now)