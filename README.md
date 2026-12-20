# AI Excel Product Creation Studio

A complete, production-ready Streamlit application that automatically creates premium Etsy digital products inspired by the product quality and presentation strategy of Priori Digital Studio.

## 📋 Overview

This application transforms natural language product requirements into complete digital products including:
- **Professional automated Excel workbooks** with multiple worksheets, formulas, and formatting
- **5-10 premium Etsy product listing thumbnails** in consistent visual style
- **One 5-15 second instructional product demonstration video**

Built with Google Gemini AI, OpenPyXL, Pillow, and MoviePy.

## 🚀 Quick Start

### 1. Create GitHub Repository

```bash
# Initialize git repo
git init
git add .
git commit -m "Initial commit: AI Excel Product Creation Studio"

# Create GitHub repository
# (Use GitHub CLI or website to create new repo)
git remote add origin git@github.com:YOUR_USERNAME/ai-excel-product-studio.git
git push -u origin master
```

### 2. Upload Project Files

Upload these files to your GitHub repository:
- `app.py` - Streamlit interface
- `ai_engine.py` - Google Gemini API integration
- `excel_engine.py` - Workbook creation engine
- `thumbnail_engine.py` - Etsy thumbnail generator
- `video_engine.py` - Video production module
- `voice_engine.py` - Audio input/processing
- `preview_engine.py` - Workbook preview renderer
- `validator.py` - Validation module
- `utils.py` - Shared utilities
- `requirements.txt` - Dependencies list
- `.streamlit/secrets.toml.example` - API config example
- `README.md` - This file

### 3. Obtain Google AI Studio API Key

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API key" in the sidebar
4. Create a new API key
5. Copy the key - you'll need this for the application

### 4. Add API Secrets

Create a `.streamlit` directory in your project root and add:

```toml
# .streamlit/secrets.toml
GOOGLE_API_KEY="your_google_ai_studio_api_key_here"
```

Or set as environment variable:
```bash
export GOOGLE_API_KEY="your_google_ai_studio_api_key_here"
```

### 5. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install system dependencies (FFmpeg for MoviePy)
# Ubuntu/Debian:
sudo apt-get update
sudo apt-get install -y ffmpeg

# macOS (Homebrew):
brew install ffmpeg

# Windows: Download from https://ffmpeg.org/download.html
```

### 6. Deploy on Streamlit Community Cloud

```bash
# 1. Push code to GitHub (see step 1)

# 2. Go to https://share.streamlit.io/

# 3. Click "New app"

# 4. Configure:
#    - Your GitHub repository
#    - Branch: main (or master)
#    - Main file path: app.py

# 5. Add secrets in Streamlit Cloud dashboard:
#    Settings > Secrets
    [secrets]
    GOOGLE_API_KEY = "your_google_ai_studio_api_key_here"

# 6. Click "Deploy"

# 7. Wait for deployment to complete
#    Your app will be available at: https://your-app-name--your-user-name.streamlit.app
```

## 📁 Project Structure

```
AI-Excel-Product-Creation-Studio/
├── app.py                      # Streamlit interface
├── ai_engine.py                # Google Gemini API integration
├── excel_engine.py             # Workbook creation engine
├── thumbnail_engine.py         # Etsy thumbnail generator
├── video_engine.py             # Video production module
├── voice_engine.py             # Audio input/processing
├── preview_engine.py           # Workbook preview renderer
├── validator.py                # Validation module
├── utils.py                    # Shared utilities
├── requirements.txt            # Dependencies
├── .streamlit/
│   └── secrets.toml.example    # API configuration example
└── README.md                   # Documentation
```

## 🛠️ Features

### Product Creation
- **Natural language prompts**: Describe any product and the AI will generate it
- **Reference image analysis**: Upload images for visual style inspiration
- **Voice commands**: Record voice instructions for product requirements
- **Theme system**: 4 premium themes (sage_green, navy_blue, rose_gold, midnight_black)

### Excel Workbook Generation
- Dynamic worksheet creation based on product category
- Multiple worksheet types: finance, planners, business, inventory, etc.
- Professional formatting with theme colors
- Formulas and calculations
- Data validation and dropdowns
- Conditional formatting
- Tables and filters
- Freeze panes
- KPI cards
- Charts and visualizations

### Etsy Thumbnails
- 5-10 high-quality PNG images (2000×1500 pixels, 4:3 ratio)
- Premium Etsy digital product aesthetic
- Consistent color scheme with workbooks
- Actual workbook structure and data used for thumbnail content
- Individual downloads and ZIP package

### Instructional Video
- 1080p output (1920×1080), 16:9 landscape format
- 5-15 second duration (configurable, default 10 seconds)
- Animated spreadsheet previews
- Consistent colors with workbook thumbnails
- Optional AI-generated voiceover
- Captions when voiceover enabled
- Background music (royalty-free only)

### AI Editor
- Text-based product modifications
- Voice command processing
- Consistent regeneration of all artifacts

## 📦 Generated Product Package

When you generate a product, you receive:

1. **Professional automated Excel workbook** (.xlsx)
   - Multiple interconnected worksheets
   - Automated formulas and calculations
   - Professional dashboard with KPI cards
   - Charts and visualizations
   - Data validation and dropdowns
   - Conditional formatting
   - Sample data and clear instructions

2. **5-10 Etsy listing thumbnails** (.png)
   - 2000 × 1500 pixels (4:3 aspect ratio)
   - Premium Etsy digital product aesthetic
   - Consistent visual identity
   - Individual download buttons
   - ZIP package download

3. **Short instructional video** (.mp4)
   - 1080p resolution, 16:9 format
   - 5-15 second duration
   - Product introduction, dashboard preview, main functionality
   - Feature demonstration
   - Final product presentation
   - Optional voiceover with captions

4. **Workbook instruction guide** (.pdf)
   - Step-by-step usage guide
   - Feature explanations
   - Tips and best practices

5. **Product blueprint** (.json)
   - Complete product specification
   - JSON schema validation
   - Ready for reproducible generation

## 🎯 Product Categories Supported

- **Personal Finance & Budgeting**: Budget trackers, expense reports, financial planners
- **Life & Productivity Planners**: Life planners, habit trackers, goal setting, calendars
- **Small Business Bookkeeping**: Invoice templates, expense tracking, profit/loss statements
- **Inventory Management**: Stock tracking, product catalogs, order management
- **Restaurant Management**: Menu planners, inventory, cost tracking
- **Sales & Profit Dashboards**: Revenue tracking, profit margins, KPI monitoring
- **Project Management**: Task trackers, timelines, resource allocation
- **Social Media Planners**: Content calendars, post scheduling, analytics
- **Business Calculators**: ROI calculators, break-even analysis, financial metrics

## 🎨 Theme System

Four premium color themes are available:

| Theme | Primary | Background | Accent | Text |
|-------|---------|------------|--------|------|
| **sage_green** | #8FA998 | #F5F9F2 | #C1D9C1 | #2E3B2F |
| **navy_blue** | #0A2740 | #E6F0FA | #FFD700 | #FFFFFF |
| **rose_gold** | #B76E79 | #FFF0F5 | #FDD8C7 | #2D1B20 |
| **midnight_black** | #1A1A2E | #16213E | #FD6B1A | #F1F1F1 |

## ⚠️ Important Notes

### API Key Security
- Never hardcode API keys in the source code
- Use Streamlit secrets or environment variables
- The app reads the API key from `.streamlit/secrets.toml` or `GOOGLE_API_KEY` env var
- API keys are not stored persistently

### File Generation Quality
- All Excel workbooks are generated deterministically from JSON blueprints
- Never executes arbitrary Python code from AI responses
- Uses OpenPyXL for Excel generation (recalculate with LibreOffice when available)
- Thumbnails use actual workbook data for content
- Videos use actual workbook previews for animations

### System Requirements
- Python 3.9+
- FFmpeg installed and available in PATH
- Google AI Studio API key with Gemini model access
- Sufficient memory for image/video processing

### Supported File Formats
- **Input**: PNG, JPG, JPEG, WEBP (reference images), WAV (voice)
- **Output**: .xlsx (Excel), .png (thumbnails), .mp4 (video), .pdf (guide), .json (blueprint)

## 🔧 Troubleshooting

### Common Issues

1. **"Gemini AI not available"**
   - Check your API key is correct
   - Ensure `GOOGLE_API_KEY` is set in secrets or environment
   - Verify you have access to Gemini models

2. **"FFmpeg not found"**
   - Install FFmpeg on your system
   - Ensure FFmpeg is in your PATH
   - Restart the application

3. **"Workbook generation failed"**
   - Check blueprint validation errors
   - Ensure theme is valid
   - Try a different product category

4. **"Thumbnail generation error"**
   - Verify workbook was generated first
   - Check theme colors are valid
   - Try regenerating

5. **"Video generation failed"**
   - Ensure FFmpeg is installed
   - Check video duration is reasonable
   - Try shorter duration (5-8 seconds)

### Getting Help
- Check the application logs in `app.log`
- Verify all dependencies are installed
- Ensure API key has proper permissions
- Review the console output for error details

## 📜 License

This project is open source and available for modification and distribution.

## 🙏 Acknowledgments

- Inspired by Priori Digital Studio's product quality and presentation strategy
- Built with Google Gen AI SDK
- Excel generation via OpenPyXL
- Image generation via Pillow
- Video production via MoviePy