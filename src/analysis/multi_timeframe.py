"""
Multi-timeframe analysis for GEM Trading V2
Analyzes multiple timeframes to confirm signals
"""

import pandas as pd
import MetaTrader5 as mt5
from typing import Dict, List, Optional
import logging

from src.strategies.base_strategy import Signal


class MultiTimeframeAnalyzer:
    """Analyze multiple timeframes for signal confirmation"""
    
    # Timeframe hierarchy (higher = more important)
    TIMEFRAME_HIERARCHY = {
        'M1': 1,
        'M5': 2,
        'M15': 3,
        'M30': 4,
        'H1': 5,
        'H4': 6,
        'D1': 7
    }
    
    # MT5 timeframe constants
    TIMEFRAME_MAP = {
        'M1': mt5.TIMEFRAME_M1,
        'M5': mt5.TIMEFRAME_M5,
        'M15': mt5.TIMEFRAME_M15,
        'M30': mt5.TIMEFRAME_M30,
        'H1': mt5.TIMEFRAME_H1,
        'H4': mt5.TIMEFRAME_H4,
        'D1': mt5.TIMEFRAME_D1
    }
    
    def __init__(
        self,
        mt5_connector,
        strategy,
        timeframes: List[str] = None,
        config: Dict = None,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize multi-timeframe analyzer
        
        Args:
            mt5_connector: MT5 connector instance
            strategy: Trading strategy instance
            timeframes: List of timeframes to analyze (e.g., ['M5', 'M15', 'M30'])
            config: Configuration dictionary
            logger: Logger instance
        """
        self.mt5 = mt5_connector
        self.strategy = strategy
        self.timeframes = timeframes or ['M5', 'M15', 'M30']
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        # Weights for each timeframe (higher timeframe = more weight)
        self.weights = self._calculate_weights()
        
        # Minimum agreement threshold (0-1)
        self.min_agreement = self.config.get('multi_timeframe', {}).get('min_agreement', 0.6)
        
        self.logger.info(f"Multi-timeframe analyzer initialized with timeframes: {self.timeframes}")
    
    def _calculate_weights(self) -> Dict[str, float]:
        """Calculate weights for each timeframe based on hierarchy"""
        weights = {}
        total_weight = sum(self.TIMEFRAME_HIERARCHY[tf] for tf in self.timeframes)
        
        for tf in self.timeframes:
            weights[tf] = self.TIMEFRAME_HIERARCHY[tf] / total_weight
        
        return weights
    
    def analyze(self, symbol: str, bars: int = 500) -> Optional[Signal]:
        """
        Analyze multiple timeframes and generate combined signal
        
        Args:
            symbol: Symbol to analyze
            bars: Number of bars to fetch per timeframe
            
        Returns:
            Combined signal or None
        """
        try:
            # Get signals from each timeframe
            signals = {}
            
            for tf in self.timeframes:
                # Get data for this timeframe
                data = self._get_data(symbol, tf, bars)
                
                if data is None or len(data) == 0:
                    self.logger.warning(f"No data for {symbol} on {tf}")
                    continue
                
                # Analyze this timeframe
                signal = self.strategy.analyze(data, symbol)
                signals[tf] = signal
                
                self.logger.debug(
                    f"{symbol} {tf}: direction={signal.direction}, "
                    f"strength={signal.strength:.2f}"
                )
            
            if not signals:
                self.logger.warning(f"No signals generated for {symbol}")
                return None
            
            # Combine signals
            combined_signal = self._combine_signals(signals, symbol)
            
            return combined_signal
            
        except Exception as e:
            self.logger.error(f"Error in multi-timeframe analysis: {e}")
            return None
    
    def _get_data(self, symbol: str, timeframe: str, bars: int) -> Optional[pd.DataFrame]:
        """Get historical data for a specific timeframe"""
        try:
            mt5_timeframe = self.TIMEFRAME_MAP.get(timeframe)
            if mt5_timeframe is None:
                self.logger.error(f"Invalid timeframe: {timeframe}")
                return None
            
            data = self.mt5.get_rates(symbol, mt5_timeframe, bars, 0)
            return data
            
        except Exception as e:
            self.logger.error(f"Error getting data for {symbol} {timeframe}: {e}")
            return None
    
    def _combine_signals(self, signals: Dict[str, Signal], symbol: str) -> Signal:
        """
        Combine signals from multiple timeframes
        
        Args:
            signals: Dictionary of timeframe -> signal
            symbol: Symbol name
            
        Returns:
            Combined signal
        """
        # Calculate weighted direction
        weighted_direction = 0
        total_weight = 0
        
        for tf, signal in signals.items():
            weight = self.weights[tf]
            weighted_direction += signal.direction * weight * signal.strength
            total_weight += weight
        
        # Normalize
        if total_weight > 0:
            weighted_direction /= total_weight
        
        # Determine final direction
        if weighted_direction > 0.3:
            direction = 1  # Buy
        elif weighted_direction < -0.3:
            direction = -1  # Sell
        else:
            direction = 0  # Neutral
        
        # Calculate agreement score
        agreement = self._calculate_agreement(signals)
        
        # Calculate combined strength
        strength = abs(weighted_direction) * agreement
        
        # Check if agreement meets threshold
        if agreement < self.min_agreement:
            self.logger.info(
                f"{symbol}: Low agreement ({agreement:.2f}), signal rejected"
            )
            direction = 0  # Don't trade if timeframes disagree
        
        # Use the signal from the highest timeframe for SL/TP
        highest_tf = max(signals.keys(), key=lambda x: self.TIMEFRAME_HIERARCHY[x])
        base_signal = signals[highest_tf]
        
        # Create combined signal
        combined = Signal(
            symbol=symbol,
            direction=direction,
            strength=strength,
            entry_price=base_signal.entry_price,
            stop_loss=base_signal.stop_loss if direction != 0 else None,
            take_profit=base_signal.take_profit if direction != 0 else None,
            reason=self._create_reason(signals, agreement, weighted_direction),
            indicators=base_signal.indicators
        )
        
        if direction != 0:
            self.logger.info(
                f"{symbol} Multi-TF Signal: direction={direction}, "
                f"strength={strength:.2f}, agreement={agreement:.2f}"
            )
        
        return combined
    
    def _calculate_agreement(self, signals: Dict[str, Signal]) -> float:
        """
        Calculate agreement score between timeframes
        
        Args:
            signals: Dictionary of signals
            
        Returns:
            Agreement score (0-1)
        """
        if len(signals) < 2:
            return 1.0
        
        # Count how many timeframes agree on direction
        directions = [s.direction for s in signals.values()]
        
        # Count buy, sell, neutral
        buy_count = sum(1 for d in directions if d == 1)
        sell_count = sum(1 for d in directions if d == -1)
        neutral_count = sum(1 for d in directions if d == 0)
        
        total = len(directions)
        
        # Agreement is the percentage of timeframes agreeing on the majority direction
        max_agreement = max(buy_count, sell_count, neutral_count)
        agreement = max_agreement / total
        
        return agreement
    
    def _create_reason(
        self,
        signals: Dict[str, Signal],
        agreement: float,
        weighted_direction: float
    ) -> str:
        """Create reason string for combined signal"""
        # Count directions
        buy_count = sum(1 for s in signals.values() if s.direction == 1)
        sell_count = sum(1 for s in signals.values() if s.direction == -1)
        neutral_count = sum(1 for s in signals.values() if s.direction == 0)
        
        reason = f"Multi-TF: {buy_count}↑ {sell_count}↓ {neutral_count}→ "
        reason += f"(agreement={agreement:.0%}, "
        reason += f"weighted={weighted_direction:+.2f})"
        
        return reason
    
    def get_timeframe_signals(self, symbol: str, bars: int = 500) -> Dict[str, Signal]:
        """
        Get individual signals for each timeframe (for debugging/display)
        
        Args:
            symbol: Symbol to analyze
            bars: Number of bars per timeframe
            
        Returns:
            Dictionary of timeframe -> signal
        """
        signals = {}
        
        for tf in self.timeframes:
            data = self._get_data(symbol, tf, bars)
            if data is not None and len(data) > 0:
                signal = self.strategy.analyze(data, symbol)
                signals[tf] = signal
        
        return signals
    
    def check_trend_alignment(self, signals: Dict[str, Signal]) -> bool:
        """
        Check if trends are aligned across timeframes
        
        Args:
            signals: Dictionary of signals
            
        Returns:
            True if trends are aligned
        """
        if len(signals) < 2:
            return True
        
        # All timeframes should have the same direction (or neutral)
        directions = [s.direction for s in signals.values() if s.direction != 0]
        
        if not directions:
            return False
        
        # Check if all non-neutral directions are the same
        return all(d == directions[0] for d in directions)
