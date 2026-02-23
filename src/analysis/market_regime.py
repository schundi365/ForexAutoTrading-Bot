"""
Market regime detection for GEM Trading V2
Detects trending, ranging, and volatility regimes
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging


class MarketRegimeDetector:
    """Detect market regimes (trending, ranging, volatile)"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize market regime detector
        
        Args:
            config: Configuration dictionary
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        # Thresholds
        self.adx_trending_threshold = 25  # ADX > 25 = trending
        self.atr_high_vol_threshold = 1.5  # ATR > 1.5x average = high volatility
        self.atr_low_vol_threshold = 0.7   # ATR < 0.7x average = low volatility
    
    def detect_regime(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Detect current market regime
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with regime information
        """
        regime = {
            'trend': self.detect_trend_regime(data),
            'volatility': self.detect_volatility_regime(data),
            'volume': self.detect_volume_regime(data),
            'tradeable': False,
            'reason': ''
        }
        
        # Determine if market is tradeable
        regime['tradeable'], regime['reason'] = self._is_tradeable(regime)
        
        return regime
    
    def detect_trend_regime(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Detect trend regime
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with trend information
        """
        if len(data) < 50:
            return {'type': 'unknown', 'strength': 0, 'direction': 0}
        
        # Calculate ADX for trend strength
        adx = self._calculate_adx(data)
        
        # Calculate trend direction using EMAs
        ema_20 = data['close'].ewm(span=20).mean()
        ema_50 = data['close'].ewm(span=50).mean()
        
        # Determine direction
        if ema_20.iloc[-1] > ema_50.iloc[-1]:
            direction = 1  # Uptrend
        elif ema_20.iloc[-1] < ema_50.iloc[-1]:
            direction = -1  # Downtrend
        else:
            direction = 0  # Neutral
        
        # Determine trend type
        if adx > self.adx_trending_threshold:
            if direction == 1:
                trend_type = 'uptrend'
            elif direction == -1:
                trend_type = 'downtrend'
            else:
                trend_type = 'trending'
        else:
            trend_type = 'ranging'
        
        # Calculate trend strength (0-100)
        strength = min(adx, 100)
        
        return {
            'type': trend_type,
            'strength': strength,
            'direction': direction,
            'adx': adx
        }
    
    def detect_volatility_regime(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Detect volatility regime
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with volatility information
        """
        if len(data) < 20:
            return {'type': 'unknown', 'level': 0, 'atr': 0}
        
        # Calculate ATR
        atr = self._calculate_atr(data)
        atr_current = atr.iloc[-1]
        
        # Calculate average ATR
        atr_avg = atr.rolling(20).mean().iloc[-1]
        
        # Calculate relative ATR
        if atr_avg > 0:
            atr_ratio = atr_current / atr_avg
        else:
            atr_ratio = 1.0
        
        # Determine volatility type
        if atr_ratio > self.atr_high_vol_threshold:
            vol_type = 'high'
        elif atr_ratio < self.atr_low_vol_threshold:
            vol_type = 'low'
        else:
            vol_type = 'normal'
        
        # Calculate volatility level (0-100)
        level = min(atr_ratio * 50, 100)
        
        return {
            'type': vol_type,
            'level': level,
            'atr': atr_current,
            'atr_ratio': atr_ratio
        }
    
    def detect_volume_regime(self, data: pd.DataFrame) -> Dict[str, any]:
        """
        Detect volume regime
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Dictionary with volume information
        """
        if 'volume' not in data.columns or len(data) < 20:
            return {'type': 'unknown', 'level': 0}
        
        # Calculate average volume
        vol_avg = data['volume'].rolling(20).mean().iloc[-1]
        vol_current = data['volume'].iloc[-1]
        
        # Calculate relative volume
        if vol_avg > 0:
            vol_ratio = vol_current / vol_avg
        else:
            vol_ratio = 1.0
        
        # Determine volume type
        if vol_ratio > 1.5:
            vol_type = 'high'
        elif vol_ratio < 0.5:
            vol_type = 'low'
        else:
            vol_type = 'normal'
        
        # Calculate volume level (0-100)
        level = min(vol_ratio * 50, 100)
        
        return {
            'type': vol_type,
            'level': level,
            'ratio': vol_ratio
        }
    
    def _calculate_adx(self, data: pd.DataFrame, period: int = 14) -> float:
        """Calculate ADX (Average Directional Index)"""
        high = data['high']
        low = data['low']
        close = data['close']
        
        # Calculate True Range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate Directional Movement
        up_move = high - high.shift()
        down_move = low.shift() - low
        
        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        
        # Smooth
        atr = tr.rolling(period).mean()
        plus_di = 100 * pd.Series(plus_dm).rolling(period).mean() / atr
        minus_di = 100 * pd.Series(minus_dm).rolling(period).mean() / atr
        
        # Calculate ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(period).mean()
        
        return adx.iloc[-1] if len(adx) > 0 else 0
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate ATR (Average True Range)"""
        high = data['high']
        low = data['low']
        close = data['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        atr = tr.rolling(period).mean()
        
        return atr
    
    def _is_tradeable(self, regime: Dict) -> tuple:
        """
        Determine if market conditions are favorable for trading
        
        Args:
            regime: Regime dictionary
            
        Returns:
            (tradeable: bool, reason: str)
        """
        trend = regime['trend']
        volatility = regime['volatility']
        
        # Don't trade in ranging markets
        if trend['type'] == 'ranging':
            return False, "Market is ranging (no clear trend)"
        
        # Don't trade in extreme volatility
        if volatility['type'] == 'high' and volatility['atr_ratio'] > 2.0:
            return False, "Volatility too high (extreme conditions)"
        
        # Don't trade in very low volatility
        if volatility['type'] == 'low' and volatility['atr_ratio'] < 0.5:
            return False, "Volatility too low (no movement)"
        
        # Don't trade weak trends
        if trend['strength'] < 20:
            return False, f"Trend too weak (ADX={trend['strength']:.1f})"
        
        # Market is tradeable
        return True, f"Good conditions ({trend['type']}, {volatility['type']} vol)"
    
    def should_trade(self, data: pd.DataFrame) -> bool:
        """
        Quick check if should trade based on regime
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            True if should trade
        """
        regime = self.detect_regime(data)
        return regime['tradeable']
    
    def get_regime_summary(self, regime: Dict) -> str:
        """
        Get human-readable regime summary
        
        Args:
            regime: Regime dictionary
            
        Returns:
            Summary string
        """
        trend = regime['trend']
        vol = regime['volatility']
        
        summary = f"{trend['type'].upper()} "
        summary += f"(ADX={trend['strength']:.1f}), "
        summary += f"{vol['type'].upper()} volatility "
        summary += f"(ATR ratio={vol['atr_ratio']:.2f})"
        
        return summary
