from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime, timezone

from app.database import Base

class Card(Base):
    """Model for storing listings"""
    __tablename__ = 'listings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Identification data
    article_number = Column(String(100), nullable=False, comment='Target article number')
    search_query = Column(String(255), nullable=False, comment='Search query')
    
    # Listing data
    title = Column(Text, nullable=False, comment='Listing title')
    price = Column(Float, nullable=True, comment='Product price')
    location = Column(String(255), nullable=True, comment='City or region')
    condition = Column(String(100), nullable=True, comment='Product condition (new/used)')
    url = Column(Text, unique=True, nullable=False, comment='Link to the listing')
    
    # Metadata
    price_rank = Column(Integer, nullable=True, comment='Price rank among selected listings')
    checked_at = Column(DateTime, default=datetime.now(timezone.utc), comment='Date and time of check')
    
    def __repr__(self):
        return f"<Listing(article='{self.article_number}', price={self.price}, location='{self.location}', title='{self.title}', url='{self.url}')>"