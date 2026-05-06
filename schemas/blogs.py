from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BlogBase(BaseModel):
    title: str = Field(max_length=100)
    content: str = Field(max_length=1000)
    comment: str = Field(default="", max_length=2000)
    like: int = Field(default=0, ge=0)


class BlogCreate(BlogBase):
    pass


class BlogUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=100)
    content: str | None = Field(default=None, max_length=1000)
    comment: str | None = Field(default=None, max_length=2000)
    like: int | None = Field(default=None, ge=0)


class BlogOut(BlogBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    author_id: int
    created_at: datetime
