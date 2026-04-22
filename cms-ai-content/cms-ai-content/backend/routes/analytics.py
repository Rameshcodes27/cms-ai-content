from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from models.Content import Content
from database import get_db

router = APIRouter()

@router.get("/content/{content_id}")
async def get_content_analytics(content_id: str, db: Session = Depends(get_db)):
    """Get analytics for specific content"""
    content = db.query(Content).filter(Content.id == content_id).first()
    
    if not content:
        return {"error": "Content not found"}, 404
    
    return {
        "id": content.id,
        "title": content.title,
        "views": content.views,
        "engagement_score": content.engagement_score,
        "category": content.category,
        "published_at": content.published_at.isoformat() if content.published_at else None,
        "days_published": (datetime.utcnow() - content.published_at).days if content.published_at else 0,
        "metrics": {
            "avg_views_per_day": content.views / max(1, (datetime.utcnow() - content.published_at).days) if content.published_at else 0,
            "engagement_rate": (content.engagement_score / max(1, content.views) * 100) if content.views > 0 else 0
        }
    }

@router.get("/dashboard")
async def get_dashboard_analytics(db: Session = Depends(get_db)):
    """Get overall dashboard analytics"""
    # Total content
    total_content = db.query(func.count(Content.id)).scalar()
    
    # Published content
    published_content = db.query(func.count(Content.id)).filter(
        Content.status == "published"
    ).scalar()
    
    # Total views
    total_views = db.query(func.sum(Content.views)).scalar() or 0
    
    # Avg engagement
    avg_engagement = db.query(func.avg(Content.engagement_score)).scalar() or 0
    
    # Content by category
    categories = db.query(
        Content.category,
        func.count(Content.id).label("count")
    ).group_by(Content.category).all()
    
    # Top performing content (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    top_content = db.query(Content).filter(
        Content.published_at >= seven_days_ago
    ).order_by(Content.views.desc()).limit(5).all()
    
    return {
        "summary": {
            "total_content": total_content,
            "published_content": published_content,
            "total_views": total_views,
            "avg_engagement_score": float(avg_engagement)
        },
        "categories": [
            {"category": cat[0], "count": cat[1]} for cat in categories
        ],
        "top_content": [
            {
                "id": content.id,
                "title": content.title,
                "views": content.views,
                "engagement_score": content.engagement_score
            }
            for content in top_content
        ]
    }

@router.get("/trending")
async def get_trending_content(days: int = 7, limit: int = 10, db: Session = Depends(get_db)):
    """Get trending content"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    trending = db.query(Content).filter(
        Content.published_at >= cutoff_date,
        Content.status == "published"
    ).order_by(Content.views.desc()).limit(limit).all()
    
    return [
        {
            "id": content.id,
            "title": content.title,
            "category": content.category,
            "views": content.views,
            "engagement_score": content.engagement_score,
            "published_at": content.published_at.isoformat()
        }
        for content in trending
    ]

@router.get("/search/{query}")
async def search_content(query: str, db: Session = Depends(get_db)):
    """Search content"""
    results = db.query(Content).filter(
        (Content.title.ilike(f"%{query}%")) |
        (Content.body.ilike(f"%{query}%")) |
        (Content.tags.contains([query]))
    ).all()
    
    return [result.to_dict() for result in results]
