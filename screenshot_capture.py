"""
Screenshot capture module for TradingView Bitcoin charts
Uses Selenium WebDriver for automated chart screenshots
"""

import logging
import os
import time
from datetime import datetime
from pathlib import Path
import pytz

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

logger = logging.getLogger(__name__)

class ScreenshotCapture:
    def __init__(self):
        self.driver = None
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        self.chart_url = "https://www.tradingview.com/chart/?symbol=BINANCE:BTCUSDT"
        self.ist_timezone = pytz.timezone('Asia/Kolkata')
        self.setup_driver()
    
    def setup_driver(self):
        """Initialize Chrome WebDriver with optimal settings"""
        try:
            options = Options()
            
            # Headless mode for server environments
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-web-security")
            options.add_argument("--allow-running-insecure-content")
            options.add_argument("--ignore-certificate-errors")
            options.add_argument("--ignore-ssl-errors")
            options.add_argument("--ignore-certificate-errors-spki-list")
            
            # Use chromium binary installed by Nix
            options.binary_location = "/nix/store/qa9cnw4v5xkxyip6mb9kxqfq1z4x2dx1-chromium-138.0.7204.100/bin/chromium"
            
            # User agent to avoid detection
            options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Use system chromedriver
            from selenium.webdriver.chrome.service import Service
            service = Service("/nix/store/8zj50jw4w0hby47167kqqsaqw4mm5bkd-chromedriver-unwrapped-138.0.7204.100/bin/chromedriver")
            self.driver = webdriver.Chrome(service=service, options=options)
                
            self.driver.set_page_load_timeout(30)
            
            logger.info("Chrome WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            self.driver = None
    
    def wait_for_chart_load(self, timeout=20):
        """Wait for TradingView chart to fully load"""
        try:
            wait = WebDriverWait(self.driver, timeout)
            
            # Wait for chart container to be present
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "chart-container")))
            
            # Additional wait for chart to render
            time.sleep(5)
            
            logger.info("Chart loaded successfully")
            return True
            
        except TimeoutException:
            logger.warning("Chart loading timeout")
            return False
        except Exception as e:
            logger.error(f"Error waiting for chart: {e}")
            return False
    
    def set_timeframe(self, timeframe="15"):
        """Set chart timeframe using keyboard shortcut"""
        try:
            # Find body element and send timeframe shortcut
            body = self.driver.find_element(By.TAG_NAME, "body")
            body.send_keys(timeframe)
            
            # Wait for timeframe to change
            time.sleep(3)
            
            logger.info(f"Timeframe set to {timeframe} minutes")
            return True
            
        except Exception as e:
            logger.warning(f"Could not set timeframe: {e}")
            return False
    
    def capture_chart(self):
        """Capture Bitcoin chart screenshot"""
        try:
            # Reinitialize driver if needed
            if not self.driver:
                self.setup_driver()
                if not self.driver:
                    return None
            
            logger.info("Loading TradingView Bitcoin chart...")
            
            # Navigate to chart
            self.driver.get(self.chart_url)
            
            # Wait for chart to load
            if not self.wait_for_chart_load():
                logger.error("Chart failed to load properly")
                return None
            
            # Set 15-minute timeframe
            self.set_timeframe("15")
            
            # Generate filename with Indian timezone timestamp
            ist_time = datetime.now(self.ist_timezone)
            timestamp = ist_time.strftime("%Y%m%d_%H%M%S")
            screenshot_path = self.screenshots_dir / f"btc_15min_{timestamp}.png"
            
            # Take screenshot
            success = self.driver.save_screenshot(str(screenshot_path))
            
            if success and screenshot_path.exists():
                logger.info(f"Screenshot saved: {screenshot_path}")
                return str(screenshot_path)
            else:
                logger.error("Screenshot capture failed")
                return None
                
        except WebDriverException as e:
            logger.error(f"WebDriver error during screenshot: {e}")
            self.restart_driver()
            return None
        except Exception as e:
            logger.error(f"Unexpected error during screenshot: {e}")
            return None
    
    def restart_driver(self):
        """Restart WebDriver after error"""
        try:
            if self.driver:
                self.driver.quit()
            self.driver = None
            
            # Wait before restarting
            time.sleep(5)
            self.setup_driver()
            
            logger.info("WebDriver restarted")
            
        except Exception as e:
            logger.error(f"Error restarting driver: {e}")
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            logger.info("Screenshot capture cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup()
