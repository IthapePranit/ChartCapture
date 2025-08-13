"""
Telegram notification system for Bitcoin trading alerts
Sends real-time trading signals and analysis updates
"""

import logging
import os
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from telegram import Bot
from telegram.error import TelegramError
import pytz

logger = logging.getLogger(__name__)

class TelegramNotifier:
    """Telegram bot for sending trading alerts"""
    
    def __init__(self):
        self.bot = None
        self.chat_id = None
        self.setup_telegram()
    
    def setup_telegram(self):
        """Initialize Telegram bot"""
        try:
            bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
            chat_id = os.environ.get("TELEGRAM_CHAT_ID")
            
            if not bot_token:
                logger.warning("TELEGRAM_BOT_TOKEN not found - Telegram alerts disabled")
                return
                
            if not chat_id:
                logger.warning("TELEGRAM_CHAT_ID not found - Telegram alerts disabled")
                return
            
            self.bot = Bot(token=bot_token)
            self.chat_id = chat_id
            
            logger.info("Telegram notifier initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Telegram bot: {e}")
            self.bot = None
    
    async def send_pattern_alert(self, pattern_type: str, confidence: float, 
                               indicator_data: Optional[Dict], screenshot_path: str = None):
        """Send pattern detection alert"""
        try:
            if not self.bot:
                logger.warning("Telegram bot not configured - skipping alert")
                return False
            
            # Get IST timestamp
            ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
            timestamp = ist_time.strftime("%Y-%m-%d %H:%M:%S IST")
            
            # Create alert message
            if pattern_type == "none":
                message = f"🔍 *Bitcoin Pattern Analysis*\n"
                message += f"⏰ {timestamp}\n"
                message += f"📊 *Result:* No engulfing pattern found in latest 2 candles\n"
                
                if indicator_data:
                    message += f"\n📈 *Current Indicators:*\n"
                    message += f"• RSI: {indicator_data.get('rsi_value', 'N/A')} ({indicator_data.get('rsi_signal', 'N/A')})\n"
                    message += f"• MACD: {indicator_data.get('macd_signal_type', 'N/A')}\n"
                    message += f"• Volume: {indicator_data.get('volume_status', 'N/A')}\n"
                    message += f"• Trend: {indicator_data.get('trend_direction', 'N/A')}\n"
            
            else:
                # Pattern detected
                emoji = "🟢" if pattern_type == "bullish_engulfing" else "🔴"
                signal = "BUY" if pattern_type == "bullish_engulfing" else "SELL"
                
                message = f"{emoji} *BITCOIN TRADING ALERT* {emoji}\n"
                message += f"⏰ {timestamp}\n"
                message += f"📊 *Pattern:* {pattern_type.replace('_', ' ').title()}\n"
                message += f"🎯 *Signal:* {signal}\n"
                message += f"📈 *Confidence:* {confidence:.1%}\n"
                
                if indicator_data:
                    message += f"\n📊 *Indicator Confirmation:*\n"
                    message += f"• RSI: {indicator_data.get('rsi_value', 'N/A'):.1f} ({indicator_data.get('rsi_signal', 'N/A')})\n"
                    message += f"• MACD: {indicator_data.get('macd_signal_type', 'N/A').replace('_', ' ')}\n"
                    message += f"• Volume: {indicator_data.get('volume_status', 'N/A')}\n"
                    message += f"• Market Strength: {indicator_data.get('market_strength', 'N/A')}\n"
                    message += f"• Confluence Score: {indicator_data.get('confluence_score', 0):.1%}\n"
                    message += f"• Recommendation: {indicator_data.get('trade_recommendation', 'N/A').replace('_', ' ').upper()}\n"
                
                message += f"\n⚠️ *Risk Management:*\n"
                message += f"• Always use stop losses\n"
                message += f"• Position size according to risk tolerance\n"
                message += f"• Wait for candle close confirmation\n"
            
            # Send message
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown'
            )
            
            # Send screenshot if available
            if screenshot_path and os.path.exists(screenshot_path):
                try:
                    with open(screenshot_path, 'rb') as photo:
                        await self.bot.send_photo(
                            chat_id=self.chat_id,
                            photo=photo,
                            caption=f"📊 Bitcoin 15min Chart - {timestamp}"
                        )
                except Exception as e:
                    logger.warning(f"Could not send screenshot: {e}")
            
            logger.info(f"Telegram alert sent successfully for {pattern_type}")
            return True
            
        except TelegramError as e:
            logger.error(f"Telegram error sending alert: {e}")
            return False
        except Exception as e:
            logger.error(f"Error sending Telegram alert: {e}")
            return False
    
    def send_pattern_alert_sync(self, pattern_type: str, confidence: float, 
                              indicator_data: Optional[Dict], screenshot_path: str = None):
        """Synchronous wrapper for pattern alert"""
        try:
            # Run async function in event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.send_pattern_alert(pattern_type, confidence, indicator_data, screenshot_path)
            )
            
            loop.close()
            return result
            
        except Exception as e:
            logger.error(f"Error in sync telegram alert: {e}")
            return False
    
    async def send_system_status(self, message: str):
        """Send system status update"""
        try:
            if not self.bot:
                return False
            
            ist_time = datetime.now(pytz.timezone('Asia/Kolkata'))
            timestamp = ist_time.strftime("%Y-%m-%d %H:%M:%S IST")
            
            status_message = f"🤖 *Bitcoin Trading Bot Status*\n"
            status_message += f"⏰ {timestamp}\n"
            status_message += f"📝 {message}\n"
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=status_message,
                parse_mode='Markdown'
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending status update: {e}")
            return False
    
    def send_startup_notification(self):
        """Send notification when bot starts"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.send_system_status("🚀 Bitcoin Trading Bot started successfully! Monitoring for engulfing patterns every 15 minutes.")
            )
            
            loop.close()
            return result
            
        except Exception as e:
            logger.error(f"Error sending startup notification: {e}")
            return False