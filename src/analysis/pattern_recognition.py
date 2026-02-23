"""
Pattern recognition for GEM Trading V2
Detects candlestick and chart patterns
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging


class PatternRecognizer:
    """Recognize candlestick and chart patterns"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize pattern recognizer
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        # Pattern detection sensitivity
        self.body_threshold = 0.6  # Body must be 60% of range for strong candles
        self.wick_threshold = 2.0  # Wick must be 2x body for hammer/shooting star
    
    def detect_all_patterns(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Detect all patterns in the data
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with detected patterns
        """
        patterns = {
            'candlestick': self.detect_candlestick_patterns(data),
            'support_resistance': self.detect_support_resistance(data),
            'trend': self.detect_trend(data)
        }
        
        return patterns
    
    def detect_candlestick_patterns(self, data: pd.DataFrame) -> Dict[str, bool]:
        """
        Detect candlestick patterns
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary of pattern_name -> detected (bool)
        """
        if len(data) < 3:
            return {}
        
        patterns = {}
        
        # Get last 3 candles
        last = data.iloc[-1]
        prev = data.iloc[-2]
        prev2 = data.iloc[-3] if len(data) >= 3 else None
        
        # Calculate candle properties
        last_body = abs(last['close'] - last['open'])
        last_range = last['high'] - last['low']
        last_upper_wick = last['high'] - max(last['open'], last['close'])
        last_lower_wick = min(last['open'], last['close']) - last['low']
        
        # Doji (small body, long wicks)
        patterns['doji'] = self._is_doji(last)
        
        # Hammer (bullish reversal)
        patterns['hammer'] = self._is_hammer(last)
        
        # Shooting Star (bearish reversal)
        patterns['shooting_star'] = self._is_shooting_star(last)
        
        # Engulfing patterns (need 2 candles)
        patterns['bullish_engulfing'] = self._is_bullish_engulfing(prev, last)
        patterns['bearish_engulfing'] = self._is_bearish_engulfing(prev, last)
        
        # Morning/Evening Star (need 3 candles)
        if prev2 is not None:
            patterns['morning_star'] = self._is_morning_star(prev2, prev, last)
            patterns['evening_star'] = self._is_evening_star(prev2, prev, last)
        
        # Log detected patterns
        detected = [name for name, found in patterns.items() if found]
        if detected:
            self.logger.info(f"Patterns detected: {', '.join(detected)}")
        
        return patterns
    
    def _is_doji(self, candle: pd.Series) -> bool:
        """Check if candle is a Doji"""
        body = abs(candle['close'] - candle['open'])
        range_val = candle['high'] - candle['low']
        
        if range_val == 0:
            return False
        
        # Body is less than 10% of range
        return (body / range_val) < 0.1
    
    def _is_hammer(self, candle: pd.Series) -> bool:
        """Check if candle is a Hammer (bullish reversal)"""
        body = abs(candle['close'] - candle['open'])
        range_val = candle['high'] - candle['low']
        lower_wick = min(candle['open'], candle['close']) - candle['low']
        upper_wick = candle['high'] - max(candle['open'], candle['close'])
        
        if body == 0 or range_val == 0:
            return False
        
        # Long lower wick, small upper wick, small body
        return (
            lower_wick > body * self.wick_threshold and
            upper_wick < body * 0.5 and
            body / range_val < 0.3
        )
    
    def _is_shooting_star(self, candle: pd.Series) -> bool:
        """Check if candle is a Shooting Star (bearish reversal)"""
        body = abs(candle['close'] - candle['open'])
        range_val = candle['high'] - candle['low']
        lower_wick = min(candle['open'], candle['close']) - candle['low']
        upper_wick = candle['high'] - max(candle['open'], candle['close'])
        
        if body == 0 or range_val == 0:
            return False
        
        # Long upper wick, small lower wick, small body
        return (
            upper_wick > body * self.wick_threshold and
            lower_wick < body * 0.5 and
            body / range_val < 0.3
        )
    
    def _is_bullish_engulfing(self, prev: pd.Series, current: pd.Series) -> bool:
        """Check if pattern is Bullish Engulfing"""
        # Previous candle is bearish
        prev_bearish = prev['close'] < prev['open']
        
        # Current candle is bullish
        curr_bullish = current['close'] > current['open']
        
        # Current candle engulfs previous
        engulfs = (
            current['open'] <= prev['close'] and
            current['close'] >= prev['open']
        )
        
        return prev_bearish and curr_bullish and engulfs
    
    def _is_bearish_engulfing(self, prev: pd.Series, current: pd.Series) -> bool:
        """Check if pattern is Bearish Engulfing"""
        # Previous candle is bullish
        prev_bullish = prev['close'] > prev['open']
        
        # Current candle is bearish
        curr_bearish = current['close'] < current['open']
        
        # Current candle engulfs previous
        engulfs = (
            current['open'] >= prev['close'] and
            current['close'] <= prev['open']
        )
        
        return prev_bullish and curr_bearish and engulfs
    
    def _is_morning_star(self, first: pd.Series, second: pd.Series, third: pd.Series) -> bool:
        """Check if pattern is Morning Star (bullish reversal)"""
        # First candle is bearish
        first_bearish = first['close'] < first['open']
        
        # Second candle is small (star)
        second_body = abs(second['close'] - second['open'])
        second_small = second_body < abs(first['close'] - first['open']) * 0.5
        
        # Third candle is bullish
        third_bullish = third['close'] > third['open']
        
        # Third closes above midpoint of first
        third_strong = third['close'] > (first['open'] + first['close']) / 2
        
        return first_bearish and second_small and third_bullish and third_strong
    
    def _is_evening_star(self, first: pd.Series, second: pd.Series, third: pd.Series) -> bool:
        """Check if pattern is Evening Star (bearish reversal)"""
        # First candle is bullish
        first_bullish = first['close'] > first['open']
        
        # Second candle is small (star)
        second_body = abs(second['close'] - second['open'])
        second_small = second_body < abs(first['close'] - first['open']) * 0.5
        
        # Third candle is bearish
        third_bearish = third['close'] < third['open']
        
        # Third closes below midpoint of first
        third_strong = third['close'] < (first['open'] + first['close']) / 2
        
        return first_bullish and second_small and third_bearish and third_strong
    
    def detect_support_resistance(self, data: pd.DataFrame, window: int = 20) -> Dict[str, List[float]]:
        """
        Detect support and resistance levels
        
        Args:
            data: OHLCV DataFrame
            window: Window size for level detection
            
        Returns:
            Dictionary with support and resistance levels
        """
        if len(data) < window:
            return {'support': [], 'resistance': []}
        
        # Find local minima (support) and maxima (resistance)
        support_levels = []
        resistance_levels = []
        
        for i in range(window, len(data) - window):
            # Check if this is a local minimum (support)
            if data['low'].iloc[i] == data['low'].iloc[i-window:i+window].min():
                support_levels.append(data['low'].iloc[i])
            
            # Check if this is a local maximum (resistance)
            if data['high'].iloc[i] == data['high'].iloc[i-window:i+window].max():
                resistance_levels.append(data['high'].iloc[i])
        
        # Cluster nearby levels
        support_levels = self._cluster_levels(support_levels)
        resistance_levels = self._cluster_levels(resistance_levels)
        
        return {
            'support': support_levels[-3:] if support_levels else [],  # Last 3 levels
            'resistance': resistance_levels[-3:] if resistance_levels else []
        }
    
    def _cluster_levels(self, levels: List[float], threshold: float = 0.001) -> List[float]:
        """Cluster nearby price levels"""
        if not levels:
            return []
        
        levels = sorted(levels)
        clustered = []
        current_cluster = [levels[0]]
        
        for level in levels[1:]:
            # If level is close to current cluster, add to cluster
            if abs(level - current_cluster[-1]) / current_cluster[-1] < threshold:
                current_cluster.append(level)
            else:
                # Start new cluster
                clustered.append(np.mean(current_cluster))
                current_cluster = [level]
        
        # Add last cluster
        if current_cluster:
            clustered.append(np.mean(current_cluster))
        
        return clustered
    
    def detect_trend(self, data: pd.DataFrame, period: int = 20) -> str:
        """
        Detect current trend
        
        Args:
            data: OHLCV DataFrame
            period: Period for trend detection
            
        Returns:
            'uptrend', 'downtrend', or 'sideways'
        """
        if len(data) < period:
            return 'unknown'
        
        # Calculate moving average
        ma = data['close'].rolling(period).mean()
        
        # Get recent slope
        recent_ma = ma.iloc[-period:]
        slope = (recent_ma.iloc[-1] - recent_ma.iloc[0]) / period
        
        # Normalize slope by price
        slope_pct = slope / data['close'].iloc[-1]
        
        # Determine trend
        if slope_pct > 0.001:  # 0.1% per bar
            return 'uptrend'
        elif slope_pct < -0.001:
            return 'downtrend'
        else:
            return 'sideways'
    
    def get_pattern_signal(self, patterns: Dict[str, bool]) -> int:
        """
        Convert patterns to trading signal
        
        Args:
            patterns: Dictionary of detected patterns
            
        Returns:
            1 (buy), -1 (sell), or 0 (neutral)
        """
        bullish_count = 0
        bearish_count = 0
        
        # Bullish patterns
        if patterns.get('hammer'): bullish_count += 2
        if patterns.get('bullish_engulfing'): bullish_count += 2
        if patterns.get('morning_star'): bullish_count += 3
        
        # Bearish patterns
        if patterns.get('shooting_star'): bearish_count += 2
        if patterns.get('bearish_engulfing'): bearish_count += 2
        if patterns.get('evening_star'): bearish_count += 3
        
        # Neutral patterns
        if patterns.get('doji'): return 0
        
        # Determine signal
        if bullish_count > bearish_count:
            return 1
        elif bearish_count > bullish_count:
            return -1
        else:
            return 0
