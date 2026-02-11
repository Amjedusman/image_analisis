"""
Feedback Generator Service for Marketing Image Analysis
Generates structured, human-readable improvement suggestions
"""
from typing import Dict, List, Any
from dataclasses import dataclass
from enum import Enum


class FeedbackCategory(Enum):
    VISUAL_CLARITY = "visual_clarity"
    COLOR_CONTRAST = "color_contrast"
    LAYOUT_SPACING = "layout_spacing"
    CTA_HEADLINE = "cta_headline"


class FeedbackSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class FeedbackItem:
    """Represents a single feedback item"""
    category: FeedbackCategory
    severity: FeedbackSeverity
    observation: str
    impact: str
    suggestion: str
    
    def to_dict(self) -> Dict[str, str]:
        return {
            "category": self.category.value,
            "severity": self.severity.value,
            "observation": self.observation,
            "impact": self.impact,
            "suggestion": self.suggestion
        }


class FeedbackGenerator:
    """Service for generating structured improvement feedback"""
    
    def __init__(self):
        self.feedback_items: List[FeedbackItem] = []
    
    def generate_feedback(
        self,
        ocr_results: Dict[str, Any],
        color_results: Dict[str, Any],
        layout_results: Dict[str, Any],
        cta_results: Dict[str, Any]
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Generate comprehensive feedback from all analysis results
        
        Returns:
            Dict with feedback grouped by category
        """
        self.feedback_items = []
        
        # Generate feedback for each category
        self._analyze_visual_clarity(ocr_results)
        self._analyze_color_contrast(color_results)
        self._analyze_layout_spacing(layout_results)
        self._analyze_cta_headline(cta_results, ocr_results)
        
        # Group feedback by category
        grouped_feedback = {
            "visual_clarity": [],
            "color_contrast": [],
            "layout_spacing": [],
            "cta_headline": []
        }
        
        for item in self.feedback_items:
            grouped_feedback[item.category.value].append(item.to_dict())
        
        # Add summary
        summary = self._generate_summary()
        
        return {
            "feedback": grouped_feedback,
            "summary": summary,
            "total_items": len(self.feedback_items),
            "critical_count": sum(1 for i in self.feedback_items if i.severity == FeedbackSeverity.CRITICAL),
            "warning_count": sum(1 for i in self.feedback_items if i.severity == FeedbackSeverity.WARNING)
        }
    
    def _analyze_visual_clarity(self, ocr_results: Dict[str, Any]) -> None:
        """Generate feedback for visual clarity and readability"""
        text_coverage = ocr_results.get("text_coverage", 0)
        text_density = ocr_results.get("text_density", 0)
        avg_confidence = ocr_results.get("avg_confidence", 0)
        
        # Text coverage analysis
        if text_coverage > 40:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.WARNING,
                f"High text density detected ({text_coverage:.1f}% coverage)",
                "Excessive text can overwhelm viewers and reduce visual appeal",
                "Consider reducing text to 20-30% of image area for optimal readability"
            )
        elif text_coverage < 5 and text_density > 0:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.INFO,
                f"Minimal text detected ({text_coverage:.1f}% coverage)",
                "Very little text may not convey enough information",
                "Consider adding key messaging if the image is meant to be informative"
            )
        elif 15 <= text_coverage <= 35:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.INFO,
                f"Good text balance ({text_coverage:.1f}% coverage)",
                "Text coverage is within optimal range",
                "Text density looks appropriate for marketing content"
            )
        
        # OCR confidence (text readability indicator)
        if avg_confidence > 0 and avg_confidence < 0.7:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.WARNING,
                f"Low text readability score ({avg_confidence:.2f})",
                "Text may be difficult to read due to font, size, or contrast issues",
                "Use clearer fonts, increase font size, or improve text-background contrast"
            )
        elif avg_confidence >= 0.9:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.INFO,
                f"Excellent text readability ({avg_confidence:.2f})",
                "Text is clear and easily readable",
                "Great job on text clarity!"
            )
        
        # Text region count
        if text_density > 10:
            self._add_feedback(
                FeedbackCategory.VISUAL_CLARITY,
                FeedbackSeverity.WARNING,
                f"Many text elements detected ({text_density} regions)",
                "Multiple text elements can create visual clutter",
                "Consider consolidating text into fewer, more impactful statements"
            )
    
    def _analyze_color_contrast(self, color_results: Dict[str, Any]) -> None:
        """Generate feedback for color usage and contrast"""
        contrast_info = color_results.get("contrast_info", {})
        harmony_info = color_results.get("harmony_info", {})
        brightness = color_results.get("brightness", {})
        saturation = color_results.get("saturation", {})
        
        # Contrast analysis
        contrast_level = contrast_info.get("level", "medium")
        wcag_compliant = contrast_info.get("wcag_likely_compliant", True)
        
        if contrast_level == "low":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.CRITICAL,
                "Low contrast detected in image",
                "Low contrast makes text difficult to read, especially on mobile devices",
                "Increase contrast ratio to at least 4.5:1 for body text and 3:1 for large text"
            )
        elif contrast_level == "high":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                "Strong contrast in image",
                "High contrast improves readability and visual impact",
                "Good contrast levels for accessibility"
            )
        
        # Color harmony
        harmony_type = harmony_info.get("type", "diverse")
        harmony_score = harmony_info.get("score", 0.5)
        
        if harmony_score < 0.6:
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.WARNING,
                f"Diverse color palette detected ({harmony_type})",
                "Inconsistent color usage can reduce brand recognition and visual cohesion",
                "Consider using a more harmonious color scheme (analogous, complementary, or triadic)"
            )
        elif harmony_score >= 0.8:
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                f"Harmonious color scheme ({harmony_type})",
                "Color palette is visually cohesive",
                "Color choices support good design principles"
            )
        
        # Brightness
        brightness_level = brightness.get("level", "medium")
        if brightness_level == "dark":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                "Dark overall tone",
                "Dark images can convey premium or dramatic feel but may reduce visibility",
                "Ensure text and CTAs have sufficient contrast against dark background"
            )
        elif brightness_level == "bright":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                "Bright overall tone",
                "Bright images appear energetic and attention-grabbing",
                "Consider ensuring key elements don't get washed out"
            )
        
        # Saturation
        saturation_level = saturation.get("level", "moderate")
        if saturation_level == "muted":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                "Muted color saturation",
                "Low saturation can appear sophisticated but may lack visual punch",
                "Consider adding accent colors for key elements like CTAs"
            )
        elif saturation_level == "vibrant":
            self._add_feedback(
                FeedbackCategory.COLOR_CONTRAST,
                FeedbackSeverity.INFO,
                "Vibrant color saturation",
                "High saturation colors are attention-grabbing",
                "Ensure vibrant colors don't overwhelm the message"
            )
    
    def _analyze_layout_spacing(self, layout_results: Dict[str, Any]) -> None:
        """Generate feedback for layout and spacing"""
        balance = layout_results.get("balance", {})
        spacing = layout_results.get("spacing", {})
        margins = layout_results.get("margins", {})
        hierarchy = layout_results.get("hierarchy", {})
        
        # Balance analysis
        balance_quality = balance.get("quality", "well-balanced")
        if balance_quality == "unbalanced":
            heavier_side = balance.get("heavier_side", "unknown")
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.WARNING,
                f"Visual imbalance detected (heavier on {heavier_side})",
                "Unbalanced layouts can feel uncomfortable and unprofessional",
                "Redistribute visual elements for better balance or use asymmetry intentionally"
            )
        elif balance_quality == "well-balanced":
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.INFO,
                "Good visual balance",
                "Elements are well-distributed across the image",
                "Layout balance is appropriate"
            )
        
        # Spacing consistency
        spacing_consistency = spacing.get("consistency", "moderately consistent")
        if spacing_consistency == "inconsistent":
            overcrowded = spacing.get("overcrowded_regions", [])
            sparse = spacing.get("sparse_regions", [])
            
            if overcrowded:
                self._add_feedback(
                    FeedbackCategory.LAYOUT_SPACING,
                    FeedbackSeverity.WARNING,
                    f"Overcrowded regions detected in {len(overcrowded)} areas",
                    "Overcrowded areas reduce readability and visual appeal",
                    "Add more whitespace in crowded regions to improve clarity"
                )
            if sparse:
                self._add_feedback(
                    FeedbackCategory.LAYOUT_SPACING,
                    FeedbackSeverity.INFO,
                    f"Sparse regions detected in {len(sparse)} areas",
                    "Empty areas may feel underutilized",
                    "Consider if sparse areas are intentional for visual breathing room"
                )
        
        # Margin/breathing room
        breathing_room = margins.get("breathing_room", "moderate")
        if breathing_room == "cramped":
            busy_margins = margins.get("busy_margins", [])
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.WARNING,
                f"Content extends to edges ({', '.join(busy_margins)} margins busy)",
                "Elements too close to edges can get cropped or feel cramped",
                "Add padding/margins around the image edges (at least 10% of image size)"
            )
        elif breathing_room == "ample":
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.INFO,
                "Good breathing room around edges",
                "Clean margins improve visual appearance and prevent cropping issues",
                "Margin usage is appropriate"
            )
        
        # Visual hierarchy
        hierarchy_clarity = hierarchy.get("hierarchy_clarity", "unclear")
        if hierarchy_clarity == "unclear":
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.WARNING,
                "Unclear visual hierarchy",
                "Without clear hierarchy, viewers don't know where to look first",
                "Create focal points using size, color, or contrast to guide viewer attention"
            )
        elif hierarchy_clarity == "clear":
            self._add_feedback(
                FeedbackCategory.LAYOUT_SPACING,
                FeedbackSeverity.INFO,
                "Clear visual hierarchy",
                "Well-defined focal points guide viewer attention effectively",
                "Good use of visual hierarchy principles"
            )
    
    def _analyze_cta_headline(self, cta_results: Dict[str, Any], ocr_results: Dict[str, Any]) -> None:
        """Generate feedback for CTA and headline placement"""
        ctas_found = cta_results.get("ctas_found", [])
        headlines = cta_results.get("headlines", [])
        cta_positions = cta_results.get("cta_positions", {})
        recommendations = cta_results.get("recommendations", [])
        
        # CTA presence
        if not ctas_found:
            self._add_feedback(
                FeedbackCategory.CTA_HEADLINE,
                FeedbackSeverity.CRITICAL,
                "No call-to-action detected",
                "Without a CTA, viewers don't know what action to take",
                "Add a clear CTA like 'Shop Now', 'Learn More', or 'Get Started'"
            )
        elif len(ctas_found) > 3:
            self._add_feedback(
                FeedbackCategory.CTA_HEADLINE,
                FeedbackSeverity.WARNING,
                f"Multiple CTAs detected ({len(ctas_found)})",
                "Too many CTAs can confuse viewers and dilute the message",
                "Focus on one primary CTA; secondary actions can be less prominent"
            )
        elif len(ctas_found) == 1:
            cta_text = ctas_found[0].get("text", "")
            self._add_feedback(
                FeedbackCategory.CTA_HEADLINE,
                FeedbackSeverity.INFO,
                f"Clear single CTA detected: '{cta_text}'",
                "One focused CTA provides clear direction",
                "Good CTA focus"
            )
        
        # CTA position quality
        position_quality = cta_positions.get("quality", "no_cta")
        if position_quality == "suboptimal" and ctas_found:
            self._add_feedback(
                FeedbackCategory.CTA_HEADLINE,
                FeedbackSeverity.WARNING,
                "CTA placement could be improved",
                "CTA position affects click-through rates",
                "Place CTA in bottom-center or bottom-right for optimal engagement"
            )
        elif position_quality == "optimal":
            self._add_feedback(
                FeedbackCategory.CTA_HEADLINE,
                FeedbackSeverity.INFO,
                "Optimal CTA placement",
                "CTA is positioned in a high-visibility area",
                "Good CTA positioning"
            )
        
        # Headline analysis
        if not headlines:
            total_text = ocr_results.get("total_text", "")
            if total_text:
                self._add_feedback(
                    FeedbackCategory.CTA_HEADLINE,
                    FeedbackSeverity.WARNING,
                    "No prominent headline detected",
                    "Headlines capture attention and convey the main message quickly",
                    "Add a large, prominent headline (3-6 words) to capture attention"
                )
        elif headlines:
            top_headline = headlines[0].get("text", "")
            word_count = len(top_headline.split())
            
            if word_count > 8:
                self._add_feedback(
                    FeedbackCategory.CTA_HEADLINE,
                    FeedbackSeverity.WARNING,
                    f"Headline may be too long ({word_count} words)",
                    "Long headlines are harder to read quickly",
                    "Aim for 3-6 words for maximum impact"
                )
            elif word_count <= 6:
                self._add_feedback(
                    FeedbackCategory.CTA_HEADLINE,
                    FeedbackSeverity.INFO,
                    f"Concise headline ({word_count} words): '{top_headline[:50]}...' " if len(top_headline) > 50 else f"Concise headline: '{top_headline}'",
                    "Short headlines are effective for quick communication",
                    "Good headline length"
                )
    
    def _add_feedback(
        self,
        category: FeedbackCategory,
        severity: FeedbackSeverity,
        observation: str,
        impact: str,
        suggestion: str
    ) -> None:
        """Add a feedback item to the collection"""
        self.feedback_items.append(FeedbackItem(
            category=category,
            severity=severity,
            observation=observation,
            impact=impact,
            suggestion=suggestion
        ))
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate a summary of all feedback"""
        critical_items = [i for i in self.feedback_items if i.severity == FeedbackSeverity.CRITICAL]
        warning_items = [i for i in self.feedback_items if i.severity == FeedbackSeverity.WARNING]
        
        if critical_items:
            overall_status = "needs_attention"
            summary_text = f"Found {len(critical_items)} critical issue(s) that should be addressed."
        elif warning_items:
            overall_status = "good_with_improvements"
            summary_text = f"Image is good but has {len(warning_items)} area(s) for improvement."
        else:
            overall_status = "excellent"
            summary_text = "Image follows marketing best practices."
        
        return {
            "status": overall_status,
            "text": summary_text,
            "priority_actions": [
                item.suggestion for item in critical_items[:3]
            ] if critical_items else [
                item.suggestion for item in warning_items[:3]
            ] if warning_items else []
        }
