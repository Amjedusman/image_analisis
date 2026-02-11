"""
OCR Service for Marketing Image Analysis
Extracts and analyzes text from marketing images using PaddleOCR
"""
from paddleocr import PaddleOCR
from PIL import Image
import numpy as np
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass


@dataclass
class TextRegion:
    """Represents a detected text region in the image"""
    text: str
    confidence: float
    bbox: List[List[float]]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    center: Tuple[float, float]
    area: float
    

class OCRService:
    """Service for extracting and analyzing text from images"""
    
    def __init__(self):
        self._ocr = None
        
    @property
    def ocr(self):
        """Lazy initialization of PaddleOCR"""
        if self._ocr is None:
            self._ocr = PaddleOCR(
                lang="en",
                use_angle_cls=True,
                use_gpu=False,
                show_log=False
            )
        return self._ocr
    
    def extract_text(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extract text from image and return analysis results
        
        Returns:
            Dict containing:
            - text_regions: List of TextRegion objects
            - total_text: Combined text string
            - text_coverage: Percentage of image covered by text
            - text_density: Number of text regions
            - avg_confidence: Average OCR confidence
        """
        # Convert PIL Image to RGB to handle RGBA
        image = image.convert("RGB")
        
        # Convert PIL Image to numpy array
        img_array = np.array(image)
        
        # Get image dimensions
        img_height, img_width = img_array.shape[:2]
        total_image_area = img_width * img_height
        
        # Run OCR
        result = self.ocr.ocr(img_array)
        
        text_regions = []
        total_text_area = 0
        all_text = []
        total_confidence = 0
        
        if result and result[0]:
            for line in result[0]:
                bbox = line[0]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                text = line[1][0]
                confidence = line[1][1]
                
                # Calculate bounding box area
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                width = max(x_coords) - min(x_coords)
                height = max(y_coords) - min(y_coords)
                area = width * height
                
                # Calculate center
                center_x = sum(x_coords) / 4
                center_y = sum(y_coords) / 4
                
                text_region = TextRegion(
                    text=text,
                    confidence=confidence,
                    bbox=bbox,
                    center=(center_x, center_y),
                    area=area
                )
                
                text_regions.append(text_region)
                total_text_area += area
                all_text.append(text)
                total_confidence += confidence
        
        # Calculate metrics
        text_coverage = (total_text_area / total_image_area * 100) if total_image_area > 0 else 0
        avg_confidence = (total_confidence / len(text_regions)) if text_regions else 0
        
        return {
            "text_regions": text_regions,
            "total_text": " ".join(all_text),
            "text_coverage": round(text_coverage, 2),
            "text_density": len(text_regions),
            "avg_confidence": round(avg_confidence, 2),
            "image_dimensions": (img_width, img_height)
        }
    
    def analyze_text_contrast(self, image: Image.Image, text_regions: List[TextRegion]) -> List[Dict[str, Any]]:
        """
        Analyze contrast between text and background for each text region
        
        Returns:
            List of contrast analysis results per region
        """
        img_array = np.array(image.convert("RGB"))
        contrast_results = []
        
        for region in text_regions:
            bbox = region.bbox
            
            # Get bounding box coordinates
            x_coords = [int(point[0]) for point in bbox]
            y_coords = [int(point[1]) for point in bbox]
            
            x_min, x_max = max(0, min(x_coords)), min(img_array.shape[1], max(x_coords))
            y_min, y_max = max(0, min(y_coords)), min(img_array.shape[0], max(y_coords))
            
            # Extract region
            if x_max > x_min and y_max > y_min:
                region_pixels = img_array[y_min:y_max, x_min:x_max]
                
                # Calculate average color (simplified approach)
                avg_color = np.mean(region_pixels, axis=(0, 1))
                
                # Calculate luminance
                luminance = self._calculate_luminance(avg_color)
                
                # Estimate if text is readable (simplified heuristic)
                # Text regions with very dark or very light backgrounds need contrasting text
                is_readable = luminance < 0.3 or luminance > 0.7
                
                contrast_results.append({
                    "text": region.text,
                    "avg_background_color": avg_color.tolist(),
                    "luminance": round(luminance, 3),
                    "estimated_readable": is_readable
                })
        
        return contrast_results
    
    def _calculate_luminance(self, rgb: np.ndarray) -> float:
        """Calculate relative luminance using WCAG formula"""
        rgb_normalized = rgb / 255.0
        
        # Apply gamma correction
        rgb_linear = np.where(
            rgb_normalized <= 0.03928,
            rgb_normalized / 12.92,
            ((rgb_normalized + 0.055) / 1.055) ** 2.4
        )
        
        # Calculate luminance
        luminance = 0.2126 * rgb_linear[0] + 0.7152 * rgb_linear[1] + 0.0722 * rgb_linear[2]
        return luminance
