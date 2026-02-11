"""
Color Analyzer Service for Marketing Image Analysis
Analyzes color usage, contrast, and harmony in marketing images
"""
from PIL import Image
import numpy as np
from typing import Dict, List, Any, Tuple
from sklearn.cluster import KMeans
from colorthief import ColorThief
import io
import cv2


class ColorAnalyzer:
    """Service for analyzing colors in marketing images"""
    
    def __init__(self, n_colors: int = 5):
        self.n_colors = n_colors
    
    def analyze_colors(self, image: Image.Image) -> Dict[str, Any]:
        """
        Perform comprehensive color analysis on an image
        
        Returns:
            Dict containing:
            - dominant_colors: List of dominant RGB colors
            - color_percentages: Percentage of each dominant color
            - contrast_ratio: Overall contrast ratio estimate
            - color_harmony: Harmony score and type
            - brightness: Average brightness level
            - saturation: Average saturation level
        """
        # Convert to RGB to handle RGBA images
        image = image.convert("RGB")
        
        # Get dominant colors using ColorThief
        dominant_colors = self._extract_dominant_colors(image)
        
        # Calculate color percentages using K-means
        color_percentages = self._calculate_color_distribution(image)
        
        # Analyze contrast
        contrast_info = self._analyze_contrast(image)
        
        # Analyze color harmony
        harmony_info = self._analyze_harmony(dominant_colors)
        
        # Calculate brightness and saturation
        brightness = self._calculate_brightness(image)
        saturation = self._calculate_saturation(image)
        
        return {
            "dominant_colors": dominant_colors,
            "color_percentages": color_percentages,
            "contrast_info": contrast_info,
            "harmony_info": harmony_info,
            "brightness": brightness,
            "saturation": saturation
        }
    
    def _extract_dominant_colors(self, image: Image.Image) -> List[Tuple[int, int, int]]:
        """Extract dominant colors using ColorThief"""
        try:
            # Convert PIL image to bytes for ColorThief
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            color_thief = ColorThief(img_byte_arr)
            palette = color_thief.get_palette(color_count=self.n_colors, quality=10)
            return palette
        except Exception:
            # Fallback to K-means if ColorThief fails
            return self._extract_colors_kmeans(image)
    
    def _extract_colors_kmeans(self, image: Image.Image) -> List[Tuple[int, int, int]]:
        """Fallback color extraction using K-means clustering"""
        # Resize for performance
        img_small = image.resize((100, 100))
        img_array = np.array(img_small.convert("RGB"))
        pixels = img_array.reshape(-1, 3)
        
        kmeans = KMeans(n_clusters=self.n_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        colors = kmeans.cluster_centers_.astype(int)
        return [tuple(color) for color in colors]
    
    def _calculate_color_distribution(self, image: Image.Image) -> List[Dict[str, Any]]:
        """Calculate percentage distribution of dominant colors"""
        img_small = image.resize((100, 100))
        img_array = np.array(img_small.convert("RGB"))
        pixels = img_array.reshape(-1, 3)
        
        kmeans = KMeans(n_clusters=self.n_colors, random_state=42, n_init=10)
        labels = kmeans.fit_predict(pixels)
        
        # Count pixels in each cluster
        unique, counts = np.unique(labels, return_counts=True)
        total_pixels = len(labels)
        
        distribution = []
        for i, (label, count) in enumerate(zip(unique, counts)):
            color = tuple(kmeans.cluster_centers_[label].astype(int))
            percentage = round(count / total_pixels * 100, 2)
            distribution.append({
                "color": color,
                "hex": self._rgb_to_hex(color),
                "percentage": percentage
            })
        
        # Sort by percentage descending
        distribution.sort(key=lambda x: x["percentage"], reverse=True)
        return distribution
    
    def _analyze_contrast(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze overall contrast in the image"""
        img_gray = image.convert("L")
        gray_array = np.array(img_gray)
        
        # Calculate contrast using standard deviation
        std_dev = np.std(gray_array)
        min_val, max_val = np.min(gray_array), np.max(gray_array)
        
        # Michelson contrast
        if max_val + min_val > 0:
            michelson = (max_val - min_val) / (max_val + min_val)
        else:
            michelson = 0
        
        # Determine contrast level
        if std_dev < 30:
            level = "low"
            wcag_compliant = False
        elif std_dev < 60:
            level = "medium"
            wcag_compliant = True
        else:
            level = "high"
            wcag_compliant = True
        
        return {
            "std_deviation": round(std_dev, 2),
            "michelson_contrast": round(michelson, 3),
            "level": level,
            "wcag_likely_compliant": wcag_compliant,
            "min_brightness": int(min_val),
            "max_brightness": int(max_val)
        }
    
    def _analyze_harmony(self, colors: List[Tuple[int, int, int]]) -> Dict[str, Any]:
        """Analyze color harmony based on color wheel relationships"""
        if not colors or len(colors) < 2:
            return {"type": "monochromatic", "score": 0.5}
        
        # Convert colors to HSL for harmony analysis
        hsl_colors = [self._rgb_to_hsl(c) for c in colors]
        hues = [h[0] for h in hsl_colors]
        
        # Calculate hue differences
        hue_diffs = []
        for i in range(len(hues)):
            for j in range(i + 1, len(hues)):
                diff = abs(hues[i] - hues[j])
                if diff > 180:
                    diff = 360 - diff
                hue_diffs.append(diff)
        
        avg_hue_diff = np.mean(hue_diffs) if hue_diffs else 0
        
        # Determine harmony type
        if avg_hue_diff < 30:
            harmony_type = "analogous"
            score = 0.8
        elif 150 < avg_hue_diff < 180:
            harmony_type = "complementary"
            score = 0.9
        elif 110 < avg_hue_diff < 150:
            harmony_type = "triadic"
            score = 0.85
        elif 80 < avg_hue_diff < 110:
            harmony_type = "split-complementary"
            score = 0.75
        else:
            harmony_type = "diverse"
            score = 0.6
        
        return {
            "type": harmony_type,
            "score": score,
            "avg_hue_difference": round(avg_hue_diff, 1)
        }
    
    def _calculate_brightness(self, image: Image.Image) -> Dict[str, Any]:
        """Calculate average brightness of the image"""
        img_gray = image.convert("L")
        gray_array = np.array(img_gray)
        
        avg_brightness = np.mean(gray_array)
        
        if avg_brightness < 85:
            level = "dark"
        elif avg_brightness < 170:
            level = "medium"
        else:
            level = "bright"
        
        return {
            "value": round(avg_brightness, 2),
            "level": level,
            "percentage": round(avg_brightness / 255 * 100, 1)
        }
    
    def _calculate_saturation(self, image: Image.Image) -> Dict[str, Any]:
        """Calculate average saturation of the image"""
        # Convert RGB to HSV using OpenCV
        rgb_array = np.array(image)
        bgr_array = cv2.cvtColor(rgb_array, cv2.COLOR_RGB2BGR)
        hsv_array = cv2.cvtColor(bgr_array, cv2.COLOR_BGR2HSV)
        
        # Saturation is the second channel (index 1)
        saturation_channel = hsv_array[:, :, 1]
        avg_saturation = np.mean(saturation_channel)
        
        if avg_saturation < 50:
            level = "muted"
        elif avg_saturation < 150:
            level = "moderate"
        else:
            level = "vibrant"
        
        return {
            "value": round(avg_saturation, 2),
            "level": level,
            "percentage": round(avg_saturation / 255 * 100, 1)
        }
    
    def _rgb_to_hex(self, rgb: Tuple[int, int, int]) -> str:
        """Convert RGB to hex color code"""
        return "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2])
    
    def _rgb_to_hsl(self, rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
        """Convert RGB to HSL"""
        r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
        
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        l = (max_c + min_c) / 2
        
        if max_c == min_c:
            h = s = 0.0
        else:
            d = max_c - min_c
            s = d / (2.0 - max_c - min_c) if l > 0.5 else d / (max_c + min_c)
            
            if max_c == r:
                h = (g - b) / d + (6.0 if g < b else 0.0)
            elif max_c == g:
                h = (b - r) / d + 2.0
            else:
                h = (r - g) / d + 4.0
            
            h /= 6.0
        
        return (h * 360, s * 100, l * 100)
