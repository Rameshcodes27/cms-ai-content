from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
import uuid
from models.Content import Content
from database import get_db

router = APIRouter()

class ContentCreate(BaseModel):
    title: str
    body: str
    excerpt: str = None
    category: str = None
    tags: list = []
    meta_title: str = None
    meta_description: str = None

class ContentUpdate(BaseModel):
    title: str = None
    body: str = None
    excerpt: str = None
    category: str = None
    tags: list = None
    status: str = None
    meta_title: str = None
    meta_description: str = None

@router.get("/")
async def get_content(
    skip: int = 0,
    limit: int = 20,
    status: str = "published",
    db: Session = Depends(get_db)
):
    """Get all content with pagination"""
    query = db.query(Content)
    
    if status:
        query = query.filter(Content.status == status)
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    
    return {
        "items": [item.to_dict() for item in items],
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{content_id}")
async def get_content_by_id(content_id: str, db: Session = Depends(get_db)):
    """Get single content by ID"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Increment views
    content.views += 1
    db.commit()
    
    return content.to_dict()

@router.post("/")
async def create_content(
    content_data: ContentCreate,
    db: Session = Depends(get_db)
):
    """Create new content"""
    # Generate slug from title
    slug = content_data.title.lower().replace(" ", "-")
    
    content = Content(
        id=str(uuid.uuid4()),
        title=content_data.title,
        slug=slug,
        body=content_data.body,
        excerpt=content_data.excerpt,
        category=content_data.category,
        tags=content_data.tags,
        meta_title=content_data.meta_title,
        meta_description=content_data.meta_description,
        status="draft"
    )
    
    db.add(content)
    db.commit()
    db.refresh(content)
    
    return content.to_dict()

@router.put("/{content_id}")
async def update_content(
    content_id: str,
    content_data: ContentUpdate,
    db: Session = Depends(get_db)
):
    """Update content"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    update_data = content_data.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(content, field, value)
    
    content.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(content)
    
    return content.to_dict()

@router.delete("/{content_id}")
async def delete_content(content_id: str, db: Session = Depends(get_db)):
    """Delete content"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    db.delete(content)
    db.commit()
    
    return {"message": "Content deleted successfully"}

@router.post("/{content_id}/publish")
async def publish_content(content_id: str, db: Session = Depends(get_db)):
    """Publish content"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content.status = "published"
    content.published_at = datetime.utcnow()
    db.commit()
    db.refresh(content)
    
    return content.to_dict()

@router.post("/{content_id}/archive")
async def archive_content(content_id: str, db: Session = Depends(get_db)):
    """Archive content"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content.status = "archived"
    db.commit()
    db.refresh(content)
    
    return content.to_dict()
