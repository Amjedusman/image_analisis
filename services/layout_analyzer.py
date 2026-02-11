"""
Layout Analyzer Service for Marketing Image Analysis
Analyzes visual layout, spacing, and element distribution
"""
from PIL import Image
import numpy as np
from typing import Dict, List, Any, Tuple
import cv2


class LayoutAnalyzer:
    """Service for analyzing layout and spacing in marketing images"""
    
    def __init__(self):
        self.grid_size = 3  # 3x3 grid for region analysis
    
    def analyze_layout(self, image: Image.Image, text_regions: List[Any] = None) -> Dict[str, Any]:
        """
        Perform comprehensive layout analysis
        
        Args:
            image: PIL Image to analyze
            text_regions: Optional list of detected text regions
            
        Returns:
            Dict containing layout analysis results
        """
        # Analyze visual balance
        balance_info = self._analyze_balance(image)
        
        # Analyze spacing and margins
        spacing_info = self._analyze_spacing(image)
        
        # Analyze element distribution
        distribution_info = self._analyze_distribution(image, text_regions)
        
        # Analyze visual hierarchy (based on regions of interest)
        hierarchy_info = self._analyze_hierarchy(image)
        
        # Analyze edge/margin usage
        margin_info = self._analyze_margins(image)
        
        return {
            "balance": balance_info,
            "spacing": spacing_info,
            "distribution": distribution_info,
            "hierarchy": hierarchy_info,
            "margins": margin_info
        }
    
    def _analyze_balance(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze visual balance between left/right and top/bottom"""
        img_gray = np.array(image.convert("L"))
        height, width = img_gray.shape
        
        # Split image into quadrants
        mid_x, mid_y = width // 2, height // 2
        
        left = img_gray[:, :mid_x]
        right = img_gray[:, mid_x:]
        top = img_gray[:mid_y, :]
        bottom = img_gray[mid_y:, :]
        
        # Calculate visual weight using standard deviation (higher = more content)
        left_weight = np.std(left)
        right_weight = np.std(right)
        top_weight = np.std(top)
        bottom_weight = np.std(bottom)
        
        # Calculate balance ratios
        h_balance = min(left_weight, right_weight) / max(left_weight, right_weight) if max(left_weight, right_weight) > 0 else 1
        v_balance = min(top_weight, bottom_weight) / max(top_weight, bottom_weight) if max(top_weight, bottom_weight) > 0 else 1
        
        # Determine balance quality
        overall_balance = (h_balance + v_balance) / 2
        
        if overall_balance > 0.8:
            quality = "well-balanced"
        elif overall_balance > 0.6:
            quality = "slightly unbalanced"
        else:
            quality = "unbalanced"
        
        return {
            "horizontal_balance": round(h_balance, 2),
            "vertical_balance": round(v_balance, 2),
            "overall_balance": round(overall_balance, 2),
            "quality": quality,
            "heavier_side": "left" if left_weight > right_weight else "right",
            "heavier_vertical": "top" if top_weight > bottom_weight else "bottom"
        }
    
    def _analyze_spacing(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze spacing consistency using edge detection"""
        img_array = np.array(image.convert("RGB"))
        img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Apply edge detection
        edges = cv2.Canny(img_gray, 50, 150)
        
        # Calculate edge density in different regions
        height, width = edges.shape
        
        # Divide into 3x3 grid
        cell_h, cell_w = height // 3, width // 3
        densities = []
        
        for i in range(3):
            for j in range(3):
                cell = edges[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                density = np.mean(cell > 0) * 100
                densities.append(density)
        
        # Calculate consistency
        density_std = np.std(densities)
        avg_density = np.mean(densities)
        
        if density_std < 10:
            consistency = "very consistent"
        elif density_std < 20:
            consistency = "moderately consistent"
        else:
            consistency = "inconsistent"
        
        # Identify overcrowded and sparse regions
        overcrowded = [i for i, d in enumerate(densities) if d > avg_density * 1.5]
        sparse = [i for i, d in enumerate(densities) if d < avg_density * 0.5]
        
        return {
            "consistency": consistency,
            "density_variation": round(density_std, 2),
            "avg_density": round(avg_density, 2),
            "overcrowded_regions": overcrowded,
            "sparse_regions": sparse,
            "grid_densities": [round(d, 2) for d in densities]
        }
    
    def _analyze_distribution(self, image: Image.Image, text_regions: List[Any] = None) -> Dict[str, Any]:
        """Analyze element distribution across the image"""
        width, height = image.size
        
        # Define regions
        regions = {
            "top-left": (0, 0, width//3, height//3),
            "top-center": (width//3, 0, 2*width//3, height//3),
            "top-right": (2*width//3, 0, width, height//3),
            "middle-left": (0, height//3, width//3, 2*height//3),
            "middle-center": (width//3, height//3, 2*width//3, 2*height//3),
            "middle-right": (2*width//3, height//3, width, 2*height//3),
            "bottom-left": (0, 2*height//3, width//3, height),
            "bottom-center": (width//3, 2*height//3, 2*width//3, height),
            "bottom-right": (2*width//3, 2*height//3, width, height)
        }
        
        # Count text regions in each area if provided
        region_counts = {name: 0 for name in regions}
        
        if text_regions:
            for tr in text_regions:
                center = tr.center if hasattr(tr, 'center') else (0, 0)
                cx, cy = center
                
                for name, (x1, y1, x2, y2) in regions.items():
                    if x1 <= cx < x2 and y1 <= cy < y2:
                        region_counts[name] += 1
                        break
        
        # Determine distribution pattern
        total = sum(region_counts.values())
        if total > 0:
            center_focus = region_counts["middle-center"] / total * 100
        else:
            center_focus = 0
        
        # Analyze pattern
        patterns = []
        if region_counts["top-center"] > 0:
            patterns.append("header-present")
        if region_counts["bottom-center"] > 0:
            patterns.append("footer-present")
        if center_focus > 40:
            patterns.append("center-focused")
        
        return {
            "region_counts": region_counts,
            "center_focus_percentage": round(center_focus, 1),
            "detected_patterns": patterns if patterns else ["distributed"],
            "total_elements": total
        }
    
    def _analyze_hierarchy(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze visual hierarchy using contrast and positioning"""
        img_array = np.array(image.convert("RGB"))
        height, width = img_array.shape[:2]
        
        # Calculate region importance based on contrast
        img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Apply Laplacian for edge/detail detection
        laplacian = cv2.Laplacian(img_gray, cv2.CV_64F)
        laplacian_var = np.var(laplacian)
        
        # Divide into regions and find focal points
        cell_h, cell_w = height // 3, width // 3
        focal_scores = []
        
        for i in range(3):
            for j in range(3):
                cell = laplacian[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
                score = np.var(cell)
                focal_scores.append({
                    "region": f"row{i+1}_col{j+1}",
                    "score": round(score, 2)
                })
        
        # Find primary focal point
        focal_scores.sort(key=lambda x: x["score"], reverse=True)
        
        # Determine hierarchy clarity
        if len(focal_scores) >= 2:
            ratio = focal_scores[0]["score"] / focal_scores[1]["score"] if focal_scores[1]["score"] > 0 else 10
            if ratio > 2:
                clarity = "clear"
            elif ratio > 1.5:
                clarity = "moderate"
            else:
                clarity = "unclear"
        else:
            clarity = "unclear"
        
        return {
            "primary_focal_region": focal_scores[0]["region"] if focal_scores else None,
            "hierarchy_clarity": clarity,
            "overall_detail_level": round(laplacian_var, 2),
            "top_focal_regions": focal_scores[:3]
        }
    
    def _analyze_margins(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze margin/edge usage"""
        img_array = np.array(image.convert("L"))
        height, width = img_array.shape
        
        # Define margin size (10% of each dimension)
        margin_h = int(height * 0.1)
        margin_w = int(width * 0.1)
        
        # Extract margin regions
        top_margin = img_array[:margin_h, :]
        bottom_margin = img_array[-margin_h:, :]
        left_margin = img_array[:, :margin_w]
        right_margin = img_array[:, -margin_w:]
        
        # Calculate content in margins (using standard deviation)
        margins_content = {
            "top": np.std(top_margin),
            "bottom": np.std(bottom_margin),
            "left": np.std(left_margin),
            "right": np.std(right_margin)
        }
        
        # Determine if margins are clean (low std = clean margin)
        threshold = 30
        clean_margins = [name for name, std in margins_content.items() if std < threshold]
        busy_margins = [name for name, std in margins_content.items() if std >= threshold]
        
        # Calculate breathing room score
        clean_count = len(clean_margins)
        breathing_room = "ample" if clean_count >= 3 else "moderate" if clean_count >= 2 else "cramped"
        
        return {
            "margin_activity": {k: round(v, 2) for k, v in margins_content.items()},
            "clean_margins": clean_margins,
            "busy_margins": busy_margins,
            "breathing_room": breathing_room
        }
