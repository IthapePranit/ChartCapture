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
from datetime import datetime, timedelta
import pytz
import asyncio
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
# Ensure a compatible asyncio event loop policy on Windows
if sys.platform.startswith("win"):
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        # Best-effort: if policy cannot be set, continue with default
        pass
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
    
    def wait_for_next_15min_mark(self):
        """Wait until the next exact 15-minute mark (00, 15, 30, 45)"""
        now = datetime.now(self.ist_timezone)
        current_minute = now.minute
        
        # Calculate next 15-minute mark
        next_marks = [0, 15, 30, 45, 60]
        next_minute = None
        
        for mark in next_marks:
            if mark > current_minute:
                next_minute = mark
                break
        
        if next_minute is None or next_minute == 60:
            # Move to next hour
            next_time = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
        else:
            next_time = now.replace(minute=next_minute, second=0, microsecond=0)
        
        wait_seconds = (next_time - now).total_seconds()
        logger.info(f"Current time: {now.strftime('%H:%M:%S')} IST")
        logger.info(f"Next analysis at: {next_time.strftime('%H:%M:%S')} IST")
        logger.info(f"Waiting {wait_seconds:.0f} seconds until next 15-minute mark")
        
        # Sleep in smaller chunks to allow for graceful shutdown
        total_waited = 0
        while total_waited < wait_seconds and self.is_running:
            sleep_chunk = min(10, wait_seconds - total_waited)  # Sleep max 10 seconds at a time
            time.sleep(sleep_chunk)
            total_waited += sleep_chunk

    def run_analysis_loop(self):
        """Main analysis loop - runs at exact 15-minute intervals"""
        logger.info("Starting 15-minute analysis loop - will run at :00, :15, :30, :45 marks only")
        
        while self.is_running:
            try:
                # Wait for the next exact 15-minute mark
                self.wait_for_next_15min_mark()
                
                if not self.is_running:
                    break
                    
                # Run analysis at the exact 15-minute mark
                self.analyze_current_chart()
                    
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
            if not "AIzaSyAQeKBJsxvbACz8krl0UNlqHjDAIcfeA90":
                logger.error("GEMINI_API_KEY environment variable not set")
                return False
            
            self.is_running = True
            
            # Start web app in a separate thread
            web_thread = threading.Thread(target=self.web_app.run, daemon=True)
            web_thread.start()
            logger.info("Web interface started on http://localhost:5000")
            
            # Wait a moment for web app to start
            time.sleep(2)
            
            # Send startup notification
            try:
                self.pattern_analyzer.telegram_notifier.send_startup_notification()
            except Exception as e:
                logger.warning(f"Could not send startup notification: {e}")
            
            # Check if we're at a 15-minute mark, if so run initial analysis
            now = datetime.now(self.ist_timezone)
            if now.minute % 15 == 0 and now.second < 30:
                logger.info("Running initial analysis at 15-minute mark...")
                self.analyze_current_chart()
            else:
                logger.info("Waiting for next 15-minute mark before starting analysis...")
            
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
