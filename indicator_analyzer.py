"""
Multi-Indicator Analysis System for Bitcoin Trading
Integrates RSI, MACD, and Volume analysis with pattern detection
"""

import logging
import json
import os
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from google import genai
from google.genai import types
from pydantic import BaseModel

logger = logging.getLogger(__name__)

@dataclass
class IndicatorData:
    """Store indicator analysis results"""
    rsi_value: float
    rsi_signal: str  # "overbought", "oversold", "neutral"
    macd_line: float
    macd_signal: float
    macd_histogram: float
    macd_signal_type: str  # "bullish_cross", "bearish_cross", "neutral"
    volume_status: str  # "high", "normal", "low"
    volume_trend: str  # "increasing", "decreasing", "stable"

class IndicatorAnalysis(BaseModel):
    """Pydantic model for AI indicator analysis"""
    rsi_value: float
    rsi_signal: str
    macd_line: float
    macd_signal_line: float
    macd_histogram: float
    macd_signal_type: str
    volume_status: str
    volume_trend: str
    trend_direction: str
    market_strength: str
    confluence_score: float
    trade_recommendation: str

class MultiIndicatorAnalyzer:
    """Advanced multi-indicator analysis using Gemini AI"""
    
    def __init__(self):
        self.client = None
        self.setup_gemini_client()
    
    def setup_gemini_client(self):
        """Initialize Gemini client"""
        try:
            api_key = "AIzaSyAQeKBJsxvbACz8krl0UNlqHjDAIcfeA90"
            if not api_key:
                logger.error("GEMINI_API_KEY not found in environment")
                return
            
            self.client = genai.Client(api_key=api_key)
            logger.info("Gemini client initialized for indicator analysis")
            
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None
    
    def get_indicator_analysis_prompt(self) -> str:
        """Get detailed prompt for multi-indicator analysis"""
        return """
You are an expert technical analyst specializing in cryptocurrency trading indicators. 
Analyze this Bitcoin 15-minute chart screenshot for RSI, MACD, and Volume indicators.

ANALYSIS REQUIREMENTS:

1. RSI ANALYSIS:
   - Identify the current RSI value (0-100 scale)
   - Determine signal: "overbought" (>70), "oversold" (<30), or "neutral" (30-70)
   - Look for RSI divergences with price action

2. MACD ANALYSIS:
   - Identify MACD line value (blue line)
   - Identify Signal line value (orange/red line)
   - Calculate histogram (difference between MACD and Signal)
   - Determine signal type:
     * "bullish_cross" - MACD crosses above Signal line
     * "bearish_cross" - MACD crosses below Signal line
     * "neutral" - no recent crossover

3. VOLUME ANALYSIS:
   - Assess current volume: "high", "normal", or "low" compared to recent average
   - Volume trend: "increasing", "decreasing", or "stable"
   - Volume confirmation of price movements

4. TREND ANALYSIS:
   - Overall trend direction: "bullish", "bearish", or "sideways"
   - Market strength: "strong", "weak", or "neutral"

5. CONFLUENCE SCORING:
   - Rate confluence between all indicators (0.0 to 1.0)
   - Higher score when multiple indicators align

6. TRADE RECOMMENDATION:
   - "strong_buy" - All indicators strongly bullish
   - "buy" - Majority indicators bullish
   - "hold" - Mixed or neutral signals
   - "sell" - Majority indicators bearish
   - "strong_sell" - All indicators strongly bearish

CRITICAL: Focus on the LATEST indicator values on the rightmost edge of the chart.
Be precise with numerical values and conservative with recommendations.
"""

    def analyze_indicators(self, screenshot_path: str) -> Optional[IndicatorData]:
        """Analyze indicators from chart screenshot"""
        try:
            if not self.client:
                logger.error("Gemini client not available for indicator analysis")
                return None
            
            logger.info(f"Analyzing indicators from: {screenshot_path}")
            
            # Read image file
            with open(screenshot_path, "rb") as f:
                image_bytes = f.read()
            
            # Create analysis request
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/png",
                    ),
                    self.get_indicator_analysis_prompt()
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=IndicatorAnalysis,
                ),
            )
            
            if not response.text:
                logger.error("No response from Gemini for indicator analysis")
                return None
            
            # Parse response
            analysis_data = json.loads(response.text)
            
            # Create IndicatorData object
            indicator_data = IndicatorData(
                rsi_value=analysis_data.get("rsi_value", 50.0),
                rsi_signal=analysis_data.get("rsi_signal", "neutral"),
                macd_line=analysis_data.get("macd_line", 0.0),
                macd_signal=analysis_data.get("macd_signal_line", 0.0),
                macd_histogram=analysis_data.get("macd_histogram", 0.0),
                macd_signal_type=analysis_data.get("macd_signal_type", "neutral"),
                volume_status=analysis_data.get("volume_status", "normal"),
                volume_trend=analysis_data.get("volume_trend", "stable")
            )
            
            # Store additional analysis data
            indicator_data.trend_direction = analysis_data.get("trend_direction", "sideways")
            indicator_data.market_strength = analysis_data.get("market_strength", "neutral")
            indicator_data.confluence_score = analysis_data.get("confluence_score", 0.5)
            indicator_data.trade_recommendation = analysis_data.get("trade_recommendation", "hold")
            
            logger.info(f"Indicator analysis completed - RSI: {indicator_data.rsi_value}, MACD Signal: {indicator_data.macd_signal_type}")
            return indicator_data
            
        except Exception as e:
            logger.error(f"Error analyzing indicators: {e}")
            return None
    
    def validate_engulfing_with_indicators(self, engulfing_pattern: str, confidence: float, 
                                         indicator_data: IndicatorData) -> Tuple[bool, float, str]:
        """Validate engulfing pattern with indicator confirmation"""
        try:
            if not indicator_data:
                return False, confidence, "no_confirmation"
            
            confirmation_score = 0.0
            confirmation_reasons = []
            
            if engulfing_pattern == "bullish_engulfing":
                # Check for bullish confirmations
                if indicator_data.rsi_signal == "oversold":
                    confirmation_score += 0.3
                    confirmation_reasons.append("RSI oversold")
                elif indicator_data.rsi_value < 50:
                    confirmation_score += 0.1
                    confirmation_reasons.append("RSI below 50")
                
                if indicator_data.macd_signal_type == "bullish_cross":
                    confirmation_score += 0.3
                    confirmation_reasons.append("MACD bullish cross")
                elif indicator_data.macd_line > indicator_data.macd_signal:
                    confirmation_score += 0.1
                    confirmation_reasons.append("MACD above signal")
                
                if indicator_data.volume_status == "high":
                    confirmation_score += 0.2
                    confirmation_reasons.append("High volume")
                
                # Penalize if in overbought conditions
                if indicator_data.rsi_signal == "overbought":
                    confirmation_score -= 0.2
                    confirmation_reasons.append("RSI overbought (negative)")
            
            elif engulfing_pattern == "bearish_engulfing":
                # Check for bearish confirmations
                if indicator_data.rsi_signal == "overbought":
                    confirmation_score += 0.3
                    confirmation_reasons.append("RSI overbought")
                elif indicator_data.rsi_value > 50:
                    confirmation_score += 0.1
                    confirmation_reasons.append("RSI above 50")
                
                if indicator_data.macd_signal_type == "bearish_cross":
                    confirmation_score += 0.3
                    confirmation_reasons.append("MACD bearish cross")
                elif indicator_data.macd_line < indicator_data.macd_signal:
                    confirmation_score += 0.1
                    confirmation_reasons.append("MACD below signal")
                
                if indicator_data.volume_status == "high":
                    confirmation_score += 0.2
                    confirmation_reasons.append("High volume")
                
                # Penalize if in oversold conditions
                if indicator_data.rsi_signal == "oversold":
                    confirmation_score -= 0.2
                    confirmation_reasons.append("RSI oversold (negative)")
            
            # Normalize confirmation score
            confirmation_score = max(0.0, min(1.0, confirmation_score))
            
            # Adjust final confidence
            final_confidence = confidence * (0.7 + 0.3 * confirmation_score)
            
            # Determine confirmation status
            if confirmation_score >= 0.6:
                confirmation_status = "strong_confirmation"
            elif confirmation_score >= 0.3:
                confirmation_status = "weak_confirmation"
            else:
                confirmation_status = "no_confirmation"
            
            logger.info(f"Pattern validation: {confirmation_status} (score: {confirmation_score:.2f})")
            logger.info(f"Confirmation reasons: {', '.join(confirmation_reasons)}")
            
            is_confirmed = confirmation_score >= 0.3
            return is_confirmed, final_confidence, confirmation_status
            
        except Exception as e:
            logger.error(f"Error validating pattern with indicators: {e}")
            return False, confidence, "error"