from pydantic import BaseModel, ConfigDict, Field

from enums import Roles


class AuthorBase(BaseModel):
    first_name: str = Field(max_length=50, examples=["Ali"])
    last_name: str = Field(max_length=50, examples=["Valiyev"])
    role: str = Field(default=Roles.USER.value)


class AuthorCreate(AuthorBase):
    username: str = Field(min_length=3, max_length=50, examples=["Ali"])
    password: str = Field(min_length=6, max_length=50)
    email: str = Field(max_length=100, examples=["ali@example.com"])


class AuthorOut(AuthorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    author_avatar: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str
