import shutil

from config import UPLOAD_FOLDER
from email_service import send_welcome_email
import security

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession as Session
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm


from enums import Roles
from database import get_db
from models import Author
from dependencies import get_current_author, role_checker
from schemas.authors import AuthorOut, AuthorCreate, Token


authors_router = APIRouter(prefix="/api/authors")


@authors_router.post("/", response_model=AuthorOut)
async def create_author(bg_tasks: BackgroundTasks, author_in: AuthorCreate, db: Session = Depends(get_db)):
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
    bg_tasks.add_task(send_welcome_email, f"{author.email}")
    return author


@authors_router.post('/upload_avatar/')
async def upload_avatar(
    file: UploadFile = File(...),
    current_author: Author = Depends(get_current_author),
    db: Session = Depends(get_db),
):
    filename = file.filename or ""
    file_extension = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
    file_location = f"{UPLOAD_FOLDER}/{current_author.id}_avatar.{file_extension}"
    static_location = f"/uploads/{current_author.id}_avatar.{file_extension}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    current_author.author_avatar = static_location
    db.add(current_author)
    await db.commit()
    await db.refresh(current_author)
    return {"detail": "Avatar muvaffaqiyatli yuklandi...", "avatar_url": static_location}


@authors_router.post('/login', response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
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
async def get_authors(db: Session = Depends(get_db)):
    stmt = select(Author)
    result = await db.scalars(stmt)
    return result.all()


@authors_router.get("/admin-only")
async def admin_panel(user: Author = Depends(role_checker(Roles.ADMIN))):
    return {"msg": "Admin kirildi"}


@authors_router.get("/user-or-admin")
async def user_or_admin_panel(user: Author = Depends(role_checker(Roles.ADMIN, Roles.USER))):
    return {"msg": f"{user.username} kirildi"}


@authors_router.put("/update_role/{author_id}")
async def update_user_role(
    author_id: int,
    new_role: Roles,
    db: Session = Depends(get_db),
    current_author: Author = Depends(role_checker(Roles.ADMIN)),
):
    author = await db.scalar(select(Author).where(Author.id == author_id))
    if not author:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi...")

    author.role = new_role.value
    db.add(author)
    await db.commit()
    await db.refresh(author)
    return {"msg": f"{author.username} ning roli {new_role.value} ga o'zgartirildi"}
