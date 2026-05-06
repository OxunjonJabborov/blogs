from database import get_db
from models import Author
import security
import jwt

from fastapi.params import Depends
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession as Session

from enums import Roles


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/authors/login")


async def get_current_author(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token yaroqsiz yoki muddati tugagan",
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        author_id: int | None = payload.get("sub")
        if author_id is None:
            raise credentials_exception

    except jwt.InvalidTokenError:
        raise credentials_exception

    author = await db.scalar(select(Author).where(Author.id == int(author_id)))

    if author is None:
        raise credentials_exception
    return author


def role_checker(*allowed_roles: Roles):
    async def checker(author: Author = Depends(get_current_author)):
        allowed_values = {role.value for role in allowed_roles}
        if author.role not in allowed_values:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Ruxsat etilmagan")
        return author
    return checker
