"""
Ensemble strategy combining ML and Technical strategies
"""

import pandas as pd
from typing import Dict, Optional, List
import logging

from src.strategies.base_strategy import BaseStrategy, Signal
from src.strategies.technical_strategy import TechnicalStrategy
from src.strategies.ml_strategy import MLStrategy


class EnsembleStrategy(BaseStrategy):
    """Ensemble strategy combining multiple strategies"""
    
    def __init__(self, config: Dict, logger: Optional[logging.Logger] = None):
        """
        Initialize ensemble strategy
        
        Args:
            config: Strategy configuration
            logger: Logger instance
        """
        super().__init__(config, logger)
        
        # Initialize sub-strategies
        self.technical_strategy = TechnicalStrategy(config, logger)
        self.ml_strategy = MLStrategy(config, logger)
        
        # Get weights from config
        weights = config.get('ml', {}).get('ensemble', {}).get('weights', {})
        self.technical_weight = weights.get('technical', 0.2)
        self.ml_weight = 1.0 - self.technical_weight
        
        self.voting_method = config.get('ml', {}).get('ensemble', {}).get('voting_method', 'weighted')
        
        self.logger.info(f"Ensemble strategy initialized - Technical: {self.technical_weight}, ML: {self.ml_weight}")
    
    def analyze(self, data: pd.DataFrame, symbol: str) -> Signal:
        """
        Analyze market using ensemble of strategies
        
        Args:
            data: OHLCV DataFrame
            symbol: Symbol name
            
        Returns:
            Combined trading signal
        """
        # Get signals from each strategy
        technical_signal = self.technical_strategy.analyze(data, symbol)
        ml_signal = self.ml_strategy.analyze(data, symbol)
        
        # Combine signals
        if self.voting_method == 'weighted':
            combined_signal = self._weighted_voting(
                [technical_signal, ml_signal],
                [self.technical_weight, self.ml_weight]
            )
        elif self.voting_method == 'majority':
            combined_signal = self._majority_voting([technical_signal, ml_signal])
        elif self.voting_method == 'confidence':
            combined_signal = self._confidence_voting([technical_signal, ml_signal])
        else:
            # Default to weighted
            combined_signal = self._weighted_voting(
                [technical_signal, ml_signal],
                [self.technical_weight, self.ml_weight]
            )
        
        # Add ensemble info to reason
        combined_signal.reason = (
            f"Ensemble ({self.voting_method}): "
            f"Technical={technical_signal.direction} (strength={technical_signal.strength:.2f}), "
            f"ML={ml_signal.direction} (strength={ml_signal.strength:.2f}) → "
            f"{combined_signal.reason}"
        )
        
        return combined_signal
    
    def _weighted_voting(self, signals: List[Signal], weights: List[float]) -> Signal:
        """
        Combine signals using weighted voting
        
        Args:
            signals: List of signals
            weights: List of weights
            
        Returns:
            Combined signal
        """
        # Calculate weighted direction
        weighted_direction = sum(s.direction * w for s, w in zip(signals, weights))
        
        # Normalize to -1, 0, 1
        if weighted_direction > 0.3:
            direction = 1
        elif weighted_direction < -0.3:
            direction = -1
        else:
            direction = 0
        
        # Calculate weighted strength
        strength = sum(s.strength * w for s, w in zip(signals, weights))
        
        # Use first signal's price and SL/TP
        base_signal = signals[0]
        
        return Signal(
            symbol=base_signal.symbol,
            direction=direction,
            strength=strength,
            entry_price=base_signal.entry_price,
            stop_loss=base_signal.stop_loss,
            take_profit=base_signal.take_profit,
            reason=f"Weighted ensemble: {direction}",
            indicators={}
        )
    
    def _majority_voting(self, signals: List[Signal]) -> Signal:
        """
        Combine signals using majority voting
        
        Args:
            signals: List of signals
            
        Returns:
            Combined signal
        """
        # Count votes
        buy_votes = sum(1 for s in signals if s.direction == 1)
        sell_votes = sum(1 for s in signals if s.direction == -1)
        
        # Determine direction
        if buy_votes > sell_votes:
            direction = 1
        elif sell_votes > buy_votes:
            direction = -1
        else:
            direction = 0
        
        # Average strength
        strength = sum(s.strength for s in signals) / len(signals)
        
        # Use first signal's price and SL/TP
        base_signal = signals[0]
        
        return Signal(
            symbol=base_signal.symbol,
            direction=direction,
            strength=strength,
            entry_price=base_signal.entry_price,
            stop_loss=base_signal.stop_loss,
            take_profit=base_signal.take_profit,
            reason=f"Majority vote: {direction}",
            indicators={}
        )
    
    def _confidence_voting(self, signals: List[Signal]) -> Signal:
        """
        Combine signals using confidence-based voting
        
        Args:
            signals: List of signals
            
        Returns:
            Combined signal
        """
        # Weight by strength (confidence)
        total_strength = sum(s.strength for s in signals)
        
        if total_strength == 0:
            # No confidence, return neutral
            base_signal = signals[0]
            return Signal(
                symbol=base_signal.symbol,
                direction=0,
                strength=0.0,
                entry_price=base_signal.entry_price,
                reason="No confidence",
                indicators={}
            )
        
        # Calculate confidence-weighted direction
        weighted_direction = sum(s.direction * s.strength for s in signals) / total_strength
        
        # Normalize to -1, 0, 1
        if weighted_direction > 0.3:
            direction = 1
        elif weighted_direction < -0.3:
            direction = -1
        else:
            direction = 0
        
        # Average strength
        strength = total_strength / len(signals)
        
        # Use first signal's price and SL/TP
        base_signal = signals[0]
        
        return Signal(
            symbol=base_signal.symbol,
            direction=direction,
            strength=strength,
            entry_price=base_signal.entry_price,
            stop_loss=base_signal.stop_loss,
            take_profit=base_signal.take_profit,
            reason=f"Confidence vote: {direction}",
            indicators={}
        )
    
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate indicators from sub-strategies
        
        Args:
            data: OHLCV DataFrame
            
        Returns:
            Combined indicators from all strategies
        """
        # Get indicators from technical strategy
        technical_indicators = self.technical_strategy.calculate_indicators(data)
        
        # Get indicators from ML strategy
        ml_indicators = self.ml_strategy.calculate_indicators(data)
        
        # Combine indicators
        combined = {
            'technical': technical_indicators,
            'ml': ml_indicators
        }
        
        return combined
