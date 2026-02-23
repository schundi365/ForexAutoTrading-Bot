"""
Ensemble model combining multiple ML models
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional
import logging


class EnsembleModel:
    """Ensemble voting system for multiple models"""
    
    def __init__(self, config: Dict = None, logger: Optional[logging.Logger] = None):
        """
        Initialize ensemble model
        
        Args:
            config: Ensemble configuration
            logger: Logger instance
        """
        self.config = config or {}
        self.logger = logger or logging.getLogger(__name__)
        
        self.models = {}
        self.weights = {}
        self.voting_method = self.config.get('voting_method', 'weighted')
        self.threshold = self.config.get('threshold', 0.5)
    
    def add_model(self, name: str, model, weight: float = 1.0):
        """
        Add model to ensemble
        
        Args:
            name: Model name
            model: Model instance with predict_proba method
            weight: Model weight for voting
        """
        self.models[name] = model
        self.weights[name] = weight
        self.logger.info(f"Added model '{name}' with weight {weight}")
    
    def predict(self, X: Dict[str, any]) -> np.ndarray:
        """
        Predict using ensemble
        
        Args:
            X: Dictionary of inputs for each model
               e.g., {'xgboost': features_df, 'lstm': sequences}
            
        Returns:
            Predicted labels (0 or 1)
        """
        if not self.models:
            raise ValueError("No models in ensemble. Add models first.")
        
        # Get probabilities from each model
        probabilities = self.predict_proba(X)
        
        # Apply threshold
        predictions = (probabilities >= self.threshold).astype(int)
        
        return predictions
    
    def predict_proba(self, X: Dict[str, any]) -> np.ndarray:
        """
        Predict probabilities using ensemble
        
        Args:
            X: Dictionary of inputs for each model
            
        Returns:
            Probability array
        """
        if not self.models:
            raise ValueError("No models in ensemble. Add models first.")
        
        if self.voting_method == 'majority':
            return self._majority_voting(X)
        elif self.voting_method == 'weighted':
            return self._weighted_voting(X)
        elif self.voting_method == 'confidence':
            return self._confidence_voting(X)
        else:
            raise ValueError(f"Unknown voting method: {self.voting_method}")
    
    def _majority_voting(self, X: Dict[str, any]) -> np.ndarray:
        """
        Simple majority voting
        
        Args:
            X: Dictionary of inputs
            
        Returns:
            Probability array
        """
        predictions = []
        
        for name, model in self.models.items():
            if name not in X:
                continue
            
            # Get prediction
            pred = model.predict(X[name])
            predictions.append(pred)
        
        # Stack predictions
        predictions = np.array(predictions)
        
        # Majority vote
        majority = np.mean(predictions, axis=0)
        
        return majority
    
    def _weighted_voting(self, X: Dict[str, any]) -> np.ndarray:
        """
        Weighted voting based on model weights
        
        Args:
            X: Dictionary of inputs
            
        Returns:
            Probability array
        """
        weighted_probs = []
        total_weight = 0
        
        for name, model in self.models.items():
            if name not in X:
                continue
            
            # Get probabilities
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X[name])
                # Handle different probability formats
                if proba.ndim == 2:
                    if proba.shape[1] == 2:
                        # Binary classification with 2 columns [prob_class_0, prob_class_1]
                        proba = proba[:, 1]  # Get probability of class 1
                    elif proba.shape[1] == 1:
                        # Single column probability
                        proba = proba.flatten()
                elif proba.ndim == 1:
                    # Already 1D
                    pass
                else:
                    raise ValueError(f"Unexpected probability shape from {name}: {proba.shape}")
            else:
                proba = model.predict(X[name])
                if proba.ndim > 1:
                    proba = proba.flatten()
            
            # Apply weight
            weight = self.weights.get(name, 1.0)
            weighted_probs.append(proba * weight)
            total_weight += weight
        
        # Combine weighted probabilities
        if not weighted_probs:
            raise ValueError("No valid predictions from models")
        
        weighted_probs = np.array(weighted_probs)
        ensemble_proba = np.sum(weighted_probs, axis=0) / total_weight
        
        return ensemble_proba
    
    def _confidence_voting(self, X: Dict[str, any]) -> np.ndarray:
        """
        Confidence-based voting (higher confidence = more weight)
        
        Args:
            X: Dictionary of inputs
            
        Returns:
            Probability array
        """
        predictions = []
        confidences = []
        
        for name, model in self.models.items():
            if name not in X:
                continue
            
            # Get probabilities
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X[name])
                # Handle different probability formats
                if proba.ndim == 2:
                    if proba.shape[1] == 2:
                        proba = proba[:, 1]
                    elif proba.shape[1] == 1:
                        proba = proba.flatten()
                elif proba.ndim == 1:
                    pass
                else:
                    raise ValueError(f"Unexpected probability shape from {name}: {proba.shape}")
            else:
                proba = model.predict(X[name])
                if proba.ndim > 1:
                    proba = proba.flatten()
            
            # Calculate confidence (distance from 0.5)
            confidence = np.abs(proba - 0.5) * 2
            
            predictions.append(proba)
            confidences.append(confidence)
        
        # Stack arrays
        predictions = np.array(predictions)
        confidences = np.array(confidences)
        
        # Normalize confidences
        confidence_sum = np.sum(confidences, axis=0)
        confidence_sum = np.where(confidence_sum == 0, 1, confidence_sum)
        
        # Weighted by confidence
        ensemble_proba = np.sum(predictions * confidences, axis=0) / confidence_sum
        
        return ensemble_proba
    
    def get_model_predictions(self, X: Dict[str, any]) -> Dict[str, np.ndarray]:
        """
        Get individual predictions from each model
        
        Args:
            X: Dictionary of inputs
            
        Returns:
            Dictionary of predictions per model
        """
        predictions = {}
        
        for name, model in self.models.items():
            if name not in X:
                continue
            
            predictions[name] = model.predict(X[name])
        
        return predictions
    
    def evaluate_agreement(self, X: Dict[str, any]) -> float:
        """
        Calculate agreement between models
        
        Args:
            X: Dictionary of inputs
            
        Returns:
            Agreement score (0-1)
        """
        predictions = self.get_model_predictions(X)
        
        if len(predictions) < 2:
            return 1.0
        
        # Convert to array
        pred_array = np.array(list(predictions.values()))
        
        # Calculate agreement (percentage of models agreeing)
        agreement = np.mean(np.std(pred_array, axis=0) == 0)
        
        return agreement
