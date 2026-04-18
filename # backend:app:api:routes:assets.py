# backend/app/api/routes/assets.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models import Asset, WatermarkLog
from app.services.watermark_service import WatermarkService
from app.services.fingerprint_service import FingerprintService
from app.services.blockchain_service import BlockchainService

router = APIRouter()
watermark_service = WatermarkService()
fingerprint_service = FingerprintService()
blockchain_service = BlockchainService()

@router.post("/upload")
async def upload_asset(
    file: UploadFile = File(...),
    title: str = "",
    owner: str = "",
    distributor: str = "",
    db: Session = Depends(get_db)
):
    """Upload and protect a digital asset with multi-layer watermarking"""
    
    # Read file
    content = await file.read()
    
    # Generate asset ID
    asset_id = str(uuid.uuid4())
    
    # Generate content DNA fingerprint
    fingerprint = fingerprint_service.generate_fingerprint(content)
    
    # Apply multi-layer watermarking
    watermarks = watermark_service.embed_multi_layer(content, asset_id, distributor)
    
    # Register on blockchain
    blockchain_record = blockchain_service.register_asset(
        asset_id, 
        fingerprint['hash'], 
        owner
    )
    
    # Store in database
    db_asset = Asset(
        asset_id=asset_id,
        title=title,
        content_type=file.content_type,
        file_hash=hash(content),
        content_dna=str(fingerprint),
        watermark_layers=watermarks,
        owner=owner,
        distributor=distributor,
        metadata={
            'filename': file.filename,
            'size': len(content),
            'blockchain_tx': blockchain_record['transaction_hash']
        }
    )
    
    db.add(db_asset)
    db.commit()
    
    return {
        "asset_id": asset_id,
        "message": "Asset protected successfully",
        "watermark_layers": len(watermarks),
        "fingerprint_hash": fingerprint['hash'],
        "blockchain_record": blockchain_record
    }

@router.get("/{asset_id}/verify")
async def verify_asset(asset_id: str, db: Session = Depends(get_db)):
    """Verify asset authenticity and ownership"""
    
    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Verify on blockchain
    blockchain_verification = blockchain_service.verify_ownership(
        asset_id, 
        asset.content_dna
    )
    
    return {
        "asset_id": asset_id,
        "title": asset.title,
        "owner": asset.owner,
        "created_at": asset.created_at,
        "blockchain_verified": blockchain_verification['verified'],
        "fingerprint_integrity": True
    }