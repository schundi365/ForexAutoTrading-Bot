"""
XGBoost model for price prediction
"""

import numpy as np
import pandas as pd
import pickle
from typing import Dict, Optional, Tuple
import logging
from pathlib import Path

try:
    import xgboost as xgb
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False


class XGBoostModel:
    """XGBoost classifier for trading signals"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize XGBoost model
        
        Args:
            config: Model configuration
            logger: Logger instance
        """
        if not XGBOOST_AVAILABLE:
            raise ImportError("XGBoost not installed. Run: pip install xgboost scikit-learn")
        
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        self.model = None
        self.feature_names = None
        self.threshold = self.config.get('threshold', 0.6)
        
        # Model parameters
        self.params = {
            'objective': 'binary:logistic',
            'max_depth': self.config.get('max_depth', 6),
            'learning_rate': self.config.get('learning_rate', 0.1),
            'n_estimators': self.config.get('n_estimators', 100),
            'subsample': self.config.get('subsample', 0.8),
            'colsample_bytree': self.config.get('colsample_bytree', 0.8),
            'random_state': 42
        }
    
    def train(self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.2) -> Dict:
        """
        Train XGBoost model
        
        Args:
            X: Feature DataFrame
            y: Target labels
            test_size: Test set size
            
        Returns:
            Training metrics
        """
        self.logger.info("Training XGBoost model...")
        
        # Store feature names
        self.feature_names = X.columns.tolist()
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Create model
        self.model = xgb.XGBClassifier(**self.params)
        
        # Train
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )
        
        # Evaluate
        metrics = self.evaluate(X_test, y_test)
        
        self.logger.info(f"Training complete - Accuracy: {metrics['accuracy']:.4f}")
        
        return metrics
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict class labels
        
        Args:
            X: Feature DataFrame
            
        Returns:
            Predicted labels (0 or 1)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get probabilities
        proba = self.predict_proba(X)
        
        # Apply threshold
        predictions = (proba[:, 1] >= self.threshold).astype(int)
        
        return predictions
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict class probabilities
        
        Args:
            X: Feature DataFrame
            
        Returns:
            Probability array [prob_class_0, prob_class_1]
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        return self.model.predict_proba(X)
    
    def evaluate(self, X: pd.DataFrame, y: pd.Series) -> Dict:
        """
        Evaluate model performance
        
        Args:
            X: Feature DataFrame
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
    
    def feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """
        Get feature importance
        
        Args:
            top_n: Number of top features to return
            
        Returns:
            DataFrame with feature importance
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance.head(top_n)
    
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
        
        # Save model and metadata
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names,
            'threshold': self.threshold,
            'params': self.params
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        self.logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str):
        """
        Load model from file
        
        Args:
            path: File path
        """
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.feature_names = model_data['feature_names']
        self.threshold = model_data.get('threshold', 0.6)
        self.params = model_data.get('params', {})
        
        self.logger.info(f"Model loaded from {path}")
