from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

import security
from database import get_db
from enums import Roles
from models import Author


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/authors/login")


async def get_current_author(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    author_id = security.decode_access_token(token)
    author = await db.get(Author, author_id) if author_id is not None else None

    if author is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token yaroqsiz yoki muddati tugagan",
        )
    return author


def role_checker(*allowed_roles: Roles):
    async def checker(author: Author = Depends(get_current_author)):
        allowed_values = {role.value for role in allowed_roles}
        if author.role not in allowed_values:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Ruxsat etilmagan")
        return author
    return checker
