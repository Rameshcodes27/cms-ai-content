from sqlalchemy import Column, String, Text, DateTime, JSON, Boolean, Integer, func
from datetime import datetime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Content(Base):
    __tablename__ = "content"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True)
    body = Column(Text, nullable=False)
    excerpt = Column(Text)
    author_id = Column(String)
    category = Column(String(100))
    tags = Column(JSON, default=[])
    
    # SEO
    meta_title = Column(String(255))
    meta_description = Column(String(255))
    keywords = Column(JSON, default=[])
    
    # Status
    status = Column(String(20), default="draft")  # draft, published, archived
    published_at = Column(DateTime)
    
    # Engagement
    views = Column(Integer, default=0)
    engagement_score = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'body': self.body,
            'excerpt': self.excerpt,
            'author_id': self.author_id,
            'category': self.category,
            'tags': self.tags,
            'meta_title': self.meta_title,
            'meta_description': self.meta_description,
            'keywords': self.keywords,
            'status': self.status,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'views': self.views,
            'engagement_score': self.engagement_score,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
