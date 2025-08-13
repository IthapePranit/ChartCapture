# Bitcoin Trading Pattern Analysis Tool

## Overview

This is an automated Bitcoin trading pattern analysis tool that captures TradingView screenshots every 15 minutes and analyzes them for engulfing candlestick patterns using Google Gemini AI. The system provides a web interface to view real-time analysis results and trading recommendations.

## User Preferences

Preferred communication style: Simple, everyday language.
Pattern detection requirement: Only detect engulfing patterns in the latest 2 candles on the chart (rightmost edge). If no pattern exists in the most recent 2 candles, return "not found".
Timing requirement: Analysis should run only at exact 15-minute intervals (00, 15, 30, 45 minutes) in IST, not at random times.
Enhancement requirements: Multi-indicator confirmation system (RSI, MACD, Volume) and Telegram alerts for trading signals.

## System Architecture

### Application Structure
The application follows a modular architecture with four main components:
- **Main Controller** (`main.py`): Orchestrates the automated analysis cycle and coordinates between components
- **Screenshot Capture** (`screenshot_capture.py`): Uses Selenium WebDriver to capture TradingView Bitcoin chart screenshots
- **Pattern Analysis** (`pattern_analyzer.py`): Leverages Google Gemini 2.5 Flash to analyze charts for engulfing patterns
- **Web Interface** (`web_app.py`): Flask-based dashboard for displaying analysis results

### Frontend Architecture
- **Framework**: Vanilla JavaScript with Bootstrap 5.3.2 for UI components
- **Styling**: Custom CSS with Bitcoin-themed color scheme and responsive design
- **Icons**: Feather icons for consistent iconography
- **Real-time Updates**: Auto-refresh mechanism to display latest analysis results

### Backend Architecture
- **Language**: Python 3 with object-oriented design
- **Web Framework**: Flask for REST API endpoints and web interface
- **Browser Automation**: Selenium WebDriver with Chrome in headless mode
- **AI Integration**: Google Gemini API with structured response validation using Pydantic

### Data Flow
1. Automated screenshot capture at exact 15-minute intervals (00, 15, 30, 45 minutes IST) from TradingView
2. AI analysis of chart images for engulfing patterns (latest 2 candles only)
3. Multi-indicator analysis (RSI, MACD, Volume) for pattern confirmation
4. Combined analysis with confidence scoring and trade validation
5. Telegram alerts with detailed trading signals and chart screenshots
6. Real-time display through web interface with API endpoints

### Key Design Decisions
- **Headless Browser**: Chrome WebDriver configured for server environments without GUI
- **Structured AI Responses**: Pydantic models ensure consistent data format from Gemini API
- **Modular Components**: Separate classes for each major function enable independent testing and maintenance
- **Logging Strategy**: Comprehensive logging to both file and console for debugging and monitoring

## External Dependencies

### AI Services
- **Google Gemini 2.5 Flash**: Primary AI model for pattern recognition and trading analysis
- **Gemini API**: Requires GEMINI_API_KEY environment variable

### Web Scraping & Automation
- **Selenium WebDriver**: Chrome browser automation for TradingView screenshot capture
- **TradingView**: Source for Bitcoin/USDT chart data (BINANCE:BTCUSDT)

### Python Libraries
- **Flask**: Web framework for dashboard and API endpoints
- **google-genai**: Official Google Gemini client library
- **Pydantic**: Data validation and parsing for AI responses
- **selenium**: Browser automation and screenshot capture
- **python-telegram-bot**: Telegram bot integration for trading alerts
- **requests**: HTTP client for external API communications

### Frontend Dependencies
- **Bootstrap 5.3.2**: UI framework and responsive grid system
- **Feather Icons 4.29.0**: Icon library for interface elements

### Infrastructure Requirements
- **Chrome Browser**: Required for Selenium WebDriver screenshot capture
- **File System**: Local storage for screenshots and log files
- **Network Access**: Required for TradingView access and Gemini API calls