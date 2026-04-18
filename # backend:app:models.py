# backend/app/models.py
from sqlalchemy import Column, String, DateTime, Float, Integer, JSON, Text, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base
import uuid

class Asset(Base):
    __tablename__ = "assets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asset_id = Column(String(100), unique=True, index=True)
    title = Column(String(500))
    content_type = Column(String(50))  # video, image, audio
    file_hash = Column(String(256))
    content_dna = Column(Text)  # JSON string of perceptual features
    watermark_layers = Column(JSON)  # Multi-layer watermark data
    owner = Column(String(200))
    distributor = Column(String(200))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
    metadata = Column(JSON, default=dict)
    
    # Indexes
    __table_args__ = (
        Index('idx_asset_hash', 'file_hash'),
        Index('idx_asset_owner', 'owner'),
    )

class Infringement(Base):
    __tablename__ = "infringements"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asset_id = Column(String(100), index=True)
    platform = Column(String(50))  # youtube, twitter, instagram, telegram
    url = Column(Text)
    similarity_score = Column(Float)
    detection_method = Column(String(50))  # watermark, dna, ai_meme
    status = Column(String(20), default="detected")  # detected, processing, takedown_sent, resolved
    takedown_id = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    evidence = Column(JSON, default=dict)

class WatermarkLog(Base):
    __tablename__ = "watermark_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    asset_id = Column(String(100), index=True)
    watermark_type = Column(String(50))
    embed_location = Column(String(200))
    extraction_success = Column(Boolean)
    metadata = Column(JSON)

class AttributionRecord(Base):
    __tablename__ = "attribution_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    leak_asset_id = Column(String(100))
    source_partner = Column(String(200))
    confidence = Column(Float)
    evidence = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())