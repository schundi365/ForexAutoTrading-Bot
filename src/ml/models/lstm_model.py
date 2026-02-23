"""
LSTM model for sequence-based price prediction
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple
import logging
from pathlib import Path

try:
    from tensorflow import keras
    from tensorflow.keras import layers
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False


class LSTMModel:
    """LSTM neural network for trading signals"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize LSTM model
        
        Args:
            config: Model configuration
            logger: Logger instance
        """
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow not installed. Run: pip install tensorflow")
        
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        self.model = None
        self.threshold = self.config.get('threshold', 0.6)
        
        # Model parameters
        self.sequence_length = self.config.get('sequence_length', 60)
        self.n_features = None
        self.lstm_units = self.config.get('lstm_units', [64, 32])
        self.dropout = self.config.get('dropout', 0.2)
        self.epochs = self.config.get('epochs', 50)
        self.batch_size = self.config.get('batch_size', 32)
    
    def build_model(self, n_features: int):
        """
        Build LSTM architecture
        
        Args:
            n_features: Number of input features
        """
        self.n_features = n_features
        
        model = keras.Sequential()
        
        # First LSTM layer
        model.add(layers.LSTM(
            self.lstm_units[0],
            return_sequences=True if len(self.lstm_units) > 1 else False,
            input_shape=(self.sequence_length, n_features)
        ))
        model.add(layers.Dropout(self.dropout))
        
        # Additional LSTM layers
        for i, units in enumerate(self.lstm_units[1:]):
            return_seq = i < len(self.lstm_units) - 2
            model.add(layers.LSTM(units, return_sequences=return_seq))
            model.add(layers.Dropout(self.dropout))
        
        # Output layer
        model.add(layers.Dense(1, activation='sigmoid'))
        
        # Compile
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        self.logger.info(f"LSTM model built with {n_features} features")
    
    def train(self, X: np.ndarray, y: np.ndarray, test_size: float = 0.2) -> Dict:
        """
        Train LSTM model
        
        Args:
            X: 3D array of sequences (samples, sequence_length, features)
            y: Target labels
            test_size: Test set size
            
        Returns:
            Training metrics
        """
        self.logger.info("Training LSTM model...")
        
        # Build model if not built
        if self.model is None:
            self.build_model(X.shape[2])
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Train
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=self.epochs,
            batch_size=self.batch_size,
            verbose=0
        )
        
        # Evaluate
        metrics = self.evaluate(X_test, y_test)
        
        self.logger.info(f"Training complete - Accuracy: {metrics['accuracy']:.4f}")
        
        return metrics
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict class labels
        
        Args:
            X: 3D array of sequences
            
        Returns:
            Predicted labels (0 or 1)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get probabilities
        proba = self.predict_proba(X)
        
        # Apply threshold
        predictions = (proba >= self.threshold).astype(int).flatten()
        
        return predictions
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict class probabilities
        
        Args:
            X: 3D array of sequences
            
        Returns:
            Probability array
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        return self.model.predict(X, verbose=0)
    
    def evaluate(self, X: np.ndarray, y: np.ndarray) -> Dict:
        """
        Evaluate model performance
        
        Args:
            X: 3D array of sequences
            y: True labels
            
        Returns:
            Dictionary of metrics
        """
        predictions = self.predict(X)
        
        metrics = {
            'accuracy': accuracy_score(y, predictions),
            'precision': precision_score(y, predictions, zero_division=0),
            'recall': recall_score(y, predictions, zero_division=0),
            'f1': f1_score(y, predictions, zero_division=0)
        }
        
        return metrics
    
    def save_model(self, path: str):
        """
        Save model to file
        
        Args:
            path: File path
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Create directory if needed
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        # Save model
        self.model.save(path)
        
        # Save metadata
        metadata_path = path.replace('.h5', '_metadata.pkl')
        import pickle
        metadata = {
            'sequence_length': self.sequence_length,
            'n_features': self.n_features,
            'threshold': self.threshold,
            'lstm_units': self.lstm_units,
            'dropout': self.dropout
        }
        with open(metadata_path, 'wb') as f:
            pickle.dump(metadata, f)
        
        self.logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str):
        """
        Load model from file
        
        Args:
            path: File path
        """
        # Load model
        self.model = keras.models.load_model(path)
        
        # Load metadata
        metadata_path = path.replace('.h5', '_metadata.pkl')
        import pickle
        with open(metadata_path, 'rb') as f:
            metadata = pickle.load(f)
        
        self.sequence_length = metadata['sequence_length']
        self.n_features = metadata['n_features']
        self.threshold = metadata.get('threshold', 0.6)
        self.lstm_units = metadata.get('lstm_units', [64, 32])
        self.dropout = metadata.get('dropout', 0.2)
        
        self.logger.info(f"Model loaded from {path}")
