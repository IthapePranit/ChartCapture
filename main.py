#!/usr/bin/env python3
"""
Automated Bitcoin Trading Pattern Analysis Tool
Captures TradingView screenshots every 15 minutes and analyzes them for engulfing patterns
"""

import logging
import os
import sys
import threading
import time
from datetime import datetime
import pytz

from screenshot_capture import ScreenshotCapture
from pattern_analyzer import PatternAnalyzer
from web_app import WebApp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_analysis.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class TradingAnalysisBot:
    def __init__(self):
        self.screenshot_capture = ScreenshotCapture()
        self.pattern_analyzer = PatternAnalyzer()
        self.web_app = WebApp()
        self.is_running = False
        self.analysis_results = []
        self.last_screenshot_path = None
        self.ist_timezone = pytz.timezone('Asia/Kolkata')
        
    def analyze_current_chart(self):
        """Capture screenshot and analyze patterns"""
        try:
            logger.info("Starting chart analysis cycle")
            
            # Capture screenshot
            screenshot_path = self.screenshot_capture.capture_chart()
            if not screenshot_path:
                logger.error("Failed to capture screenshot")
                return
                
            self.last_screenshot_path = screenshot_path
            logger.info(f"Screenshot captured: {screenshot_path}")
            
            # Analyze patterns
            analysis_result = self.pattern_analyzer.analyze_patterns(screenshot_path)
            if analysis_result:
                # Use Indian timezone for timestamp
                ist_time = datetime.now(self.ist_timezone)
                analysis_result['timestamp'] = ist_time.isoformat()
                analysis_result['screenshot_path'] = screenshot_path
                
                # Keep only last 50 results
                self.analysis_results.append(analysis_result)
                if len(self.analysis_results) > 50:
                    self.analysis_results.pop(0)
                
                # Update web app with new results
                self.web_app.update_results(self.analysis_results)
                
                logger.info(f"Analysis completed: {analysis_result.get('pattern_detected', 'No pattern')}")
            else:
                logger.warning("Pattern analysis failed")
                
        except Exception as e:
            logger.error(f"Error during analysis cycle: {e}")
    
    def run_analysis_loop(self):
        """Main analysis loop - runs every 15 minutes"""
        logger.info("Starting 15-minute analysis loop")
        
        while self.is_running:
            try:
                self.analyze_current_chart()
                
                # Wait 15 minutes (900 seconds)
                wait_time = 900
                logger.info(f"Waiting {wait_time} seconds until next analysis")
                
                # Sleep in smaller chunks to allow for graceful shutdown
                for _ in range(wait_time):
                    if not self.is_running:
                        break
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                logger.info("Received interrupt signal")
                break
            except Exception as e:
                logger.error(f"Error in analysis loop: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def start(self):
        """Start the trading analysis bot"""
        try:
            logger.info("Starting Bitcoin Trading Pattern Analysis Tool")
            
            # Verify required environment variables
            if not os.getenv("GEMINI_API_KEY"):
                logger.error("GEMINI_API_KEY environment variable not set")
                return False
            
            self.is_running = True
            
            # Start web app in a separate thread
            web_thread = threading.Thread(target=self.web_app.run, daemon=True)
            web_thread.start()
            logger.info("Web interface started on http://localhost:5000")
            
            # Wait a moment for web app to start
            time.sleep(2)
            
            # Run initial analysis
            logger.info("Running initial analysis...")
            self.analyze_current_chart()
            
            # Start the main analysis loop
            self.run_analysis_loop()
            
        except KeyboardInterrupt:
            logger.info("Shutting down gracefully...")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
        finally:
            self.stop()
            
    def stop(self):
        """Stop the trading analysis bot"""
        self.is_running = False
        if hasattr(self.screenshot_capture, 'cleanup'):
            self.screenshot_capture.cleanup()
        logger.info("Trading analysis bot stopped")

def main():
    """Main entry point"""
    bot = TradingAnalysisBot()
    
    try:
        bot.start()
    except KeyboardInterrupt:
        logger.info("Received interrupt, shutting down...")
    finally:
        bot.stop()

if __name__ == "__main__":
    main()
