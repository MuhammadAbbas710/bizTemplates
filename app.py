"""Main Streamlit application for AI Excel Product Creation Studio."""

import streamlit as st
import io
import sys
import os
import logging
from typing import Dict, Any, Optional, List

# Import all engine modules
from ai_engine import AIEngine, get_ai_engine, BLUEPRINT_SCHEMA
from excel_engine import create_workbook_from_blueprint, ExcelEngine, WorkbookValidator
from thumbnail_engine import ThumbnailEngine
from video_engine import create_video_from_metadata, VideoEngine
from voice_engine import VoiceEngine, get_voice_engine
from preview_engine import PreviewEngine, create_preview_from_blueprint
from validator import BlueprintValidator
from utils import (
    get_theme_color,
    hex_to_rgb,
    rgb_to_hex,
    THEMES,
    DEFAULT_THEME,
    format_currency,
    format_percentage,
    generate_product_id,
    safe_filename,
    bytes_to_base64,
    base64_to_bytes,
    validate_filename,
    setup_logging,
    log_event,
    APP_NAME,
    APP_VERSION
)

# Configure logging
log_path = setup_logging("app.log")
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="AI Excel Product Creation Studio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for premium look
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #8FA998;
        --background-color: #F5F9F2;
        --accent-color: #C1D9C1;
        --text-color: #2E3B2F;
    }

    /* Reduce padding and margin */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    /* Custom sidebar styling */
    .css-1d3-ml2 {
        background-color: var(--background-color);
    }

    /* Headers */
    h1, h2, h3, h4 {
        color: var(--primary-color) !important;
    }

    /* Buttons */
    .stButton > button {
        background-color: var(--primary-color);
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
    }

    .stButton > button:hover {
        background-color: var(--accent-color);
        color: var(--text-color);
        transform: translateY(-1px);
    }

    /* Text inputs */
    .stTextInput > div > div > input {
        border: 1px solid #DDD;
        border-radius: 4px;
        padding: 0.5rem;
    }

    /* Select boxes */
    .stSelectbox > div > div > div {
        border: 1px solid #DDD;
        border-radius: 4px;
    }

    /* Tabs */
    .stTabs > button {
        background-color: transparent;
        color: var(--primary-color);
    }

    .stTabs > button:hover {
        background-color: var(--accent-color);
        color: var(--text-color);
    }

    .stTabs button[aria-selected="true"] {
        background-color: var(--primary-color);
        color: white;
    }

    /* Download buttons */
    .stDownloadButton > button {
        background-color: var(--primary-color);
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
    }

    /* Success/error messages */
    .stSuccess {
        background-color: #E6F3FF;
        border: 1px solid var(--primary-color);
    }

    .stError {
        background-color: #FFE6E6;
        border: 1px solid #FF6B6B;
    }

    .stWarning {
        background-color: #FFFBEB;
        border: 1px solid #FFD700;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "initialized" not in st.session_state:
        st.session_state.initialized = True
        st.session_state.prompt = ""
        st.session_state.theme = DEFAULT_THEME
        st.session_state.blueprint = None
        st.session_state.workbook_bytes = None
        st.session_state.thumbnail_bytes = None
        st.session_state.video_bytes = None
        st.session_state.voice_audio = None
        st.session_state.product_name = ""
        st.session_state.product_description = ""
        st.session_state.generation_step = "inputs"
        st.session_state.generation_history = []
        st.session_state.ai_engine = get_ai_engine()
        st.session_state.excel_engine = ExcelEngine(theme=DEFAULT_THEME)
        st.session_state.voice_engine = get_voice_engine(api_key="")
        st.session_state.preview_engine = PreviewEngine(theme=DEFAULT_THEME)


def render_sidebar():
    """Render the application sidebar."""
    with st.sidebar:
        st.title("⚙️ Configuration")

        # API Configuration
        st.subheader("🔑 API Configuration")

        # Try to get API key from secrets first, then env var, then text input
        stored_api_key = ""
        if hasattr(st, 'secrets') and 'GOOGLE_API_KEY' in st.secrets:
            stored_api_key = st.secrets["GOOGLE_API_KEY"]
        elif os.environ.get("GOOGLE_API_KEY"):
            stored_api_key = os.environ["GOOGLE_API_KEY"]

        if stored_api_key:
            st.success("✓ API key configured (from secrets/environment)")
            api_key = stored_api_key
            st.session_state.api_key = api_key
        else:
            api_key = st.text_input(
                "Google AI Studio API Key",
                type="password",
                help="Enter your Google AI Studio API key",
                value=st.session_state.get("api_key", ""),
                placeholder="Get key at https://aistudio.google.com/"
            )
            st.session_state.api_key = api_key

        # Warning if no API key
        if not api_key:
            st.warning("⚠️ API key required to generate products")

        # Theme selection
        st.subheader("🎨 Theme Selection")
        theme_options = ["sage_green", "navy_blue", "rose_gold", "midnight_black"]
        selected_theme = st.selectbox(
            "Product Theme",
            options=theme_options,
            index=theme_options.index(st.session_state.theme) if st.session_state.theme in theme_options else 0,
            help="Select color theme for workbooks and thumbnails"
        )
        if selected_theme != st.session_state.theme:
            st.session_state.theme = selected_theme
            # Reinitialize engines with new theme
            st.session_state.excel_engine = ExcelEngine(theme=selected_theme)
            # Refresh any generated content
            if st.session_state.blueprint:
                st.session_state.workbook_bytes = create_workbook_from_blueprint(
                    st.session_state.blueprint,
                    theme=selected_theme
                )

        # Quick stats
        if st.session_state.blueprint:
            st.success("✓ Blueprint loaded")
            product_name = st.session_state.blueprint.get("metadata", {}).get(
                "product_name", "Unknown"
            )
            st.caption(f"Product: {product_name}")
            st.caption(f"Worksheets: {len(st.session_state.blueprint.get('worksheets', []))}")

        # Previous generations status
        st.divider()
        st.subheader("📜 Generation History")
        if st.session_state.generation_history:
            for i, entry in enumerate(st.session_state.generation_history[-3:], 1):
                st.caption(f"{i}. {entry}")
        else:
            st.caption("No previous generations")

        st.divider()
        st.info(f"v{APP_VERSION}\n{APP_NAME}")


def render_create_product_tab():
    """Render the Create Product tab."""
    st.header("📝 Create Product")

    col1, col2 = st.columns([3, 1])

    with col1:
        st.subheader("Product Prompt")
        product_prompt = st.text_area(
            "Enter product requirements",
            placeholder="Example: Create a complete automated Life Planner with budgeting, habit tracking, goal tracking, calendar and interactive dashboard.",
            height=150,
            value=st.session_state.prompt,
            key="product_prompt_input"
        )

    with col2:
        st.subheader("Reference Image")
        reference_image = st.file_uploader(
            "Upload reference image (PNG, JPG, JPEG, WEBP)",
            type=["png", "jpg", "jpeg", "webp"],
            help="Analyze layout, colors, and composition for visual inspiration"
        )

        # Analyze reference image if provided
        if reference_image is not None:
            st.image(reference_image, reference_image=True, width=200)

    # Voice input section
    st.subheader("🎤 Voice Assistant")
    voice_audio = st.file_uploader(
        "Upload voice recording (WAV format)",
        type=["wav"],
        help="Record voice instructions for product requirements",
        key="voice_input"
    )

    # Process voice if uploaded
    if voice_audio is not None and st.session_state.ai_engine:
        with st.spinner("Transcribing voice..."):
            transcribed_text, error = st.session_state.ai_engine.transcribe_audio(voice_audio.read())
            if error:
                st.error(f"Transcription error: {error}")
            else:
                st.success(f"Transcribed: {transcribed_text}")
                # Combine with existing prompt
                if product_prompt:
                    product_prompt = f"{product_prompt} | Voice: {transcribed_text}"
                else:
                    product_prompt = transcribed_text

    # Theme display
    theme_colors = THEMES.get(st.session_state.theme, THEMES[DEFAULT_THEME])
    col1, col2 = st.columns([2, 1])
    with col1:
        st.info(f"**Selected Theme:** {st.session_state.theme}")
    with col2:
        st.markdown(f"""
        <div style="
            background: {theme_colors['background']};
            color: {theme_colors['text']};
            padding: 1rem;
            border-radius: 4px;
            border: 1px solid {theme_colors['primary']};
        ">
            Primary: {theme_colors['primary']}<br>
            Background: {theme_colors['background']}<br>
            Accent: {theme_colors['accent']}<br>
            Text: {theme_colors['text']}
        </div>
        """, unsafe_allow_html=True)

    # Generate button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        generate_clicked = st.button("🚀 Generate Product", type="primary", use_container_width=True)

    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            # Reset session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            initialize_session_state()
            st.rerun()

    with col3:
        if st.button("ℹ️ Help", use_container_width=True):
            st.info(
                "This app generates premium Etsy digital products from your requirements. "
                "Provide a product prompt, optionally upload a reference image, and use voice commands. "
                "The AI will create a blueprint, then generate Excel workbooks, thumbnails, and videos."
            )

    # Process generation
    if generate_clicked:
        if not product_prompt.strip():
            st.error("Please enter a product prompt.")
            return

        if not st.session_state.ai_engine.is_available():
            st.error("Gemini AI not available. Please check your API key.")
            return

        with st.spinner("🤖 Generating product blueprint..."):
            # Generate blueprint
            blueprint, error = st.session_state.ai_engine.generate_blueprint(
                product_prompt=product_prompt,
                reference_image_description="Reference image analysis",
                voice_command=None,
                category=None,
                theme=st.session_state.theme
            )

            if error:
                st.error(f"Blueprint generation error: {error}")
                logger.error(f"Blueprint error: {error}")
                return

            # Validate blueprint
            validator = BlueprintValidator()
            is_valid, validation_errors = validator.validate(blueprint)

            if not is_valid:
                st.error("Blueprint validation failed:")
                for err in validation_errors:
                    st.error(f"  - {err}")
                return

            # Store blueprint
            st.session_state.blueprint = blueprint
            st.session_state.prompt = product_prompt
            st.session_state.product_name = blueprint.get("metadata", {}).get(
                "product_name", "Product"
            )
            st.session_state.product_description = blueprint.get("metadata", {}).get(
                "purpose", ""
            )

            # Create workbook
            with st.spinner("📊 Creating Excel workbook..."):
                try:
                    workbook_bytes = create_workbook_from_blueprint(
                        blueprint,
                        theme=st.session_state.theme
                    )
                    st.session_state.workbook_bytes = workbook_bytes
                    logger.info("Workbook created successfully")
                except Exception as e:
                    st.error(f"Workbook creation error: {e}")
                    logger.error(f"Workbook creation error: {e}")
                    return

            # Generate thumbnails
            with st.spinner("🖼️ Generating thumbnails..."):
                try:
                    thumbnail_engine = ThumbnailEngine(theme=st.session_state.theme)
                    thumbnails = thumbnail_engine.generate_thumbnails(
                        product_name=st.session_state.product_name,
                        product_description=st.session_state.product_description,
                        product_metadata=blueprint,
                        theme=st.session_state.theme
                    )
                    st.session_state.thumbnail_bytes = thumbnails
                    # Generate ZIP
                    zip_engine = ThumbnailEngine(theme=st.session_state.theme)
                    zip_bytes = zip_engine.generate_zip_package(thumbnails)
                    st.session_state.zip_bytes = zip_bytes
                    logger.info(f"Generated {len(thumbnails)} thumbnails")
                except Exception as e:
                    st.error(f"Thumbnail generation error: {e}")
                    logger.error(f"Thumbnail generation error: {e}")
                    return

            # Generate video
            with st.spinner("🎬 Generating video..."):
                try:
                    video_engine = VideoEngine(theme=st.session_state.theme, duration=10)
                    video_bytes = create_video_from_metadata(
                        product_name=st.session_state.product_name,
                        product_description=st.session_state.product_description,
                        product_metadata=blueprint,
                        voice_audio=st.session_state.voice_audio,
                        duration=10,
                        output_format="mp4"
                    )
                    st.session_state.video_bytes = video_bytes
                    logger.info("Video created successfully")
                except Exception as e:
                    st.error(f"Video generation error: {e}")
                    logger.error(f"Video generation error: {e}")
                    # Continue without video

            # Add to generation history
            generation_status = f"Generated: {st.session_state.product_name} ({st.session_state.theme} theme)"
            st.session_state.generation_history.append(generation_status)

            # Rerun to show results
            st.rerun()


def render_workbook_tab():
    """Render the Workbook tab."""
    st.header("📊 Workbook")

    if not st.session_state.blueprint:
        st.info("Generate a product first to see the workbook.")
        return

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Workbook Blueprint Summary")
        summary = create_preview_from_blueprint(
            st.session_state.blueprint,
            theme=st.session_state.theme
        )

        # Display summary
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Product", summary.get("product_name", "N/A"))
            st.metric("Category", summary.get("category", "N/A").replace("_", " ").title())
        with col_b:
            st.metric("Theme", summary.get("theme", "N/A").title())
            st.metric("Worksheets", summary.get("worksheet_count", 0))

        st.metric("KPIs", summary.get("kpi_count", 0))
        st.metric("Total Columns", summary.get("total_columns", 0))
        st.metric("Has Dashboard", "Yes" if summary.get("has_dashboard") else "No")

    with col2:
        st.subheader("Download Excel")
        if st.session_state.workbook_bytes:
            st.download_button(
                label="📥 Download .xlsx",
                data=st.session_state.workbook_bytes,
                file_name=f"{safe_filename(st.session_state.product_name)}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

            # Preview table
            st.write("Workbook Preview:")
            try:
                # Read workbook for preview
                import openpyxl
                wb = openpyxl.load_workbook(
                    io.BytesIO(st.session_state.workbook_bytes.read() if hasattr(st.session_state.workbook_bytes, 'read') else st.session_state.workbook_bytes),
                    data_only=True
                )

                for sheet_name in wb.sheetnames[:3]:  # Show first 3 sheets
                    ws = wb[sheet_name]
                    st.caption(f"**{sheet_name}**")
                    # Show headers
                    headers = []
                    for col in range(1, ws.max_column + 1):
                        cell_val = ws.cell(row=3, column=col).value
                        if cell_val:
                            headers.append(str(cell_val))
                    if headers:
                        st.write(f"  Headers: {', '.join(headers[:5])}")
            except Exception as e:
                st.caption(f"Preview error: {e}")
        else:
            st.info("Workbook generation in progress...")

    # Detailed blueprint view
    with st.expander("📋 Full Blueprint JSON", expanded=False):
        st.json(st.session_state.blueprint, expanded=False)


def render_thumbnails_tab():
    """Render the Thumbnails tab."""
    st.header("🖼️ Thumbnails")

    if not st.session_state.thumbnail_bytes:
        st.info("Thumbnails will appear after product generation.")
        return

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Generated Thumbnails")

        # Display thumbnails in a gallery
        num_thumbs = len(st.session_state.thumbnail_bytes)
        cols_per_row = 3

        for i in range(0, num_thumbs, cols_per_row):
            cols = st.columns(cols_per_row)
            for j in range(cols_per_row):
                idx = i + j
                if idx < num_thumbs:
                    with cols[j]:
                        # Display thumbnail
                        thumb_data = st.session_state.thumbnail_bytes[idx].getvalue()
                        st.image(
                            thumb_data,
                            use_container_width=True,
                            caption=f"Thumbnail {idx + 1}"
                        )

                        # Download button
                        st.download_button(
                            label="📥",
                            data=thumb_data,
                            file_name=f"thumbnail_{idx+1}.png",
                            mime="image/png",
                            use_container_width=True,
                            key=f"dl_thumb_{idx}"
                        )

    with col2:
        st.subheader("Downloads")

        # Individual thumbnails
        if st.session_state.thumbnail_bytes:
            for i, thumb in enumerate(st.session_state.thumbnail_bytes):
                thumb_data = thumb.getvalue()
                st.download_button(
                    label=f"Thumbnail {i+1}",
                    data=thumb_data,
                    file_name=f"thumbnail_{i+1}.png",
                    mime="image/png",
                    use_container_width=True,
                    key=f"dl_individual_{i}"
                )

        # ZIP download
        if st.session_state.get("zip_bytes"):
            st.download_button(
                label="📦 Download ZIP Package",
                data=st.session_state.zip_bytes,
                file_name=f"{safe_filename(st.session_state.product_name)}_thumbnails.zip",
                mime="application/zip",
                use_container_width=True
            )

        # Download all as separate PNGs
        st.caption(f"Total: {len(st.session_state.thumbnail_bytes)} thumbnails")

    # Blueprint info
    if st.session_state.blueprint:
        with st.expander("📋 Blueprint Reference", expanded=False):
            st.write(f"**Product:** {st.session_state.product_name}")
            st.write(f"**Description:** {st.session_state.product_description[:100]}...")
            st.caption(f"Theme: {st.session_state.theme}")


def render_video_tab():
    """Render the Video tab."""
    st.header("🎬 Video")

    # Duration selector
    col1, col2 = st.columns([1, 1])
    with col1:
        duration = st.select_slider(
            "Video Duration (seconds)",
            options=[5, 8, 10, 12, 15],
            value=st.session_state.get("video_duration", 10)
        )
        st.session_state.video_duration = duration

    with col2:
        include_voiceover = st.checkbox(
            "Include Voiceover",
            value=st.session_state.get("include_voiceover", False)
        )
        st.session_state.include_voiceover = include_voiceover

    if not st.session_state.blueprint:
        st.info("Generate a product first to see the video.")
        return

    # Generate video button
    if st.button("🎬 Generate Video", type="primary", use_container_width=True):
        with st.spinner("🎬 Generating product video..."):
            try:
                video_engine = VideoEngine(
                    theme=st.session_state.theme,
                    duration=duration
                )

                voice_audio = None
                if include_voiceover and st.session_state.get("voice_audio"):
                    voice_audio = st.session_state.voice_audio

                video_bytes = create_video_from_metadata(
                    product_name=st.session_state.product_name,
                    product_description=st.session_state.product_description,
                    product_metadata=st.session_state.blueprint,
                    voice_audio=voice_audio,
                    duration=duration,
                    output_format="mp4"
                )

                st.session_state.video_bytes = video_bytes
                st.success("Video generated successfully!")

            except Exception as e:
                st.error(f"Video generation error: {e}")
                logger.error(f"Video generation error: {e}")

    # Display video if generated
    if st.session_state.video_bytes:
        st.subheader("Video Preview")

        # Display video
        st.video(st.session_state.video_bytes)

        # Download button
        st.download_button(
            label="📥 Download .mp4",
            data=st.session_state.video_bytes,
            file_name=f"{safe_filename(st.session_state.product_name)}_demo.mp4",
            mime="video/mp4",
            use_container_width=True
        )


def render_ai_editor_tab():
    """Render the AI Editor tab."""
    st.header("✏️ AI Editor")

    if not st.session_state.blueprint:
        st.info("Generate a product first to edit.")
        return

    st.subheader("Request Changes")

    # Text-based editing
    st.write("**Text Commands:**")
    text_command = st.text_input(
        "Enter editing command",
        placeholder="Examples: 'Add monthly dashboard', 'Change theme to sage green', 'Add inventory tracker'",
        help="Use natural language to modify the product"
    )

    # Voice-based editing
    st.write("**Voice Commands:**")
    voice_command_file = st.file_uploader(
        "Upload voice command (WAV)",
        type=["wav"],
        help="Record voice instruction for editing"
    )

    if st.button("🔄 Apply Changes", type="primary", use_container_width=True):
        with st.spinner("Applying changes..."):
            # Gather changes from text or voice
            changes_made = []

            if text_command.strip():
                # Use AI to enhance blueprint
                with st.spinner("Processing text command..."):
                    enhanced_blueprint, error = st.session_state.ai_engine.enhance_blueprint_with_voice(
                        st.session_state.blueprint,
                        text_command
                    )

                    if error:
                        st.error(f"Error processing command: {error}")
                    elif enhanced_blueprint:
                        st.session_state.blueprint = enhanced_blueprint

                        # Regenerate workbook
                        try:
                            workbook_bytes = create_workbook_from_blueprint(
                                enhanced_blueprint,
                                theme=st.session_state.theme
                            )
                            st.session_state.workbook_bytes = workbook_bytes
                            changes_made.append("Workbook regenerated")
                        except Exception as e:
                            st.error(f"Workbook regeneration error: {e}")

                        # Regenerate thumbnails
                        try:
                            thumbnail_engine = ThumbnailEngine(theme=st.session_state.theme)
                            thumbnails = thumbnail_engine.generate_thumbnails(
                                product_name=st.session_state.product_name,
                                product_description=st.session_state.product_description,
                                product_metadata=enhanced_blueprint,
                                theme=st.session_state.theme
                            )
                            st.session_state.thumbnail_bytes = thumbnails
                            zip_engine = ThumbnailEngine(theme=st.session_state.theme)
                            zip_bytes = zip_engine.generate_zip_package(thumbnails)
                            st.session_state.zip_bytes = zip_bytes
                            changes_made.append("Thumbnails regenerated")
                        except Exception as e:
                            st.error(f"Thumbnail regeneration error: {e}")

                        # Regenerate video
                        try:
                            video_engine = VideoEngine(theme=st.session_state.theme, duration=10)
                            video_bytes = create_video_from_metadata(
                                product_name=st.session_state.product_name,
                                product_description=st.session_state.product_description,
                                product_metadata=enhanced_blueprint,
                                voice_audio=st.session_state.voice_audio,
                                duration=10,
                                output_format="mp4"
                            )
                            st.session_state.video_bytes = video_bytes
                            changes_made.append("Video regenerated")
                        except Exception as e:
                            st.error(f"Video regeneration error: {e}")

                        st.success(f"Changes applied! {', '.join(changes_made)}")
                        st.rerun()
                    else:
                        st.error("Failed to process command")

            elif voice_command_file is not None:
                # Process voice command
                with st.spinner("Processing voice command..."):
                    # Save voice to temp
                    voice_engine = st.session_state.voice_engine
                    temp_path = voice_engine.save_audio_to_temp(voice_command_file.read())

                    if temp_path:
                        # Transcribe
                        transcribed_text, error = voice_engine.transcribe_audio(
                            open(temp_path, "rb").read()
                        )

                        if error:
                            st.error(f"Transcription error: {error}")
                        elif transcribed_text:
                            # Process as text command
                            st.info(f"Transcribed: {transcribed_text}")
                            # Recursively process as text command
                            st.session_state[f"text_command_{len(st.session_state.generation_history)}"] = transcribed_text
                            st.rerun()
                        else:
                            st.error("Failed to transcribe voice")

                        # Cleanup
                        voice_engine.cleanup_temp_file(temp_path)

    # Show current state
    with st.expander("📊 Current Product State", expanded=False):
        if st.session_state.blueprint:
            metadata = st.session_state.blueprint.get("metadata", {})
            st.write(f"**Product Name:** {metadata.get('product_name', 'N/A')}")
            st.write(f"**Description:** {metadata.get('purpose', 'N/A')[:100]}...")
            st.write(f"**Category:** {st.session_state.blueprint.get('category', 'N/A')}")
            st.write(f"**Theme:** {st.session_state.blueprint.get('theme', 'N/A')}")
            st.write(f"**Worksheets:** {len(st.session_state.blueprint.get('worksheets', []))}")


def main():
    """Main application entry point."""
    # Initialize session state
    initialize_session_state()

    # Render sidebar
    render_sidebar()

    # Create tabs
    tabs = st.tabs([
        "📝 Create Product",
        "📊 Workbook",
        "🖼️ Thumbnails",
        "🎬 Video",
        "✏️ AI Editor"
    ])

    # Render each tab
    with tabs[0]:
        render_create_product_tab()

    with tabs[1]:
        render_workbook_tab()

    with tabs[2]:
        render_thumbnails_tab()

    with tabs[3]:
        render_video_tab()

    with tabs[4]:
        render_ai_editor_tab()

    # Footer
    st.divider()
    st.caption(
        "AI Excel Product Creation Studio | Premium Etsy Digital Products Generator"
    )


if __name__ == "__main__":
    main()