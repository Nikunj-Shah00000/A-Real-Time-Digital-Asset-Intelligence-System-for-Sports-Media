# backend/app/api/routes/infringements.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import datetime

from app.core.database import get_db
from app.models import Infringement, Asset
from app.services.takedown_service import TakedownService
from app.services.fingerprint_service import FingerprintService

router = APIRouter()
takedown_service = TakedownService()
fingerprint_service = FingerprintService()

@router.post("/detect")
async def detect_infringement(
    url: str,
    asset_id: str,
    platform: str,
    db: Session = Depends(get_db)
):
    """Detect and process potential infringement"""
    
    # Get original asset
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Fetch content from URL and compare fingerprints
    # (Simplified - would actually download and analyze)
    similarity_score = 0.95  # Placeholder
    
    if similarity_score > 0.8:  # Threshold for infringement
        # Create infringement record
        infringement = Infringement(
            asset_id=asset_id,
            platform=platform,
            url=url,
            similarity_score=similarity_score,
            detection_method="content_dna",
            status="detected"
        )
        db.add(infringement)
        db.commit()
        
        # Auto-submit takedown
        takedown_result = await takedown_service.submit_takedown({
            'asset_id': asset_id,
            'platform': platform,
            'url': url,
            'detection_method': 'content_dna'
        })
        
        infringement.takedown_id = takedown_result['takedown_id']
        infringement.status = "takedown_sent"
        db.commit()
        
        return {
            "infringement_id": infringement.id,
            "similarity_score": similarity_score,
            "takedown_submitted": True,
            "takedown_id": takedown_result['takedown_id']
        }
    
    return {"infringement_detected": False, "similarity_score": similarity_score}

@router.get("/active")
async def get_active_infringements(db: Session = Depends(get_db)):
    """Get all active infringements"""
    infringements = db.query(Infringement).filter(
        Infringement.status.in_(['detected', 'processing', 'takedown_sent'])
    ).all()
    
    return {
        "count": len(infringements),
        "infringements": [
            {
                "id": str(i.id),
                "asset_id": i.asset_id,
                "platform": i.platform,
                "url": i.url,
                "similarity": i.similarity_score,
                "status": i.status,
                "detected_at": i.created_at
            }
            for i in infringements
        ]
    }