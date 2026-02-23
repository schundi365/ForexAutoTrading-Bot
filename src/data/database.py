"""
Database integration for GEM Trading V2
Stores trades and performance metrics
"""

import sqlite3
from typing import Dict, List, Optional
from datetime import datetime
import logging
from pathlib import Path
import json


class DatabaseManager:
    """Manage database operations for trade history and metrics"""
    
    def __init__(self, db_path: str = "data/trading.db", logger: Optional[logging.Logger] = None):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
            logger: Logger instance
        """
        self.db_path = db_path
        self.logger = logger or logging.getLogger(__name__)
        
        # Create database directory if needed
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Trades table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS trades (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ticket INTEGER UNIQUE,
                        symbol TEXT NOT NULL,
                        type TEXT NOT NULL,
                        volume REAL NOT NULL,
                        open_time TIMESTAMP NOT NULL,
                        open_price REAL NOT NULL,
                        close_time TIMESTAMP,
                        close_price REAL,
                        stop_loss REAL,
                        take_profit REAL,
                        profit REAL,
                        commission REAL,
                        swap REAL,
                        magic INTEGER,
                        comment TEXT,
                        strategy TEXT,
                        reason TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Performance metrics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS performance_metrics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date DATE NOT NULL UNIQUE,
                        total_trades INTEGER DEFAULT 0,
                        winning_trades INTEGER DEFAULT 0,
                        losing_trades INTEGER DEFAULT 0,
                        win_rate REAL DEFAULT 0,
                        total_profit REAL DEFAULT 0,
                        gross_profit REAL DEFAULT 0,
                        gross_loss REAL DEFAULT 0,
                        profit_factor REAL DEFAULT 0,
                        average_win REAL DEFAULT 0,
                        average_loss REAL DEFAULT 0,
                        largest_win REAL DEFAULT 0,
                        largest_loss REAL DEFAULT 0,
                        max_drawdown REAL DEFAULT 0,
                        balance REAL DEFAULT 0,
                        equity REAL DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Signals table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS signals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP NOT NULL,
                        symbol TEXT NOT NULL,
                        direction INTEGER NOT NULL,
                        strength REAL NOT NULL,
                        entry_price REAL NOT NULL,
                        stop_loss REAL,
                        take_profit REAL,
                        strategy TEXT,
                        reason TEXT,
                        indicators TEXT,
                        executed BOOLEAN DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create indexes
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_open_time ON trades(open_time)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_metrics_date ON performance_metrics(date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_signals_timestamp ON signals(timestamp)')
                
                conn.commit()
                self.logger.info(f"Database initialized at {self.db_path}")
        
        except Exception as e:
            self.logger.error(f"Error initializing database: {e}")
    
    def save_trade(self, trade: Dict) -> bool:
        """
        Save trade to database
        
        Args:
            trade: Trade dictionary
            
        Returns:
            True if successful
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO trades (
                        ticket, symbol, type, volume, open_time, open_price,
                        close_time, close_price, stop_loss, take_profit,
                        profit, commission, swap, magic, comment, strategy, reason
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    trade.get('ticket'),
                    trade.get('symbol'),
                    trade.get('type'),
                    trade.get('volume'),
                    trade.get('open_time'),
                    trade.get('open_price'),
                    trade.get('close_time'),
                    trade.get('close_price'),
                    trade.get('stop_loss'),
                    trade.get('take_profit'),
                    trade.get('profit'),
                    trade.get('commission', 0),
                    trade.get('swap', 0),
                    trade.get('magic'),
                    trade.get('comment', ''),
                    trade.get('strategy', ''),
                    trade.get('reason', '')
                ))
                
                conn.commit()
                return True
        
        except Exception as e:
            self.logger.error(f"Error saving trade: {e}")
            return False
    
    def get_trades(
        self,
        symbol: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get trades from database
        
        Args:
            symbol: Filter by symbol
            start_date: Filter by start date
            end_date: Filter by end date
            limit: Maximum number of trades
            
        Returns:
            List of trade dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = "SELECT * FROM trades WHERE 1=1"
                params = []
                
                if symbol:
                    query += " AND symbol = ?"
                    params.append(symbol)
                
                if start_date:
                    query += " AND open_time >= ?"
                    params.append(start_date)
                
                if end_date:
                    query += " AND open_time <= ?"
                    params.append(end_date)
                
                query += " ORDER BY open_time DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
        
        except Exception as e:
            self.logger.error(f"Error getting trades: {e}")
            return []
    
    def save_performance_metrics(self, date: str, metrics: Dict) -> bool:
        """
        Save daily performance metrics
        
        Args:
            date: Date string (YYYY-MM-DD)
            metrics: Metrics dictionary
            
        Returns:
            True if successful
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO performance_metrics (
                        date, total_trades, winning_trades, losing_trades,
                        win_rate, total_profit, gross_profit, gross_loss,
                        profit_factor, average_win, average_loss,
                        largest_win, largest_loss, max_drawdown,
                        balance, equity
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    date,
                    metrics.get('total_trades', 0),
                    metrics.get('winning_trades', 0),
                    metrics.get('losing_trades', 0),
                    metrics.get('win_rate', 0),
                    metrics.get('total_profit', 0),
                    metrics.get('gross_profit', 0),
                    metrics.get('gross_loss', 0),
                    metrics.get('profit_factor', 0),
                    metrics.get('average_win', 0),
                    metrics.get('average_loss', 0),
                    metrics.get('largest_win', 0),
                    metrics.get('largest_loss', 0),
                    metrics.get('max_drawdown', 0),
                    metrics.get('balance', 0),
                    metrics.get('equity', 0)
                ))
                
                conn.commit()
                return True
        
        except Exception as e:
            self.logger.error(f"Error saving metrics: {e}")
            return False
    
    def get_performance_metrics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict]:
        """
        Get performance metrics
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            List of metrics dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = "SELECT * FROM performance_metrics WHERE 1=1"
                params = []
                
                if start_date:
                    query += " AND date >= ?"
                    params.append(start_date)
                
                if end_date:
                    query += " AND date <= ?"
                    params.append(end_date)
                
                query += " ORDER BY date DESC"
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
        
        except Exception as e:
            self.logger.error(f"Error getting metrics: {e}")
            return []
    
    def save_signal(self, signal: Dict) -> bool:
        """
        Save trading signal
        
        Args:
            signal: Signal dictionary
            
        Returns:
            True if successful
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO signals (
                        timestamp, symbol, direction, strength,
                        entry_price, stop_loss, take_profit,
                        strategy, reason, indicators, executed
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    signal.get('timestamp', datetime.now()),
                    signal.get('symbol'),
                    signal.get('direction'),
                    signal.get('strength'),
                    signal.get('entry_price'),
                    signal.get('stop_loss'),
                    signal.get('take_profit'),
                    signal.get('strategy', ''),
                    signal.get('reason', ''),
                    json.dumps(signal.get('indicators', {})),
                    signal.get('executed', False)
                ))
                
                conn.commit()
                return True
        
        except Exception as e:
            self.logger.error(f"Error saving signal: {e}")
            return False
    
    def export_trades_csv(self, output_file: str, **filters) -> bool:
        """
        Export trades to CSV file
        
        Args:
            output_file: Output CSV file path
            **filters: Filters for get_trades()
            
        Returns:
            True if successful
        """
        try:
            import csv
            
            trades = self.get_trades(**filters)
            
            if not trades:
                self.logger.warning("No trades to export")
                return False
            
            with open(output_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=trades[0].keys())
                writer.writeheader()
                writer.writerows(trades)
            
            self.logger.info(f"Exported {len(trades)} trades to {output_file}")
            return True
        
        except Exception as e:
            self.logger.error(f"Error exporting trades: {e}")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Get overall statistics
        
        Returns:
            Statistics dictionary
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total trades
                cursor.execute("SELECT COUNT(*) FROM trades WHERE close_time IS NOT NULL")
                total_trades = cursor.fetchone()[0]
                
                # Winning/losing trades
                cursor.execute("SELECT COUNT(*) FROM trades WHERE profit > 0")
                winning_trades = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM trades WHERE profit < 0")
                losing_trades = cursor.fetchone()[0]
                
                # Profit statistics
                cursor.execute("SELECT SUM(profit) FROM trades WHERE close_time IS NOT NULL")
                total_profit = cursor.fetchone()[0] or 0
                
                cursor.execute("SELECT SUM(profit) FROM trades WHERE profit > 0")
                gross_profit = cursor.fetchone()[0] or 0
                
                cursor.execute("SELECT SUM(profit) FROM trades WHERE profit < 0")
                gross_loss = abs(cursor.fetchone()[0] or 0)
                
                # Calculate metrics
                win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
                profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0
                
                return {
                    'total_trades': total_trades,
                    'winning_trades': winning_trades,
                    'losing_trades': losing_trades,
                    'win_rate': win_rate,
                    'total_profit': total_profit,
                    'gross_profit': gross_profit,
                    'gross_loss': gross_loss,
                    'profit_factor': profit_factor
                }
        
        except Exception as e:
            self.logger.error(f"Error getting statistics: {e}")
            return {}
