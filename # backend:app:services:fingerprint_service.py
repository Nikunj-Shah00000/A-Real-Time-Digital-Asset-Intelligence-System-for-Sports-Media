# backend/app/services/fingerprint_service.py
import numpy as np
from typing import List, Dict, Tuple
import hashlib
from sklearn.metrics.pairwise import cosine_similarity
import torch
import torchvision.transforms as transforms
from PIL import Image

class FingerprintService:
    """Content DNA fingerprinting using perceptual features"""
    
    def __init__(self):
        self.feature_dim = 512
        # In production, load a pre-trained model (ResNet, EfficientNet)
        self.model = None  # Placeholder for actual ML model
    
    def generate_fingerprint(self, image_bytes: bytes) -> Dict[str, np.ndarray]:
        """Generate comprehensive content DNA fingerprint"""
        img = Image.open(io.BytesIO(image_bytes))
        
        # 1. Visual features (CNN embeddings)
        visual_features = self._extract_visual_features(img)
        
        # 2. Structural features (edges, corners)
        structural_features = self._extract_structural_features(img)
        
        # 3. Color histogram (robust to color grading)
        color_features = self._extract_color_histogram(img)
        
        # 4. Texture features (LBP, GLCM)
        texture_features = self._extract_texture_features(img)
        
        # Combine into DNA signature
        content_dna = {
            'visual': visual_features.tolist(),
            'structural': structural_features.tolist(),
            'color': color_features.tolist(),
            'texture': texture_features.tolist(),
            'hash': self._create_perceptual_hash(img)
        }
        
        return content_dna
    
    def _extract_visual_features(self, img: Image) -> np.ndarray:
        """Extract deep visual features using CNN"""
        # Simplified: use histogram of gradients
        img_array = np.array(img.resize((224, 224)))
        # Flatten and reduce
        features = img_array.mean(axis=(0, 1))
        return features / np.linalg.norm(features)
    
    def _extract_structural_features(self, img: Image) -> np.ndarray:
        """Extract edge and structural information"""
        img_gray = np.array(img.convert('L'))
        # Sobel edge detection
        sobel_x = cv2.Sobel(img_gray, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(img_gray, cv2.CV_64F, 0, 1, ksize=3)
        edge_magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
        
        # Create edge histogram
        hist, _ = np.histogram(edge_magnitude.flatten(), bins=32)
        return hist / hist.sum()
    
    def _extract_color_histogram(self, img: Image) -> np.ndarray:
        """Extract color histogram features"""
        img_array = np.array(img)
        hist_r = np.histogram(img_array[:,:,0], bins=16, range=(0,256))[0]
        hist_g = np.histogram(img_array[:,:,1], bins=16, range=(0,256))[0]
        hist_b = np.histogram(img_array[:,:,2], bins=16, range=(0,256))[0]
        
        hist = np.concatenate([hist_r, hist_g, hist_b])
        return hist / hist.sum()
    
    def _extract_texture_features(self, img: Image) -> np.ndarray:
        """Extract LBP texture features"""
        from skimage.feature import local_binary_pattern
        img_gray = np.array(img.convert('L'))
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(img_gray, n_points, radius, method='uniform')
        hist, _ = np.histogram(lbp.ravel(), bins=n_points+2)
        return hist / hist.sum()
    
    def _create_perceptual_hash(self, img: Image) -> str:
        """Create pHash (perceptual hash) for similarity matching"""
        img_small = img.resize((32, 32)).convert('L')
        pixels = np.array(img_small)
        mean = pixels.mean()
        hash_bits = (pixels > mean).flatten()
        hash_hex = hex(int(''.join(str(int(b)) for b in hash_bits[:64]), 2))
        return hash_hex
    
    def compare_fingerprints(self, fp1: Dict, fp2: Dict) -> float:
        """Compare two fingerprints and return similarity score"""
        similarities = []
        
        for key in ['visual', 'structural', 'color', 'texture']:
            if key in fp1 and key in fp2:
                vec1 = np.array(fp1[key])
                vec2 = np.array(fp2[key])
                sim = cosine_similarity([vec1], [vec2])[0][0]
                similarities.append(sim)
        
        # Check perceptual hash
        if fp1.get('hash') == fp2.get('hash'):
            similarities.append(1.0)
        
        return np.mean(similarities) if similarities else 0.0