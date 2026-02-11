"""
Image Analyzer Service - Main Orchestrator
Coordinates all analysis services and returns comprehensive results
"""
from PIL import Image
from typing import Dict, Any
import time

from .ocr_service import OCRService
from .color_analyzer import ColorAnalyzer
from .layout_analyzer import LayoutAnalyzer
from .cta_detector import CTADetector
from .feedback_generator import FeedbackGenerator


class ImageAnalyzer:
    """
    Main orchestrator service that coordinates all analysis modules
    and returns comprehensive marketing image analysis results
    """

    def __init__(self):
        self.ocr_service = OCRService()
        self.color_analyzer = ColorAnalyzer()
        self.layout_analyzer = LayoutAnalyzer()
        self.cta_detector = CTADetector()
        self.feedback_generator = FeedbackGenerator()

    def analyze(self, image: Image.Image) -> Dict[str, Any]:
        """
        Perform comprehensive analysis on a marketing image

        Args:
            image: PIL Image object to analyze

        Returns:
            Dict containing all analysis results and feedback
        """
        start_time = time.time()

        try:
            # Step 1: OCR Analysis
            ocr_results = self.ocr_service.extract_text(image)
            text_regions = ocr_results.get("text_regions", [])

            # Step 2: Color Analysis
            color_results = self.color_analyzer.analyze_colors(image)

            # Step 3: Layout Analysis
            layout_results = self.layout_analyzer.analyze_layout(image, text_regions)

            # Step 4: CTA Detection
            img_width, img_height = image.size
            cta_results = self.cta_detector.analyze_with_context(
                text_regions, img_width, img_height
            )

            # Step 5: Generate Feedback
            feedback_results = self.feedback_generator.generate_feedback(
                ocr_results, color_results, layout_results, cta_results
            )

            analysis_time = time.time() - start_time

            return {
                "success": True,
                "analysis_time": round(analysis_time, 2),
                "image_info": {
                    "width": img_width,
                    "height": img_height,
                    "aspect_ratio": round(img_width / img_height, 2) if img_height > 0 else 0,
                },
                "ocr_analysis": {
                    "total_text": ocr_results.get("total_text", ""),
                    "text_coverage": ocr_results.get("text_coverage", 0),
                    "text_regions_count": ocr_results.get("text_density", 0),
                    "avg_confidence": ocr_results.get("avg_confidence", 0),
                },
                "color_analysis": {
                    "dominant_colors": color_results.get("dominant_colors", []),
                    "color_distribution": color_results.get("color_percentages", []),
                    "contrast": color_results.get("contrast_info", {}),
                    "harmony": color_results.get("harmony_info", {}),
                    "brightness": color_results.get("brightness", {}),
                    "saturation": color_results.get("saturation", {}),
                },
                "layout_analysis": {
                    "balance": layout_results.get("balance", {}),
                    "spacing": layout_results.get("spacing", {}),
                    "margins": layout_results.get("margins", {}),
                    "hierarchy": layout_results.get("hierarchy", {}),
                },
                "cta_analysis": {
                    "ctas_found": len(cta_results.get("ctas_found", [])),
                    "cta_texts": [c.get("text", "") for c in cta_results.get("ctas_found", [])],
                    "headlines": [h.get("text", "") for h in cta_results.get("headlines", [])],
                    "position_quality": cta_results.get("cta_positions", {}).get("quality", "no_cta"),
                },
                "feedback": feedback_results.get("feedback", {}),
                "summary": feedback_results.get("summary", {}),
                "metrics": {
                    "total_feedback_items": feedback_results.get("total_items", 0),
                    "critical_issues": feedback_results.get("critical_count", 0),
                    "warnings": feedback_results.get("warning_count", 0),
                },
            }

        except Exception as e:
            analysis_time = time.time() - start_time
            return {"success": False, "error": str(e), "analysis_time": round(analysis_time, 2)}

    def quick_analyze(self, image: Image.Image) -> Dict[str, Any]:
        """
        Perform quick analysis (text and CTA only) for faster results

        Args:
            image: PIL Image object to analyze

        Returns:
            Dict containing quick analysis results
        """
        start_time = time.time()

        try:
            # Only OCR and CTA detection
            ocr_results = self.ocr_service.extract_text(image)
            text_regions = ocr_results.get("text_regions", [])

            img_width, img_height = image.size
            cta_results = self.cta_detector.analyze_with_context(
                text_regions, img_width, img_height
            )

            analysis_time = time.time() - start_time

            return {
                "success": True,
                "analysis_time": round(analysis_time, 2),
                "text_found": ocr_results.get("total_text", ""),
                "text_coverage": ocr_results.get("text_coverage", 0),
                "ctas": [c.get("text", "") for c in cta_results.get("ctas_found", [])],
                "has_cta": len(cta_results.get("ctas_found", [])) > 0,
                "recommendations": cta_results.get("recommendations", []),
            }

        except Exception as e:
            return {"success": False, "error": str(e), "analysis_time": time.time() - start_time}
