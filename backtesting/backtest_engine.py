"""
Backtesting engine for GEM Trading V2
Test strategies on historical data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
from dataclasses import dataclass, field


@dataclass
class BacktestTrade:
    """Represents a single trade in backtest"""
    entry_time: datetime
    exit_time: Optional[datetime] = None
    symbol: str = ''
    direction: int = 0  # 1=buy, -1=sell
    entry_price: float = 0.0
    exit_price: float = 0.0
    stop_loss: float = 0.0
    take_profit: float = 0.0
    volume: float = 0.0
    profit: float = 0.0
    profit_pct: float = 0.0
    reason: str = ''
    status: str = 'open'  # open, closed, stopped, target


@dataclass
class BacktestResults:
    """Backtest results and metrics"""
    trades: List[BacktestTrade] = field(default_factory=list)
    initial_balance: float = 10000.0
    final_balance: float = 10000.0
    total_profit: float = 0.0
    total_profit_pct: float = 0.0
    
    # Trade statistics
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    
    # Profit statistics
    gross_profit: float = 0.0
    gross_loss: float = 0.0
    profit_factor: float = 0.0
    average_win: float = 0.0
    average_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    
    # Risk metrics
    max_drawdown: float = 0.0
    max_drawdown_pct: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    
    # Timing
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    duration_days: int = 0


class BacktestEngine:
    """Backtest trading strategies on historical data"""
    
    def __init__(
        self,
        strategy,
        initial_balance: float = 10000.0,
        risk_per_trade: float = 1.0,
        max_positions: int = 5,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize backtest engine
        
        Args:
            strategy: Trading strategy instance
            initial_balance: Starting balance
            risk_per_trade: Risk percentage per trade
            max_positions: Maximum concurrent positions
            logger: Logger instance
        """
        self.strategy = strategy
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.risk_per_trade = risk_per_trade
        self.max_positions = max_positions
        self.logger = logger or logging.getLogger(__name__)
        
        self.open_trades: List[BacktestTrade] = []
        self.closed_trades: List[BacktestTrade] = []
        self.equity_curve: List[Tuple[datetime, float]] = []
    
    def run(
        self,
        data: pd.DataFrame,
        symbol: str = 'XAUUSD'
    ) -> BacktestResults:
        """
        Run backtest on historical data
        
        Args:
            data: OHLCV DataFrame
            symbol: Symbol name
            
        Returns:
            BacktestResults object
        """
        self.logger.info(f"Starting backtest for {symbol}")
        self.logger.info(f"Data: {len(data)} bars from {data['time'].iloc[0]} to {data['time'].iloc[-1]}")
        
        # Reset state
        self.current_balance = self.initial_balance
        self.open_trades = []
        self.closed_trades = []
        self.equity_curve = [(data['time'].iloc[0], self.initial_balance)]
        
        # Iterate through data
        for i in range(100, len(data)):  # Start after 100 bars for indicators
            current_bar = data.iloc[i]
            historical_data = data.iloc[:i+1]
            
            # Update open positions
            self._update_positions(current_bar)
            
            # Check for new signals (if we have room for more positions)
            if len(self.open_trades) < self.max_positions:
                signal = self.strategy.analyze(historical_data, symbol)
                
                if signal.direction != 0:
                    self._open_trade(signal, current_bar, symbol)
            
            # Record equity
            current_equity = self._calculate_equity(current_bar)
            self.equity_curve.append((current_bar['time'], current_equity))
        
        # Close any remaining open trades
        if self.open_trades:
            final_bar = data.iloc[-1]
            for trade in self.open_trades[:]:
                self._close_trade(trade, final_bar['close'], final_bar['time'], 'end_of_data')
        
        # Calculate results
        results = self._calculate_results(data)
        
        self.logger.info(f"Backtest complete: {results.total_trades} trades, "
                        f"Win rate: {results.win_rate:.1f}%, "
                        f"Profit: ${results.total_profit:.2f} ({results.total_profit_pct:.1f}%)")
        
        return results
    
    def _open_trade(self, signal, bar: pd.Series, symbol: str):
        """Open a new trade"""
        # Calculate position size
        risk_amount = self.current_balance * (self.risk_per_trade / 100)
        stop_distance = abs(signal.entry_price - signal.stop_loss) if signal.stop_loss else signal.entry_price * 0.02
        
        if stop_distance > 0:
            volume = risk_amount / stop_distance
            volume = round(volume, 2)
            volume = max(0.01, min(volume, 10.0))  # Limit volume
        else:
            volume = 0.01
        
        trade = BacktestTrade(
            entry_time=bar['time'],
            symbol=symbol,
            direction=signal.direction,
            entry_price=signal.entry_price,
            stop_loss=signal.stop_loss or 0,
            take_profit=signal.take_profit or 0,
            volume=volume,
            reason=signal.reason,
            status='open'
        )
        
        self.open_trades.append(trade)
        self.logger.debug(f"Opened {['SELL', 'NEUTRAL', 'BUY'][signal.direction+1]} at {signal.entry_price:.5f}")
    
    def _update_positions(self, bar: pd.Series):
        """Update open positions and check for exits"""
        for trade in self.open_trades[:]:
            # Check stop loss
            if trade.stop_loss > 0:
                if trade.direction == 1 and bar['low'] <= trade.stop_loss:
                    self._close_trade(trade, trade.stop_loss, bar['time'], 'stop_loss')
                    continue
                elif trade.direction == -1 and bar['high'] >= trade.stop_loss:
                    self._close_trade(trade, trade.stop_loss, bar['time'], 'stop_loss')
                    continue
            
            # Check take profit
            if trade.take_profit > 0:
                if trade.direction == 1 and bar['high'] >= trade.take_profit:
                    self._close_trade(trade, trade.take_profit, bar['time'], 'take_profit')
                    continue
                elif trade.direction == -1 and bar['low'] <= trade.take_profit:
                    self._close_trade(trade, trade.take_profit, bar['time'], 'take_profit')
                    continue
    
    def _close_trade(self, trade: BacktestTrade, exit_price: float, exit_time: datetime, reason: str):
        """Close a trade"""
        trade.exit_time = exit_time
        trade.exit_price = exit_price
        trade.status = reason
        
        # Calculate profit
        if trade.direction == 1:
            trade.profit = (exit_price - trade.entry_price) * trade.volume
        else:
            trade.profit = (trade.entry_price - exit_price) * trade.volume
        
        trade.profit_pct = (trade.profit / self.current_balance) * 100
        
        # Update balance
        self.current_balance += trade.profit
        
        # Move to closed trades
        self.open_trades.remove(trade)
        self.closed_trades.append(trade)
        
        self.logger.debug(f"Closed trade: profit=${trade.profit:.2f} ({trade.profit_pct:.2f}%), reason={reason}")
    
    def _calculate_equity(self, bar: pd.Series) -> float:
        """Calculate current equity including open positions"""
        equity = self.current_balance
        
        for trade in self.open_trades:
            if trade.direction == 1:
                unrealized = (bar['close'] - trade.entry_price) * trade.volume
            else:
                unrealized = (trade.entry_price - bar['close']) * trade.volume
            equity += unrealized
        
        return equity
    
    def _calculate_results(self, data: pd.DataFrame) -> BacktestResults:
        """Calculate backtest results and metrics"""
        results = BacktestResults()
        
        results.trades = self.closed_trades
        results.initial_balance = self.initial_balance
        results.final_balance = self.current_balance
        results.total_profit = self.current_balance - self.initial_balance
        results.total_profit_pct = (results.total_profit / self.initial_balance) * 100
        
        # Trade statistics
        results.total_trades = len(self.closed_trades)
        
        if results.total_trades > 0:
            winning_trades = [t for t in self.closed_trades if t.profit > 0]
            losing_trades = [t for t in self.closed_trades if t.profit < 0]
            
            results.winning_trades = len(winning_trades)
            results.losing_trades = len(losing_trades)
            results.win_rate = (results.winning_trades / results.total_trades) * 100
            
            # Profit statistics
            results.gross_profit = sum(t.profit for t in winning_trades)
            results.gross_loss = abs(sum(t.profit for t in losing_trades))
            
            if results.gross_loss > 0:
                results.profit_factor = results.gross_profit / results.gross_loss
            
            if winning_trades:
                results.average_win = results.gross_profit / len(winning_trades)
                results.largest_win = max(t.profit for t in winning_trades)
            
            if losing_trades:
                results.average_loss = results.gross_loss / len(losing_trades)
                results.largest_loss = min(t.profit for t in losing_trades)
            
            # Risk metrics
            results.max_drawdown, results.max_drawdown_pct = self._calculate_max_drawdown()
            results.sharpe_ratio = self._calculate_sharpe_ratio()
            results.sortino_ratio = self._calculate_sortino_ratio()
        
        # Timing
        results.start_date = data['time'].iloc[0]
        results.end_date = data['time'].iloc[-1]
        results.duration_days = (results.end_date - results.start_date).days
        
        return results
    
    def _calculate_max_drawdown(self) -> Tuple[float, float]:
        """Calculate maximum drawdown"""
        if not self.equity_curve:
            return 0.0, 0.0
        
        equity_values = [e[1] for e in self.equity_curve]
        peak = equity_values[0]
        max_dd = 0
        
        for equity in equity_values:
            if equity > peak:
                peak = equity
            dd = peak - equity
            if dd > max_dd:
                max_dd = dd
        
        max_dd_pct = (max_dd / peak * 100) if peak > 0 else 0
        
        return max_dd, max_dd_pct
    
    def _calculate_sharpe_ratio(self) -> float:
        """Calculate Sharpe ratio"""
        if len(self.closed_trades) < 2:
            return 0.0
        
        returns = [t.profit_pct for t in self.closed_trades]
        
        if len(returns) == 0:
            return 0.0
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
        
        # Annualized Sharpe (assuming 252 trading days)
        sharpe = (mean_return / std_return) * np.sqrt(252)
        
        return sharpe
    
    def _calculate_sortino_ratio(self) -> float:
        """Calculate Sortino ratio (only considers downside volatility)"""
        if len(self.closed_trades) < 2:
            return 0.0
        
        returns = [t.profit_pct for t in self.closed_trades]
        
        if len(returns) == 0:
            return 0.0
        
        mean_return = np.mean(returns)
        
        # Only negative returns
        negative_returns = [r for r in returns if r < 0]
        
        if len(negative_returns) == 0:
            return 0.0
        
        downside_std = np.std(negative_returns)
        
        if downside_std == 0:
            return 0.0
        
        # Annualized Sortino
        sortino = (mean_return / downside_std) * np.sqrt(252)
        
        return sortino
