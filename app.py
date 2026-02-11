"""
Marketing Image Analyzer - Main Streamlit Application
AI-powered analysis and improvement suggestions for digital marketing images
"""
import streamlit as st
from PIL import Image
import io

from services.image_analyzer import ImageAnalyzer


# Page configuration
st.set_page_config(
    page_title="Marketing Image Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Feedback card styling */
    .feedback-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    
    .feedback-critical {
        border-left-color: #dc3545;
        background-color: #fff5f5;
    }
    
    .feedback-warning {
        border-left-color: #ffc107;
        background-color: #fffdf5;
    }
    
    .feedback-info {
        border-left-color: #17a2b8;
        background-color: #f5feff;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #2c3e50;
    }
    
    .metric-label {
        color: #7f8c8d;
        font-size: 0.9rem;
    }
    
    /* Color swatch */
    .color-swatch {
        display: inline-block;
        width: 30px;
        height: 30px;
        border-radius: 5px;
        margin-right: 8px;
        vertical-align: middle;
        border: 1px solid #ddd;
    }
    
    /* Summary card */
    .summary-excellent {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .summary-warning {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
    
    .summary-attention {
        background: linear-gradient(135deg, #fc4a1a 0%, #f7b733 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def render_header():
    """Render the main application header"""
    st.markdown("""
    <div class="main-header">
        <h1>📊 Marketing Image Analyzer</h1>
        <p>AI-powered analysis and improvement suggestions for your marketing visuals</p>
    </div>
    """, unsafe_allow_html=True)


def render_feedback_item(item: dict):
    """Render a single feedback item with appropriate styling"""
    severity = item.get("severity", "info")
    severity_class = f"feedback-{severity}"
    
    icon = {"critical": "🚨", "warning": "⚠️", "info": "💡"}.get(severity, "💡")
    
    st.markdown(f"""
    <div class="feedback-card {severity_class}" style="color: black;">
        <strong>{icon} {item.get('observation', '')}</strong>
        <br><br>
        <strong>Impact:</strong> {item.get('impact', '')}
        <br><br>
        <strong>Suggestion:</strong> {item.get('suggestion', '')}
    </div>
    """, unsafe_allow_html=True)


def render_color_swatches(colors: list):
    """Render color swatches for dominant colors"""
    html = ""
    for color in colors[:5]:
        if isinstance(color, (list, tuple)) and len(color) >= 3:
            hex_color = "#{:02x}{:02x}{:02x}".format(int(color[0]), int(color[1]), int(color[2]))
            html += f'<span class="color-swatch" style="background-color: {hex_color};" title="{hex_color}"></span>'
    
    if html:
        st.markdown(html, unsafe_allow_html=True)


def render_summary(summary: dict):
    """Render the analysis summary card"""
    status = summary.get("status", "excellent")
    text = summary.get("text", "")
    
    status_classes = {
        "excellent": "summary-excellent",
        "good_with_improvements": "summary-warning",
        "needs_attention": "summary-attention"
    }
    
    status_icons = {
        "excellent": "✨",
        "good_with_improvements": "📝",
        "needs_attention": "🔔"
    }
    
    css_class = status_classes.get(status, "summary-warning")
    icon = status_icons.get(status, "📝")
    
    st.markdown(f"""
    <div class="{css_class}">
        <h2>{icon} Analysis Summary</h2>
        <p style="font-size: 1.2rem;">{text}</p>
    </div>
    """, unsafe_allow_html=True)


def render_metrics(results: dict):
    """Render key metrics in columns"""
    metrics = results.get("metrics", {})
    ocr = results.get("ocr_analysis", {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📝 Text Coverage",
            value=f"{ocr.get('text_coverage', 0):.1f}%"
        )
    
    with col2:
        st.metric(
            label="🔍 Text Regions",
            value=ocr.get("text_regions_count", 0)
        )
    
    with col3:
        st.metric(
            label="🚨 Critical Issues",
            value=metrics.get("critical_issues", 0)
        )
    
    with col4:
        st.metric(
            label="⚠️ Warnings",
            value=metrics.get("warnings", 0)
        )


def main():
    """Main application function"""
    render_header()
    
    # Initialize analyzer
    if "analyzer" not in st.session_state:
        st.session_state.analyzer = ImageAnalyzer()
    
    # Sidebar
    with st.sidebar:
        st.header("📤 Upload Image")
        
        uploaded_file = st.file_uploader(
            "Choose a marketing image",
            type=["jpg", "jpeg", "png"],
            help="Upload a marketing image to analyze (JPG, JPEG, or PNG)"
        )
        
        st.divider()
        
        st.header("ℹ️ About")
        st.markdown("""
        This tool analyzes your marketing images and provides:
        
        - **Visual Clarity** - Text readability and density
        - **Color Analysis** - Contrast and harmony
        - **Layout Review** - Balance and spacing
        - **CTA Detection** - Call-to-action placement
        
        Upload an image to get started!
        """)
    
    # Main content area
    if uploaded_file is not None:
        # Load and display image
        image = Image.open(uploaded_file)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📷 Uploaded Image")
            st.image(image, use_container_width=True)
            
            # Image info
            st.caption(f"Size: {image.size[0]} × {image.size[1]} px | Format: {image.format or 'Unknown'}")
        
        with col2:
            st.subheader("🔬 Analysis")
            
            if st.button("🚀 Analyze Image", type="primary", use_container_width=True):
                with st.spinner("Analyzing image... This may take a few seconds."):
                    # Perform analysis
                    results = st.session_state.analyzer.analyze(image)
                    st.session_state.analysis_results = results
        
        # Display results if available
        if "analysis_results" in st.session_state:
            results = st.session_state.analysis_results
            
            if results.get("success"):
                st.divider()
                
                # Summary
                render_summary(results.get("summary", {}))
                
                st.markdown("")
                
                # Key metrics
                render_metrics(results)
                
                st.divider()
                
                # Detailed feedback in expanders
                st.subheader("📋 Detailed Feedback")
                
                feedback = results.get("feedback", {})
                
                # Visual Clarity
                with st.expander("👁️ Visual Clarity & Readability", expanded=True):
                    clarity_feedback = feedback.get("visual_clarity", [])
                    if clarity_feedback:
                        for item in clarity_feedback:
                            render_feedback_item(item)
                    else:
                        st.info("No specific feedback for this category.")
                    
                    # Show extracted text
                    ocr = results.get("ocr_analysis", {})
                    if ocr.get("total_text"):
                        st.markdown("---")
                        st.markdown("**Detected Text:**")
                        st.text_area("", ocr.get("total_text", ""), height=100, disabled=True)
                
                # Color & Contrast
                with st.expander("🎨 Color & Contrast Analysis", expanded=True):
                    color_feedback = feedback.get("color_contrast", [])
                    if color_feedback:
                        for item in color_feedback:
                            render_feedback_item(item)
                    else:
                        st.info("No specific feedback for this category.")
                    
                    # Show dominant colors
                    color_analysis = results.get("color_analysis", {})
                    dominant_colors = color_analysis.get("dominant_colors", [])
                    if dominant_colors:
                        st.markdown("---")
                        st.markdown("**Dominant Colors:**")
                        render_color_swatches(dominant_colors)
                        
                        # Color distribution
                        distribution = color_analysis.get("color_distribution", [])
                        if distribution:
                            for cd in distribution[:5]:
                                col_a, col_b = st.columns([3, 1])
                                with col_a:
                                    st.progress(cd.get("percentage", 0) / 100)
                                with col_b:
                                    st.caption(f"{cd.get('hex', '')} ({cd.get('percentage', 0):.1f}%)")
                
                # Layout & Spacing
                with st.expander("📐 Layout & Spacing Analysis", expanded=True):
                    layout_feedback = feedback.get("layout_spacing", [])
                    if layout_feedback:
                        for item in layout_feedback:
                            render_feedback_item(item)
                    else:
                        st.info("No specific feedback for this category.")
                    
                    # Layout details
                    layout = results.get("layout_analysis", {})
                    balance = layout.get("balance", {})
                    if balance:
                        st.markdown("---")
                        col_a, col_b, col_c = st.columns(3)
                        with col_a:
                            st.metric("Horizontal Balance", f"{balance.get('horizontal_balance', 0):.0%}")
                        with col_b:
                            st.metric("Vertical Balance", f"{balance.get('vertical_balance', 0):.0%}")
                        with col_c:
                            st.metric("Quality", balance.get("quality", "Unknown").title())
                
                # CTA & Headlines
                with st.expander("🎯 CTA & Headline Placement", expanded=True):
                    cta_feedback = feedback.get("cta_headline", [])
                    if cta_feedback:
                        for item in cta_feedback:
                            render_feedback_item(item)
                    else:
                        st.info("No specific feedback for this category.")
                    
                    # CTA details
                    cta = results.get("cta_analysis", {})
                    if cta.get("cta_texts"):
                        st.markdown("---")
                        st.markdown("**Detected CTAs:**")
                        for cta_text in cta.get("cta_texts", []):
                            st.markdown(f"- `{cta_text}`")
                    
                    if cta.get("headlines"):
                        st.markdown("**Detected Headlines:**")
                        for headline in cta.get("headlines", []):
                            st.markdown(f"- {headline}")
                
                st.divider()
                
                # Analysis time
                st.caption(f"⏱️ Analysis completed in {results.get('analysis_time', 0):.2f} seconds")
                
                # Navigation to enhancement (placeholder)
                st.markdown("")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    if st.button("🎨 Proceed to Enhancement →", type="secondary", use_container_width=True):
                        st.info("Image Enhancement module coming soon! This feature will allow you to automatically apply improvements based on the analysis feedback.")
            
            else:
                st.error(f"Analysis failed: {results.get('error', 'Unknown error')}")
    
    else:
        # Welcome message when no image is uploaded
        st.markdown("""
        <div style="text-align: center; padding: 4rem 2rem; background: linear-gradient(135deg, #f5f7fa 0%, #e4e9f2 100%); border-radius: 12px;">
            <h2 style="color: #2c3e50;">👈 Upload an Image to Get Started</h2>
            <p style="color: #7f8c8d; font-size: 1.1rem;">
                Upload a marketing image from the sidebar to receive AI-powered analysis and improvement suggestions.
            </p>
            <br>
            <p style="color: #95a5a6;">
                Supported formats: JPG, JPEG, PNG
            </p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
