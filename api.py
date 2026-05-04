import shutil

from email_service import send_welcome_email

import security
import jwt

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession as Session
from fastapi import APIRouter, HTTPException, Depends, status, BackgroundTasks, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer


from schemas import BlogCreate, BlogOut, BlogUpdate, AuthorCreate, AuthorOut, Token
from database import get_db
from models import Blog, Author


api_router = APIRouter(prefix="/api")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/authors/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exeption = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token yaroqsiz yoki muddati tugagan",
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        user_id: int | None = payload.get("sub")
        if user_id is None:
            raise credentials_exeption
    except jwt.InvalidTokenError:
        raise credentials_exeption
    
    user = await db.scalar(select(Author).where(Author.id == int(user_id)))
    
    if user is None:
        raise credentials_exeption
    return user

@api_router.post("/authors", response_model=AuthorOut)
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

@api_router.post('/authors/upload_avatar/')
async def upload_avatar(file: UploadFile = File(...), current_author: Author = Depends(get_current_user), db: Session = Depends(get_db)):
    from main import UPLOAD_FOLDER
    file_extension = file.filename.split(".")[-1] # type: ignore
    file_location = f"{UPLOAD_FOLDER}/{current_author.id}_avatar.{file_extension}"
    static_location = f"static/{current_author.id}_avatar.{file_extension}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    current_author.author_avatar = static_location
    db.add(current_author)
    await db.commit()
    await db.refresh(current_author)
    return {"detail": "Avatar muvaffaqiyatli yuklandi...", "avatar_url": static_location}

@api_router.post('/authors/login', response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    author = await db.scalar(select(Author).where(Author.username == form.username))
    if not author:
        raise HTTPException(status_code=400, detail="Bunday muallif mavjud emas...")

    if not security.verify_password(form.password, author.hashed_password):
        raise HTTPException(status_code=400, detail="Noto'g'ri username yoki parol kiritidi...")

    access_token = security.create_access_token(data={"sub": str(author.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/authors/me", response_model=AuthorOut)
async def get_current_author(current_user: Author = Depends(get_current_user)):
    return current_user

@api_router.post("/blogs", response_model=BlogOut)
async def create_blog(blog_in: BlogCreate, db:Session = Depends(get_db), user: Author = Depends(get_current_user)):
    stmt = select(Author).where(Author.id == blog_in.author_id)
    author = await db.scalar(stmt)
    
    if not author:
        raise HTTPException(status_code=404, detail=f"{blog_in.author_id} idli muallif topilmadi...")
    
    blog = Blog(**blog_in.model_dump(), author_id=user.id)
    db.add(blog)
    await db.commit()
    await db.refresh(blog)
    return blog

@api_router.delete("/blogs/{blog_id}")
async def delete_blog(blog_id: int, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    db.delete(blog)
    await db.commit()
    
    return {"detail": f"{blog_id} raqamli blog o'chirildi..."}

@api_router.put("/blogs/{blog_id}", response_model=BlogOut)
async def update_blog(blog_id: int, blog_in: BlogUpdate, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    blog.title = blog_in.title
    blog.content = blog_in.content
    
    db.add(blog)
    await db.commit()
    await db.refresh(blog)
    
    return blog

@api_router.get("/authors", response_model=list[AuthorOut])
async def get_authors(db = Depends(get_db)):
    stmt = select(Author)
    result = await db.scalars(stmt)
    authors = list(result)
    
    if not authors:
        raise HTTPException(status_code=404, detail="Mualliflar topilmadi...")
    
    return authors

@api_router.get("/blogs", response_model=list[BlogOut])
async def get_blogs(db = Depends(get_db)):
    stmt = select(Blog)
    blogs = await db.scalars(stmt).all()
    
    if not blogs:
        raise HTTPException(status_code=404, detail="Bloglar topilmadi...")
    
    return blogs

@api_router.get("/blogs/id/{blog_id}", response_model=BlogOut)
async def get_blog(blog_id: int, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    return blog

@api_router.get("/blogs/title/{blog_title}", response_model=BlogOut)
async def find_blog_by_title(blog_title: str, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.title.ilike(f"%{blog_title}%"))
    blog = await db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_title} nomli blog topilmadi...")
    
    return blog