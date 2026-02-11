"""
CTA Detector Service for Marketing Image Analysis
Detects and analyzes Call-to-Action elements and headlines
"""
from typing import Dict, List, Any, Tuple
import re


class CTADetector:
    """Service for detecting CTAs and headlines in marketing images"""
    
    # Common CTA phrases
    CTA_PATTERNS = [
        # Action CTAs
        r"\b(buy\s*now)\b",
        r"\b(shop\s*now)\b",
        r"\b(order\s*now)\b",
        r"\b(get\s*started)\b",
        r"\b(start\s*now)\b",
        r"\b(sign\s*up)\b",
        r"\b(subscribe)\b",
        r"\b(join\s*(now|us|free)?)\b",
        r"\b(register)\b",
        r"\b(download)\b",
        r"\b(install)\b",
        r"\b(try\s*(it\s*)?(free|now)?)\b",
        r"\b(learn\s*more)\b",
        r"\b(read\s*more)\b",
        r"\b(see\s*more)\b",
        r"\b(discover)\b",
        r"\b(explore)\b",
        r"\b(find\s*out)\b",
        r"\b(click\s*here)\b",
        r"\b(tap\s*here)\b",
        r"\b(swipe\s*up)\b",
        r"\b(contact\s*us)\b",
        r"\b(get\s*(a\s*)?(quote|demo|offer))\b",
        r"\b(claim)\b",
        r"\b(redeem)\b",
        r"\b(grab)\b",
        r"\b(add\s*to\s*cart)\b",
        r"\b(book\s*now)\b",
        r"\b(reserve)\b",
        r"\b(call\s*now)\b",
        r"\b(apply\s*now)\b",
        
        # Urgency CTAs
        r"\b(limited\s*(time|offer|stock))\b",
        r"\b(hurry)\b",
        r"\b(don'?t\s*miss)\b",
        r"\b(act\s*now)\b",
        r"\b(last\s*chance)\b",
        r"\b(ends\s*soon)\b",
        r"\b(today\s*only)\b",
        r"\b(while\s*supplies\s*last)\b",
        r"\b(exclusive)\b",
        
        # Value CTAs
        r"\b(free\s*(trial|shipping|gift|sample)?)\b",
        r"\b(save\s*\d*%?)\b",
        r"\b(\d+%\s*off)\b",
        r"\b(discount)\b",
        r"\b(sale)\b",
        r"\b(deal)\b",
        r"\b(offer)\b",
        r"\b(bonus)\b",
    ]
    
    def __init__(self):
        self.cta_patterns = [re.compile(p, re.IGNORECASE) for p in self.CTA_PATTERNS]
    
    def detect_ctas(self, text_regions: List[Any]) -> Dict[str, Any]:
        """
        Detect CTA phrases and analyze their placement
        
        Args:
            text_regions: List of TextRegion objects from OCR
            
        Returns:
            Dict containing CTA analysis results
        """
        cta_findings = []
        headline_candidates = []
        
        if not text_regions:
            return {
                "ctas_found": [],
                "headlines": [],
                "cta_count": 0,
                "has_clear_cta": False,
                "cta_positions": [],
                "recommendations": ["No text detected - unable to analyze CTAs"]
            }
        
        for region in text_regions:
            text = region.text if hasattr(region, 'text') else str(region)
            area = region.area if hasattr(region, 'area') else 0
            center = region.center if hasattr(region, 'center') else (0, 0)
            confidence = region.confidence if hasattr(region, 'confidence') else 0
            
            # Check for CTA patterns
            matched_patterns = []
            for pattern in self.cta_patterns:
                if pattern.search(text):
                    matched_patterns.append(pattern.pattern)
            
            if matched_patterns:
                cta_findings.append({
                    "text": text,
                    "patterns_matched": matched_patterns,
                    "position": center,
                    "area": area,
                    "confidence": confidence
                })
            
            # Check for headline (larger text, typically shorter)
            if area > 0 and len(text.split()) <= 8:
                headline_candidates.append({
                    "text": text,
                    "area": area,
                    "position": center
                })
        
        # Sort headlines by area (larger = more likely headline)
        headline_candidates.sort(key=lambda x: x["area"], reverse=True)
        headlines = headline_candidates[:3]  # Top 3 largest text elements
        
        # Analyze CTA positions
        cta_positions = self._analyze_positions(cta_findings)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(cta_findings, headlines, cta_positions)
        
        return {
            "ctas_found": cta_findings,
            "headlines": headlines,
            "cta_count": len(cta_findings),
            "has_clear_cta": len(cta_findings) > 0,
            "cta_positions": cta_positions,
            "recommendations": recommendations
        }
    
    def _analyze_positions(self, cta_findings: List[Dict]) -> Dict[str, Any]:
        """Analyze the positions of detected CTAs"""
        if not cta_findings:
            return {"positions": [], "quality": "no_cta"}
        
        positions = []
        for cta in cta_findings:
            cx, cy = cta["position"]
            
            # Determine position description
            # Assume normalized positions or use relative positioning
            h_pos = "left" if cx < 0.33 else "right" if cx > 0.66 else "center"
            v_pos = "top" if cy < 0.33 else "bottom" if cy > 0.66 else "middle"
            
            positions.append({
                "text": cta["text"],
                "horizontal": h_pos,
                "vertical": v_pos,
                "description": f"{v_pos}-{h_pos}"
            })
        
        # Evaluate position quality
        # Best CTA positions are typically bottom-center or bottom-right
        good_positions = ["bottom-center", "bottom-right", "middle-center"]
        quality_score = sum(1 for p in positions if p["description"] in good_positions)
        
        if quality_score == len(positions) and quality_score > 0:
            quality = "optimal"
        elif quality_score > 0:
            quality = "acceptable"
        else:
            quality = "suboptimal"
        
        return {
            "positions": positions,
            "quality": quality,
            "optimal_count": quality_score
        }
    
    def _generate_recommendations(
        self, 
        cta_findings: List[Dict], 
        headlines: List[Dict],
        cta_positions: Dict
    ) -> List[str]:
        """Generate recommendations based on CTA and headline analysis"""
        recommendations = []
        
        # CTA recommendations
        if not cta_findings:
            recommendations.append(
                "Add a clear call-to-action (e.g., 'Shop Now', 'Learn More', 'Get Started')"
            )
        elif len(cta_findings) > 3:
            recommendations.append(
                "Multiple CTAs detected - consider focusing on one primary CTA to avoid confusion"
            )
        
        if cta_positions.get("quality") == "suboptimal":
            recommendations.append(
                "Consider moving CTA to bottom-center or bottom-right for better visibility"
            )
        
        # Headline recommendations
        if not headlines:
            recommendations.append(
                "Add a prominent headline to capture attention"
            )
        elif len(headlines) > 0:
            top_headline = headlines[0]
            if len(top_headline["text"].split()) > 6:
                recommendations.append(
                    "Headline appears long - consider a shorter, punchier headline (3-6 words)"
                )
        
        # Check for urgency elements
        urgency_patterns = [r"limited", r"hurry", r"now", r"today", r"last\s*chance"]
        has_urgency = any(
            any(re.search(p, cta["text"], re.IGNORECASE) for p in urgency_patterns)
            for cta in cta_findings
        )
        
        if not has_urgency and cta_findings:
            recommendations.append(
                "Consider adding urgency words (e.g., 'Limited Time', 'Act Now') to boost engagement"
            )
        
        if not recommendations:
            recommendations.append("CTA and headline placement looks good!")
        
        return recommendations
    
    def analyze_with_context(
        self, 
        text_regions: List[Any],
        image_width: int,
        image_height: int
    ) -> Dict[str, Any]:
        """
        Analyze CTAs with image dimension context for accurate positioning
        
        Args:
            text_regions: List of TextRegion objects
            image_width: Image width in pixels
            image_height: Image height in pixels
            
        Returns:
            Enhanced CTA analysis with normalized positions
        """
        # Normalize positions before analysis
        normalized_regions = []
        for region in text_regions:
            if hasattr(region, 'center'):
                cx, cy = region.center
                # Create a copy with normalized center
                region_copy = type('NormalizedRegion', (), {
                    'text': region.text,
                    'area': region.area,
                    'center': (cx / image_width, cy / image_height),
                    'confidence': region.confidence,
                    'bbox': region.bbox
                })()
                normalized_regions.append(region_copy)
            else:
                normalized_regions.append(region)
        
        return self.detect_ctas(normalized_regions)
