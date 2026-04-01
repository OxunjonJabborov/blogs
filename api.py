from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from schemas import BlogCreate, BlogOut, BlogUpdate, AuthorCreate, AuthorOut
from database import Base, get_db, engine
from models import Blog, Author



Base.metadata.create_all(bind=engine)
api_router = APIRouter(prefix="/api/blogs")

@api_router.post("/authors", response_model=AuthorOut)
def create_author(author_in: AuthorCreate, db = Depends(get_db)):
    author = Author(**author_in.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author

@api_router.post("/", response_model=BlogOut)
def create_blog(blog_in: BlogCreate, db = Depends(get_db)):
    stmt = select(Author).where(Author.id == blog_in.author_id)
    author = db.scalar(stmt)
    
    if not author:
        raise HTTPException(status_code=404, detail=f"{blog_in.author_id} idli muallif topilmadi...")
    
    blog = Blog(**blog_in.model_dump())
    db.add(blog)
    db.commit()
    db.refresh(blog)
    return blog

@api_router.delete("/{blog_id}")
def delete_blog(blog_id: int, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    db.delete(blog)
    db.commit()
    
    return {"detail": f"{blog_id} raqamli blog o'chirildi..."}

@api_router.put("/{blog_id}", response_model=BlogOut)
def update_blog(blog_id: int, blog_in: BlogUpdate, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    blog.title = blog_in.title
    blog.content = blog_in.content
    
    db.add(blog)
    db.commit()
    db.refresh(blog)
    
    return blog

@api_router.get("/", response_model=list[BlogOut])
def get_blogs(db = Depends(get_db)):
    stmt = select(Blog)
    blogs = db.scalars(stmt).all()
    
    if not blogs:
        raise HTTPException(status_code=404, detail="Bloglar topilmadi...")
    
    return blogs

@api_router.get("/id/{blog_id}", response_model=BlogOut)
def get_blog(blog_id: int, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.id == blog_id)
    blog = db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_id} raqamli blog topilmadi...")
    
    return blog

@api_router.get("/title/{blog_title}", response_model=BlogOut)
def find_blog_by_title(blog_title: str, db = Depends(get_db)):
    stmt = select(Blog).where(Blog.title.ilike(f"%{blog_title}%"))
    blog = db.scalar(stmt)
    
    if not blog:
        raise HTTPException(status_code=404, detail=f"{blog_title} nomli blog topilmadi...")
    
    return blog
