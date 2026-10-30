import shutil

from config import UPLOAD_FOLDER, UPLOAD_URL
from email_service import send_welcome_email
import security

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm

from enums import Roles
from database import get_db
from models import Author
from dependencies import get_current_author, role_checker
from schemas.authors import AuthorOut, AuthorCreate, Token


authors_router = APIRouter(prefix="/api/authors")


ALLOWED_AVATAR_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}


def save_avatar(file: UploadFile, author_id: int) -> str:
    """Faylni diskka yozadi va uning statik URL manzilini qaytaradi."""
    filename = file.filename or ""
    file_extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if file_extension not in ALLOWED_AVATAR_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Avatar faqat rasm bo'lishi mumkin (jpg, png, gif, webp)")
    avatar_name = f"{author_id}_avatar.{file_extension}"
    with open(f"{UPLOAD_FOLDER}/{avatar_name}", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return f"{UPLOAD_URL}/{avatar_name}"


@authors_router.post("/", response_model=AuthorOut)
async def create_author(bg_tasks: BackgroundTasks, author_in: AuthorCreate, db: AsyncSession = Depends(get_db)):
    author = await db.scalar(select(Author).where(Author.username == author_in.username))
    if author:
        raise HTTPException(status_code=400, detail="Bunday muallif allaqachon mavjud...")

    author = await db.scalar(select(Author).where(Author.email == author_in.email))
    if author:
        raise HTTPException(status_code=400, detail="Bu email bilan muallif allaqachon mavjud...")

    user_dict = author_in.model_dump()
    hashed_password = security.get_password_hash(user_dict.pop("password"))

    author = Author(**user_dict, hashed_password=hashed_password)
    db.add(author)
    await db.commit()
    await db.refresh(author)
    bg_tasks.add_task(send_welcome_email, author.email)
    return author


@authors_router.post('/upload_avatar/')
async def upload_avatar(
    file: UploadFile = File(...),
    current_author: Author = Depends(get_current_author),
    db: AsyncSession = Depends(get_db),
):
    avatar_url = save_avatar(file, current_author.id)

    current_author.author_avatar = avatar_url
    db.add(current_author)
    await db.commit()
    await db.refresh(current_author)
    return {"detail": "Avatar muvaffaqiyatli yuklandi...", "avatar_url": avatar_url}


@authors_router.post('/login', response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    author = await db.scalar(select(Author).where(Author.username == form.username))
    if not author:
        raise HTTPException(status_code=400, detail="Bunday muallif mavjud emas...")

    if not security.verify_password(form.password, author.hashed_password):
        raise HTTPException(status_code=400, detail="Noto'g'ri username yoki parol kiritidi...")

    access_token = security.create_access_token(data={"sub": str(author.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@authors_router.get("/me", response_model=AuthorOut)
async def read_current_author(current_author: Author = Depends(get_current_author)):
    return current_author


@authors_router.get("/", response_model=list[AuthorOut])
async def get_authors(db: AsyncSession = Depends(get_db)):
    stmt = select(Author)
    result = await db.scalars(stmt)
    return result.all()


@authors_router.get("/admin-only", dependencies=[Depends(role_checker(Roles.ADMIN))])
async def admin_panel():
    return {"msg": "Admin kirildi"}


@authors_router.get("/user-or-admin")
async def user_or_admin_panel(user: Author = Depends(role_checker(Roles.ADMIN, Roles.USER))):
    return {"msg": f"{user.username} kirildi"}


@authors_router.put("/update_role/{author_id}", dependencies=[Depends(role_checker(Roles.ADMIN))])
async def update_user_role(
    author_id: int,
    new_role: Roles,
    db: AsyncSession = Depends(get_db),
):
    author = await db.get(Author, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi...")

    author.role = new_role.value
    db.add(author)
    await db.commit()
    await db.refresh(author)
    return {"msg": f"{author.username} ning roli {new_role.value} ga o'zgartirildi"}
