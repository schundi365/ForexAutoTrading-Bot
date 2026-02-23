"""
Feature engineering for ML models
"""

import pandas as pd
import numpy as np
from typing import List, Dict
from src.indicators.momentum import calculate_rsi, calculate_macd
from src.indicators.trend import calculate_ema, calculate_adx
from src.indicators.volatility import calculate_atr, calculate_bollinger_bands
from src.indicators.volume import calculate_obv


class FeatureEngineer:
    """Create features for ML models"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize feature engineer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
    
    def create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Create all features from OHLCV data
        
        Args:
            data: DataFrame with OHLC data
            
        Returns:
            DataFrame with features
        """
        features = data.copy()
        
        # Price features
        features = self._add_price_features(features)
        
        # Technical indicators
        features = self._add_technical_indicators(features)
        
        # Statistical features
        features = self._add_statistical_features(features)
        
        # Time features
        features = self._add_time_features(features)
        
        # Lag features
        features = self._add_lag_features(features)
        
        # Drop NaN values
        features = features.dropna()
        
        return features
    
    def _add_price_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add price-based features"""
        # Returns
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # Price changes
        df['price_change'] = df['close'] - df['open']
        df['price_change_pct'] = (df['close'] - df['open']) / df['open']
        
        # High-Low range
        df['hl_range'] = df['high'] - df['low']
        df['hl_range_pct'] = (df['high'] - df['low']) / df['close']
        
        # Body and wick
        df['body'] = abs(df['close'] - df['open'])
        df['upper_wick'] = df['high'] - df[['open', 'close']].max(axis=1)
        df['lower_wick'] = df[['open', 'close']].min(axis=1) - df['low']
        
        return df
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators"""
        # RSI
        df['rsi'] = calculate_rsi(df['close'], 14)
        df['rsi_fast'] = calculate_rsi(df['close'], 7)
        
        # MACD
        macd, signal, hist = calculate_macd(df['close'])
        df['macd'] = macd
        df['macd_signal'] = signal
        df['macd_hist'] = hist
        
        # EMAs
        df['ema_9'] = calculate_ema(df['close'], 9)
        df['ema_21'] = calculate_ema(df['close'], 21)
        df['ema_50'] = calculate_ema(df['close'], 50)
        df['ema_200'] = calculate_ema(df['close'], 200)
        
        # EMA crossovers
        df['ema_9_21_cross'] = (df['ema_9'] > df['ema_21']).astype(int)
        df['ema_21_50_cross'] = (df['ema_21'] > df['ema_50']).astype(int)
        
        # ADX
        adx, plus_di, minus_di = calculate_adx(df['high'], df['low'], df['close'])
        df['adx'] = adx
        df['plus_di'] = plus_di
        df['minus_di'] = minus_di
        
        # ATR
        df['atr'] = calculate_atr(df['high'], df['low'], df['close'])
        df['atr_pct'] = df['atr'] / df['close']
        
        # Bollinger Bands
        upper, middle, lower = calculate_bollinger_bands(df['close'])
        df['bb_upper'] = upper
        df['bb_middle'] = middle
        df['bb_lower'] = lower
        df['bb_width'] = (upper - lower) / middle
        df['bb_position'] = (df['close'] - lower) / (upper - lower)
        
        # OBV
        if 'volume' in df.columns:
            df['obv'] = calculate_obv(df['close'], df['volume'])
            df['obv_ema'] = calculate_ema(df['obv'], 20)
        
        return df
    
    def _add_statistical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add statistical features"""
        windows = [5, 10, 20]
        
        for window in windows:
            # Rolling statistics
            df[f'mean_{window}'] = df['close'].rolling(window).mean()
            df[f'std_{window}'] = df['close'].rolling(window).std()
            df[f'min_{window}'] = df['close'].rolling(window).min()
            df[f'max_{window}'] = df['close'].rolling(window).max()
            
            # Volatility
            df[f'volatility_{window}'] = df['returns'].rolling(window).std()
            
            # Z-score
            df[f'zscore_{window}'] = (df['close'] - df[f'mean_{window}']) / df[f'std_{window}']
        
        return df
    
    def _add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features"""
        if 'time' in df.columns:
            df['hour'] = pd.to_datetime(df['time']).dt.hour
            df['day_of_week'] = pd.to_datetime(df['time']).dt.dayofweek
            df['day_of_month'] = pd.to_datetime(df['time']).dt.day
            
            # Trading session
            df['asian_session'] = ((df['hour'] >= 0) & (df['hour'] < 8)).astype(int)
            df['european_session'] = ((df['hour'] >= 8) & (df['hour'] < 16)).astype(int)
            df['american_session'] = ((df['hour'] >= 16) & (df['hour'] < 24)).astype(int)
        
        return df
    
    def _add_lag_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add lagged features"""
        lags = [1, 2, 3, 5, 10]
        
        for lag in lags:
            df[f'close_lag_{lag}'] = df['close'].shift(lag)
            df[f'returns_lag_{lag}'] = df['returns'].shift(lag)
            df[f'volume_lag_{lag}'] = df['volume'].shift(lag) if 'volume' in df.columns else 0
        
        return df
    
    def create_labels(self, df: pd.DataFrame, forward_periods: int = 1, threshold: float = 0.0) -> pd.Series:
        """
        Create labels for classification
        
        Args:
            df: DataFrame with price data
            forward_periods: Number of periods to look forward
            threshold: Minimum price change to consider (percentage)
            
        Returns:
            Series with labels (1: up, 0: down)
        """
        future_returns = df['close'].shift(-forward_periods) / df['close'] - 1
        labels = (future_returns > threshold).astype(int)
        return labels
    
    def create_sequences(self, data: np.ndarray, sequence_length: int = 60) -> np.ndarray:
        """
        Create sequences for LSTM
        
        Args:
            data: Feature array
            sequence_length: Length of each sequence
            
        Returns:
            3D array of sequences
        """
        sequences = []
        for i in range(len(data) - sequence_length):
            sequences.append(data[i:i+sequence_length])
        return np.array(sequences)
    
    def normalize_features(self, features: pd.DataFrame, method: str = 'standard') -> pd.DataFrame:
        """
        Normalize features
        
        Args:
            features: Feature DataFrame
            method: 'standard' or 'minmax'
            
        Returns:
            Normalized features
        """
        if method == 'standard':
            return (features - features.mean()) / features.std()
        elif method == 'minmax':
            return (features - features.min()) / (features.max() - features.min())
        return features
    
    def select_features(self, features: pd.DataFrame, labels: pd.Series, top_n: int = 20) -> List[str]:
        """
        Select top features based on importance
        
        Args:
            features: Feature DataFrame
            labels: Target labels
            top_n: Number of top features to select
            
        Returns:
            List of selected feature names
        """
        from sklearn.ensemble import RandomForestClassifier
        
        # Train simple RF to get feature importance
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(features, labels)
        
        # Get feature importance
        importance = pd.DataFrame({
            'feature': features.columns,
            'importance': rf.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance.head(top_n)['feature'].tolist()
