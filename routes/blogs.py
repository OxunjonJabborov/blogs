from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession as Session
from fastapi import Depends, HTTPException, APIRouter

from enums import Roles
from models import Blog, Author
from dependencies import get_current_author
from database import get_db
from schemas.blogs import BlogCreate, BlogOut, BlogUpdate

blogs_router = APIRouter(prefix="/api/blogs")


def ensure_blog_owner_or_admin(blog: Blog, author: Author) -> None:
    if blog.author_id != author.id and author.role != Roles.ADMIN.value:
        raise HTTPException(status_code=403, detail="Bu blogni o'zgartirishga ruxsat yo'q")


@blogs_router.post("/", response_model=BlogOut)
async def create_blog(blog_in: BlogCreate, db: Session = Depends(get_db), author: Author = Depends(get_current_author)):
    blog = Blog(**blog_in.model_dump(), author_id=author.id)
    db.add(blog)
    await db.commit()
    await db.refresh(blog)
    return blog


@blogs_router.delete("/{blog_id}")
async def delete_blog(
    blog_id: int,
    db: Session = Depends(get_db),
    author: Author = Depends(get_current_author),
):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)

    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")

    ensure_blog_owner_or_admin(blog, author)
    await db.delete(blog)
    await db.commit()

    return {"detail": f"{blog_id} raqamli blog o'chirildi..."}


@blogs_router.put("/{blog_id}", response_model=BlogOut)
async def update_blog(
    blog_id: int,
    blog_in: BlogUpdate,
    db: Session = Depends(get_db),
    author: Author = Depends(get_current_author),
):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)

    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")

    ensure_blog_owner_or_admin(blog, author)
    update_data = blog_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(blog, field, value)

    db.add(blog)
    await db.commit()
    await db.refresh(blog)

    return blog


@blogs_router.get("/", response_model=list[BlogOut])
async def get_blogs(db: Session = Depends(get_db)):
    stmt = select(Blog)
    result = await db.scalars(stmt)
    return result.all()


@blogs_router.get("/id/{blog_id}", response_model=BlogOut)
async def get_blog(blog_id: int, db: Session = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = await db.scalar(stmt)

    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")

    return blog


@blogs_router.get("/title/{blog_title}", response_model=BlogOut)
async def find_blog_by_title(blog_title: str, db: Session = Depends(get_db)):
    stmt = select(Blog).where(Blog.title.ilike(f"%{blog_title}%"))
    blog = await db.scalar(stmt)

    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_title} nomli blog topilmadi...")

    return blog
