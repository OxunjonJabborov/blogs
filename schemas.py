from pydantic import BaseModel, Field
from datetime import datetime

class AuthorBase(BaseModel):
    first_name: str = Field(max_length=50, examples=["Ali"])
    last_name: str = Field(max_length=50, examples=["Valiyev"])

class AuthorCreate(AuthorBase):
    username: str = Field(min_length=3, max_length=50, examples=["Ali"])
    password: str = Field(min_length=6, max_length=50)
    email: str = Field(max_length=100, examples=["ali@example.com"])

class AuthorOut(AuthorBase):
    id: int = Field(ge=1)

class Token(BaseModel):
    access_token: str
    token_type: str

class BlogBase(BaseModel):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)
    author_id: int = Field(ge=1)
    like: int = Field(default=0)
    comment: str = Field(max_length=2000)

class BlogCreate(BlogBase):
    pass

class BlogUpdate(BlogBase):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)

class BlogOut(BlogBase):
    id: int = Field(ge=1)
    create_time: datetime = Field(default_factory=datetime.now)