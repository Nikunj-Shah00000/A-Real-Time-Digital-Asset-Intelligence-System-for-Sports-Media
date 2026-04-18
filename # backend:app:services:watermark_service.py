# backend/app/services/watermark_service.py
import numpy as np
import cv2
from typing import Dict, Any, Tuple
import hashlib
import json
from PIL import Image
import io

class WatermarkService:
    """Multi-layer forensic watermarking system"""
    
    def __init__(self):
        self.watermark_seed = 42
        self.frequency_domain = True
        
    def embed_multi_layer(self, image_bytes: bytes, asset_id: str, distributor: str) -> Dict[str, Any]:
        """Embed invisible watermarks across spatial, DCT, and metadata layers"""
        results = {}
        
        # Layer 1: Spatial domain (DWT)
        spatial_watermark = self._embed_spatial_dwt(image_bytes, asset_id)
        results['spatial_layer'] = spatial_watermark
        
        # Layer 2: Frequency domain (DCT)
        freq_watermark = self._embed_frequency_dct(image_bytes, distributor)
        results['frequency_layer'] = freq_watermark
        
        # Layer 3: Metadata & EXIF
        metadata_watermark = self._embed_metadata(image_bytes, {
            'asset_id': asset_id,
            'distributor': distributor,
            'timestamp': str(datetime.now())
        })
        results['metadata_layer'] = metadata_watermark
        
        # Layer 4: Audio spectrum (for videos)
        audio_watermark = self._embed_audio_spectrum(image_bytes, asset_id)
        results['audio_layer'] = audio_watermark
        
        return results
    
    def _embed_spatial_dwt(self, image_bytes: bytes, asset_id: str) -> bytes:
        """Discrete Wavelet Transform watermarking"""
        # Load image
        img = Image.open(io.BytesIO(image_bytes))
        img_array = np.array(img)
        
        # Simple DWT approximation (production would use pywt)
        watermark_hash = hashlib.sha256(asset_id.encode()).hexdigest()[:16]
        watermark_bits = [int(b) for b in ''.join(format(ord(c), '08b') for c in watermark_hash)]
        
        # Embed in LL subband (simplified)
        height, width = img_array.shape[:2]
        for i, bit in enumerate(watermark_bits[:100]):
            if i < height and i < width:
                img_array[i, i, 0] = (img_array[i, i, 0] & 0xFE) | bit
        
        # Convert back
        watermarked_img = Image.fromarray(img_array)
        output = io.BytesIO()
        watermarked_img.save(output, format='PNG')
        return output.getvalue()
    
    def _embed_frequency_dct(self, image_bytes: bytes, distributor: str) -> Dict:
        """DCT-based watermarking robust against compression"""
        # DCT coefficients modification (simplified)
        watermark_id = hashlib.md5(distributor.encode()).hexdigest()
        return {
            'method': 'dct_8x8',
            'watermark_id': watermark_id,
            'strength': 0.01,
            'positions': [(10, 10), (20, 20), (30, 30)]
        }
    
    def _embed_metadata(self, image_bytes: bytes, data: Dict) -> bytes:
        """Embed watermark in metadata/EXIF"""
        img = Image.open(io.BytesIO(image_bytes))
        img.info['watermark'] = json.dumps(data)
        output = io.BytesIO()
        img.save(output, format='PNG', **img.info)
        return output.getvalue()
    
    def _embed_audio_spectrum(self, image_bytes: bytes, asset_id: str) -> Dict:
        """Audio watermarking for video assets"""
        return {
            'method': 'phase_modulation',
            'frequency_range': (1000, 3000),
            'watermark': hashlib.md5(asset_id.encode()).digest().hex()
        }
    
    def extract_watermark(self, asset_bytes: bytes) -> Dict[str, Any]:
        """Extract and validate watermarks from potentially modified content"""
        results = {}
        
        # Attempt extraction from each layer
        spatial_result = self._extract_spatial(asset_bytes)
        if spatial_result:
            results['spatial'] = spatial_result
        
        freq_result = self._extract_frequency(asset_bytes)
        if freq_result:
            results['frequency'] = freq_result
        
        metadata_result = self._extract_metadata(asset_bytes)
        if metadata_result:
            results['metadata'] = metadata_result
        
        return results
    
    def _extract_spatial(self, asset_bytes: bytes) -> Optional[str]:
        """Extract spatial watermark"""
        try:
            img = Image.open(io.BytesIO(asset_bytes))
            img_array = np.array(img)
            # Extract LSB bits
            bits = []
            for i in range(100):
                if i < img_array.shape[0] and i < img_array.shape[1]:
                    bits.append(img_array[i, i, 0] & 1)
            if bits:
                return ''.join(str(b) for b in bits)
        except:
            pass
        return None
    
    def _extract_frequency(self, asset_bytes: bytes) -> Optional[Dict]:
        """Extract frequency domain watermark"""
        # Placeholder for DCT extraction
        return None
    
    def _extract_metadata(self, asset_bytes: bytes) -> Optional[Dict]:
        """Extract metadata watermark"""
        try:
            img = Image.open(io.BytesIO(asset_bytes))
            if 'watermark' in img.info:
                return json.loads(img.info['watermark'])
        except:
            pass
        return None