"""
Base strategy class for GEM Trading V2
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, List
from dataclasses import dataclass
import pandas as pd
import logging


@dataclass
class Signal:
    """Trading signal"""
    symbol: str
    direction: int  # 1 (buy), -1 (sell), 0 (neutral)
    strength: float  # 0.0 to 1.0
    entry_price: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    reason: str = ""
    indicators: Dict = None
    
    def __post_init__(self):
        if self.indicators is None:
            self.indicators = {}


class BaseStrategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, config: Dict, logger: Optional[logging.Logger] = None):
        """
        Initialize strategy
        
        Args:
            config: Strategy configuration
            logger: Logger instance
        """
        self.config = config
        self.logger = logger or logging.getLogger(__name__)
        self.name = self.__class__.__name__
        
    @abstractmethod
    def analyze(self, data: pd.DataFrame, symbol: str) -> Signal:
        """
        Analyze market data and generate signal
        
        Args:
            data: OHLCV data
            symbol: Symbol name
            
        Returns:
            Trading signal
        """
        pass
    
    @abstractmethod
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate technical indicators
        
        Args:
            data: OHLCV data
            
        Returns:
            Dictionary of indicator values
        """
        pass
    
    def validate_signal(self, signal: Signal) -> bool:
        """
        Validate trading signal
        
        Args:
            signal: Trading signal
            
        Returns:
            True if signal is valid
        """
        if signal.direction == 0:
            return False
        
        if signal.strength < 0.5:
            return False
        
        if signal.stop_loss is None or signal.take_profit is None:
            return False
        
        # Check risk/reward ratio
        if signal.direction == 1:  # Buy
            risk = signal.entry_price - signal.stop_loss
            reward = signal.take_profit - signal.entry_price
        else:  # Sell
            risk = signal.stop_loss - signal.entry_price
            reward = signal.entry_price - signal.take_profit
        
        if risk <= 0 or reward <= 0:
            return False
        
        risk_reward = reward / risk
        min_rr = self.config.get('min_risk_reward', 1.5)
        
        if risk_reward < min_rr:
            self.logger.debug(f"Risk/reward too low: {risk_reward:.2f} < {min_rr}")
            return False
        
        return True
    
    def calculate_stop_loss(
        self,
        entry_price: float,
        direction: int,
        atr: float,
        multiplier: float = 2.0
    ) -> float:
        """
        Calculate stop loss based on ATR
        
        Args:
            entry_price: Entry price
            direction: 1 (buy) or -1 (sell)
            atr: ATR value
            multiplier: ATR multiplier (default: 2.0)
            
        Returns:
            Stop loss price
        """
        if direction == 1:  # Buy
            return entry_price - (atr * multiplier)
        else:  # Sell
            return entry_price + (atr * multiplier)
    
    def calculate_take_profit(
        self,
        entry_price: float,
        stop_loss: float,
        direction: int,
        risk_reward: float = 2.0
    ) -> float:
        """
        Calculate take profit based on risk/reward
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            direction: 1 (buy) or -1 (sell)
            risk_reward: Risk/reward ratio (default: 2.0)
            
        Returns:
            Take profit price
        """
        risk = abs(entry_price - stop_loss)
        reward = risk * risk_reward
        
        if direction == 1:  # Buy
            return entry_price + reward
        else:  # Sell
            return entry_price - reward
    
    def combine_signals(self, signals: List[int], weights: Optional[List[float]] = None) -> int:
        """
        Combine multiple signals
        
        Args:
            signals: List of signals (1, -1, 0)
            weights: Optional weights for each signal
            
        Returns:
            Combined signal (1, -1, 0)
        """
        if not signals:
            return 0
        
        if weights is None:
            weights = [1.0] * len(signals)
        
        weighted_sum = sum(s * w for s, w in zip(signals, weights))
        total_weight = sum(weights)
        
        avg_signal = weighted_sum / total_weight
        
        if avg_signal > 0.3:
            return 1
        elif avg_signal < -0.3:
            return -1
        return 0
    
    def calculate_signal_strength(self, signals: List[int]) -> float:
        """
        Calculate signal strength from multiple indicators
        
        Args:
            signals: List of signals (1, -1, 0)
            
        Returns:
            Signal strength (0.0 to 1.0)
        """
        if not signals:
            return 0.0
        
        # Count agreements
        buy_signals = sum(1 for s in signals if s == 1)
        sell_signals = sum(1 for s in signals if s == -1)
        
        total_signals = len(signals)
        max_agreement = max(buy_signals, sell_signals)
        
        strength = max_agreement / total_signals
        
        return strength
    
    def get_signal_reason(self, indicators: Dict, direction: int) -> str:
        """
        Generate human-readable signal reason
        
        Args:
            indicators: Dictionary of indicator values
            direction: Signal direction
            
        Returns:
            Reason string
        """
        reasons = []
        
        if direction == 1:
            reasons.append("BUY signal:")
        elif direction == -1:
            reasons.append("SELL signal:")
        else:
            return "No signal"
        
        # Add indicator reasons
        for key, value in indicators.items():
            if isinstance(value, (int, float)):
                reasons.append(f"{key}={value:.2f}")
        
        return " | ".join(reasons)
