"""
Pattern analysis module using Google Gemini 2.5 Flash
Analyzes Bitcoin chart screenshots for engulfing candlestick patterns
"""

import json
import logging
import os
from pathlib import Path
from typing import Optional, Dict, Any

from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from indicator_analyzer import MultiIndicatorAnalyzer
from telegram_notifier import TelegramNotifier

logger = logging.getLogger(__name__)

class EngulfingPattern(BaseModel):
    """Structured response for engulfing pattern analysis"""
    pattern_detected: bool = Field(description="Whether an engulfing pattern was detected")
    pattern_type: str = Field(description="Type: 'bullish_engulfing', 'bearish_engulfing', or 'none'")
    confidence_score: float = Field(description="Confidence in pattern detection (0.0-1.0)")
    trade_viability: str = Field(description="Trade viability: 'high', 'medium', 'low', or 'none'")
    trade_confidence: float = Field(description="Confidence in trade setup (0.0-1.0)")
    support_resistance_level: bool = Field(description="Whether pattern occurs at key support/resistance")
    trend_context: str = Field(description="Market context: 'uptrend', 'downtrend', 'sideways'")
    entry_price_zone: str = Field(description="Suggested entry price zone or 'none'")
    stop_loss_suggestion: str = Field(description="Stop loss level suggestion or 'none'")
    target_suggestion: str = Field(description="Profit target suggestion or 'none'")
    market_structure_notes: str = Field(description="Additional market structure observations")

class PatternAnalyzer:
    def __init__(self):
        self.client = None
        self.indicator_analyzer = MultiIndicatorAnalyzer()
        self.telegram_notifier = TelegramNotifier()
        self.setup_client()
        
    def setup_client(self):
        """Initialize Google Gemini client"""
        try:
            api_key = "AIzaSyAQeKBJsxvbACz8krl0UNlqHjDAIcfeA90"
            if not api_key:
                raise ValueError("GEMINI_API_KEY environment variable not set")
                
            self.client = genai.Client(api_key=api_key)
            logger.info("Gemini client initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None
    
    def get_analysis_prompt(self) -> str:
        """Get detailed prompt for pattern analysis"""
        return """
You are an expert technical analyst specializing in cryptocurrency trading patterns. 
Analyze this Bitcoin 15-minute chart screenshot for engulfing candlestick patterns.

CRITICAL REQUIREMENT: ONLY analyze the LATEST 2 CANDLES on the rightmost edge of the chart. 
If no engulfing pattern exists in the most recent 2 candles, set pattern_detected=false and pattern_type="none".

ANALYSIS REQUIREMENTS:

1. ENGULFING PATTERN DETECTION (LATEST 2 CANDLES ONLY):
   - Focus ONLY on the last 2 candlesticks on the far right of the chart
   - Bullish engulfing: previous candle is red/bearish, current candle is green/bullish and completely engulfs the previous candle's body
   - Bearish engulfing: previous candle is green/bullish, current candle is red/bearish and completely engulfs the previous candle's body
   - The engulfing candle's body must completely cover the previous candle's body (high to low)
   - Ignore any patterns that occurred earlier in the chart history

2. VALIDATION CRITERIA:
   - The pattern MUST be in the rightmost 2 candles only
   - The engulfing candle must be significantly larger than the previous candle
   - The pattern should occur after a small trend (at least 3-4 candles in same direction before the pattern)

3. TRADE POSITIONING ANALYSIS (if pattern found in latest 2 candles):
   - Assess if pattern occurs at key support/resistance levels
   - Evaluate trend context (uptrend, downtrend, sideways)
   - Check for confluence with moving averages, trendlines, or psychological levels
   - Consider volume if visible on the chart

4. MARKET STRUCTURE EVALUATION:
   - Identify overall market structure and trend
   - Note any break of structure or change of character
   - Assess momentum and price action context
   - Look for higher highs/lower lows pattern

5. TRADE SETUP QUALITY:
   - Rate the overall trade viability (high/medium/low/none)
   - Suggest appropriate entry zones
   - Recommend stop loss placement
   - Identify potential profit targets
   - Consider risk-reward ratio

CONFIDENCE SCORING:
- Pattern confidence: How certain you are about the pattern identification in the latest 2 candles (0.0-1.0)
- Trade confidence: How viable the trading opportunity is (0.0-1.0)

IMPORTANT: If no engulfing pattern exists in the latest 2 candles specifically, return:
- pattern_detected: false
- pattern_type: "none"
- confidence_score: 0.0
- trade_viability: "none"

Be extremely strict - only detect patterns in the most recent 2 candles on the chart.
"""

    def analyze_patterns(self, screenshot_path: str) -> Optional[Dict[str, Any]]:
        """Analyze chart for engulfing patterns with multi-indicator confirmation"""
        try:
            if not self.client:
                logger.error("Gemini client not available")
                return None
                
            screenshot_file = Path(screenshot_path)
            if not screenshot_file.exists():
                logger.error(f"Screenshot file not found: {screenshot_path}")
                return None
            
            logger.info(f"Analyzing chart: {screenshot_path}")
            
            # Step 1: Analyze engulfing patterns
            pattern_result = self._analyze_engulfing_pattern(screenshot_path)
            if not pattern_result:
                return None
            
            # Step 2: Analyze indicators
            indicator_data = self.indicator_analyzer.analyze_indicators(screenshot_path)
            
            # Step 3: Combine pattern and indicator analysis
            final_result = self._combine_analysis(pattern_result, indicator_data)
            
            # Step 4: Send Telegram alert
            self._send_telegram_alert(final_result, indicator_data, screenshot_path)
            
            return final_result
                
        except Exception as e:
            logger.error(f"Error during pattern analysis: {e}")
            return None
    
    def _analyze_engulfing_pattern(self, screenshot_path: str) -> Optional[Dict[str, Any]]:
        """Analyze engulfing patterns only"""
        try:
            # Read image data
            with open(screenshot_path, "rb") as f:
                image_bytes = f.read()
            
            # Prepare analysis request
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/png"
                    ),
                    self.get_analysis_prompt()
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=EngulfingPattern,
                    temperature=0.1,  # Low temperature for consistent analysis
                )
            )
            
            if not response.text:
                logger.warning("Empty response from Gemini")
                return None
            
            # Parse JSON response
            try:
                analysis_data = json.loads(response.text)
                pattern_result = EngulfingPattern(**analysis_data)
                
                # Convert to dictionary for easier handling
                result = pattern_result.model_dump()
                
                logger.info(f"Pattern analysis completed: {result['pattern_type']} "
                          f"(confidence: {result['confidence_score']:.2f})")
                
                return result
                
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Failed to parse Gemini response: {e}")
                logger.debug(f"Raw response: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error analyzing engulfing pattern: {e}")
            return None
    
    def _combine_analysis(self, pattern_result: Dict[str, Any], indicator_data) -> Dict[str, Any]:
        """Combine pattern and indicator analysis with validation"""
        try:
            pattern_type = pattern_result.get("pattern_type", "none")
            pattern_confidence = pattern_result.get("confidence_score", 0.0)
            
            # If no pattern detected, return original result with indicator context
            if pattern_type == "none" or not pattern_result.get("pattern_detected", False):
                if indicator_data:
                    pattern_result["indicators"] = {
                        "rsi_value": getattr(indicator_data, 'rsi_value', 50.0),
                        "rsi_signal": getattr(indicator_data, 'rsi_signal', 'neutral'),
                        "macd_signal_type": getattr(indicator_data, 'macd_signal_type', 'neutral'),
                        "volume_status": getattr(indicator_data, 'volume_status', 'normal'),
                        "trend_direction": getattr(indicator_data, 'trend_direction', 'sideways'),
                        "market_strength": getattr(indicator_data, 'market_strength', 'neutral'),
                        "confluence_score": getattr(indicator_data, 'confluence_score', 0.5),
                        "trade_recommendation": getattr(indicator_data, 'trade_recommendation', 'hold')
                    }
                return pattern_result
            
            # Pattern detected - validate with indicators
            if indicator_data and hasattr(self.indicator_analyzer, 'validate_engulfing_with_indicators'):
                is_confirmed, final_confidence, confirmation_status = self.indicator_analyzer.validate_engulfing_with_indicators(
                    pattern_type, pattern_confidence, indicator_data
                )
                
                # Update result with indicator validation
                pattern_result["indicator_confirmation"] = is_confirmed
                pattern_result["confirmation_status"] = confirmation_status
                pattern_result["final_confidence"] = final_confidence
                pattern_result["original_confidence"] = pattern_confidence
                
                # Add detailed indicator data
                pattern_result["indicators"] = {
                    "rsi_value": getattr(indicator_data, 'rsi_value', 50.0),
                    "rsi_signal": getattr(indicator_data, 'rsi_signal', 'neutral'),
                    "macd_signal_type": getattr(indicator_data, 'macd_signal_type', 'neutral'),
                    "volume_status": getattr(indicator_data, 'volume_status', 'normal'),
                    "trend_direction": getattr(indicator_data, 'trend_direction', 'sideways'),
                    "market_strength": getattr(indicator_data, 'market_strength', 'neutral'),
                    "confluence_score": getattr(indicator_data, 'confluence_score', 0.5),
                    "trade_recommendation": getattr(indicator_data, 'trade_recommendation', 'hold')
                }
                
                logger.info(f"Multi-indicator validation: {confirmation_status} (final confidence: {final_confidence:.2f})")
            else:
                # No indicator data available
                pattern_result["indicator_confirmation"] = False
                pattern_result["confirmation_status"] = "no_indicator_data"
                pattern_result["final_confidence"] = pattern_confidence
            
            return pattern_result
            
        except Exception as e:
            logger.error(f"Error combining analysis: {e}")
            return pattern_result
    
    def _send_telegram_alert(self, analysis_result: Dict[str, Any], indicator_data, screenshot_path: str):
        """Send Telegram alert with analysis results"""
        try:
            pattern_type = analysis_result.get("pattern_type", "none")
            confidence = analysis_result.get("final_confidence", analysis_result.get("confidence_score", 0.0))
            
            # Prepare indicator data for telegram
            indicator_dict = None
            if indicator_data:
                indicator_dict = {
                    "rsi_value": getattr(indicator_data, 'rsi_value', 50.0),
                    "rsi_signal": getattr(indicator_data, 'rsi_signal', 'neutral'),
                    "macd_signal_type": getattr(indicator_data, 'macd_signal_type', 'neutral'),
                    "volume_status": getattr(indicator_data, 'volume_status', 'normal'),
                    "trend_direction": getattr(indicator_data, 'trend_direction', 'sideways'),
                    "market_strength": getattr(indicator_data, 'market_strength', 'neutral'),
                    "confluence_score": getattr(indicator_data, 'confluence_score', 0.5),
                    "trade_recommendation": getattr(indicator_data, 'trade_recommendation', 'hold')
                }
            elif "indicators" in analysis_result:
                indicator_dict = analysis_result["indicators"]
            
            # Send alert
            self.telegram_notifier.send_pattern_alert_sync(
                pattern_type=pattern_type,
                confidence=confidence,
                indicator_data=indicator_dict,
                screenshot_path=screenshot_path
            )
            
        except Exception as e:
            logger.error(f"Error sending Telegram alert: {e}")
    
    def format_analysis_summary(self, analysis: Dict[str, Any]) -> str:
        """Format analysis results into readable summary"""
        if not analysis or not analysis.get('pattern_detected'):
            return "No engulfing pattern detected"
        
        pattern_type = analysis['pattern_type'].replace('_', ' ').title()
        confidence = analysis['confidence_score']
        trade_viability = analysis['trade_viability'].title()
        trade_confidence = analysis['trade_confidence']
        
        summary = f"""
PATTERN DETECTED: {pattern_type}
Pattern Confidence: {confidence:.1%}
Trade Viability: {trade_viability} (Confidence: {trade_confidence:.1%})

Market Context: {analysis['trend_context'].title()}
Support/Resistance: {'Yes' if analysis['support_resistance_level'] else 'No'}

Entry Zone: {analysis['entry_price_zone']}
Stop Loss: {analysis['stop_loss_suggestion']}
Target: {analysis['target_suggestion']}

Notes: {analysis['market_structure_notes']}
"""
        return summary.strip()
