"""
Evaluate and compare ML models performance
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
from datetime import datetime
import logging
import pickle
import json
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve
)
import matplotlib.pyplot as plt
import seaborn as sns

from src.utils.logger import setup_logger


class ModelEvaluator:
    """Evaluate and compare ML models"""
    
    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(__name__)
        self.results = {}
        
    def load_model(self, model_path):
        """Load a trained model"""
        try:
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            self.logger.info(f"Loaded model from {model_path}")
            return model
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            return None
    
    def load_data(self, data_path):
        """Load test data"""
        try:
            data = pd.read_csv(data_path)
            self.logger.info(f"Loaded {len(data)} samples from {data_path}")
            
            # Remove non-numeric columns
            non_numeric_cols = data.select_dtypes(include=['object', 'datetime64']).columns.tolist()
            if non_numeric_cols:
                self.logger.info(f"Removing non-numeric columns: {non_numeric_cols}")
                data = data.drop(columns=non_numeric_cols)
            
            # Ensure all remaining columns are numeric
            data = data.select_dtypes(include=['int64', 'float64', 'int32', 'float32', 'bool'])
            
            # Separate features and labels
            if 'label' in data.columns:
                X = data.drop('label', axis=1)
                y = data['label']
            else:
                # If no label column, create one based on returns
                if 'returns' in data.columns:
                    y = (data['returns'] > 0).astype(int)
                    X = data.drop('returns', axis=1)
                else:
                    raise ValueError("No label or returns column found")
            
            self.logger.info(f"Features: {len(X.columns)}, Samples: {len(X)}")
            return X, y
            
        except Exception as e:
            self.logger.error(f"Error loading data: {e}")
            return None, None
    
    def evaluate_model(self, model, X, y, model_name):
        """Evaluate a single model"""
        self.logger.info(f"\n{'='*60}")
        self.logger.info(f"Evaluating {model_name}")
        self.logger.info(f"{'='*60}")
        
        try:
            # Make predictions
            if hasattr(model, 'predict'):
                y_pred = model.predict(X)
            else:
                self.logger.error(f"{model_name} has no predict method")
                return None
            
            # Get prediction probabilities if available
            if hasattr(model, 'predict_proba'):
                y_proba = model.predict_proba(X)[:, 1]
            else:
                y_proba = y_pred
            
            # Calculate metrics
            metrics = {
                'model_name': model_name,
                'accuracy': accuracy_score(y, y_pred),
                'precision': precision_score(y, y_pred, zero_division=0),
                'recall': recall_score(y, y_pred, zero_division=0),
                'f1_score': f1_score(y, y_pred, zero_division=0),
            }
            
            # Add ROC AUC if probabilities available
            try:
                metrics['roc_auc'] = roc_auc_score(y, y_proba)
            except:
                metrics['roc_auc'] = None
            
            # Confusion matrix
            cm = confusion_matrix(y, y_pred)
            metrics['confusion_matrix'] = cm.tolist()
            
            # Calculate profit metrics (assuming 1:1 risk/reward)
            correct_buys = cm[1, 1]  # True positives
            incorrect_buys = cm[0, 1]  # False positives
            correct_sells = cm[0, 0]  # True negatives
            incorrect_sells = cm[1, 0]  # False negatives
            
            total_trades = correct_buys + incorrect_buys
            win_rate = correct_buys / total_trades if total_trades > 0 else 0
            
            # Profit factor (assuming 1:1 R:R)
            gross_profit = correct_buys
            gross_loss = incorrect_buys
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
            
            metrics['total_trades'] = int(total_trades)
            metrics['win_rate'] = win_rate
            metrics['profit_factor'] = profit_factor
            
            # Log results
            self.logger.info(f"\nClassification Metrics:")
            self.logger.info(f"  Accuracy:  {metrics['accuracy']:.4f}")
            self.logger.info(f"  Precision: {metrics['precision']:.4f}")
            self.logger.info(f"  Recall:    {metrics['recall']:.4f}")
            self.logger.info(f"  F1 Score:  {metrics['f1_score']:.4f}")
            if metrics['roc_auc']:
                self.logger.info(f"  ROC AUC:   {metrics['roc_auc']:.4f}")
            
            self.logger.info(f"\nTrading Metrics:")
            self.logger.info(f"  Total Trades:  {metrics['total_trades']}")
            self.logger.info(f"  Win Rate:      {metrics['win_rate']:.2%}")
            self.logger.info(f"  Profit Factor: {metrics['profit_factor']:.2f}")
            
            self.logger.info(f"\nConfusion Matrix:")
            self.logger.info(f"  TN: {cm[0,0]:5d}  FP: {cm[0,1]:5d}")
            self.logger.info(f"  FN: {cm[1,0]:5d}  TP: {cm[1,1]:5d}")
            
            # Store results
            self.results[model_name] = metrics
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error evaluating {model_name}: {e}")
            return None
    
    def compare_models(self):
        """Compare all evaluated models"""
        if not self.results:
            self.logger.warning("No models to compare")
            return
        
        self.logger.info(f"\n{'='*60}")
        self.logger.info("MODEL COMPARISON")
        self.logger.info(f"{'='*60}")
        
        # Create comparison DataFrame
        df = pd.DataFrame(self.results).T
        
        # Sort by F1 score
        df = df.sort_values('f1_score', ascending=False)
        
        # Display comparison
        self.logger.info("\nPerformance Comparison:")
        self.logger.info(df[['accuracy', 'precision', 'recall', 'f1_score', 'win_rate', 'profit_factor']].to_string())
        
        # Find best model
        best_model = df['f1_score'].idxmax()
        self.logger.info(f"\n🏆 Best Model: {best_model}")
        self.logger.info(f"   F1 Score: {df.loc[best_model, 'f1_score']:.4f}")
        self.logger.info(f"   Win Rate: {df.loc[best_model, 'win_rate']:.2%}")
        self.logger.info(f"   Profit Factor: {df.loc[best_model, 'profit_factor']:.2f}")
        
        return df
    
    def plot_comparison(self, output_dir='data/models'):
        """Create comparison plots"""
        if not self.results:
            self.logger.warning("No models to plot")
            return
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create comparison DataFrame
        df = pd.DataFrame(self.results).T
        
        # Set style
        sns.set_style("whitegrid")
        
        # 1. Metrics comparison bar plot
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Model Performance Comparison', fontsize=16, fontweight='bold')
        
        metrics = ['accuracy', 'precision', 'recall', 'f1_score']
        for idx, metric in enumerate(metrics):
            ax = axes[idx // 2, idx % 2]
            df[metric].plot(kind='bar', ax=ax, color='skyblue', edgecolor='black')
            ax.set_title(metric.replace('_', ' ').title(), fontsize=12, fontweight='bold')
            ax.set_ylabel('Score')
            ax.set_ylim(0, 1)
            ax.grid(axis='y', alpha=0.3)
            
            # Add value labels on bars
            for i, v in enumerate(df[metric]):
                ax.text(i, v + 0.02, f'{v:.3f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'model_comparison_metrics.png', dpi=300, bbox_inches='tight')
        self.logger.info(f"Saved metrics comparison to {output_dir / 'model_comparison_metrics.png'}")
        plt.close()
        
        # 2. Trading metrics comparison
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        fig.suptitle('Trading Performance Comparison', fontsize=16, fontweight='bold')
        
        # Win rate
        df['win_rate'].plot(kind='bar', ax=axes[0], color='lightgreen', edgecolor='black')
        axes[0].set_title('Win Rate', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('Win Rate')
        axes[0].set_ylim(0, 1)
        axes[0].axhline(y=0.5, color='r', linestyle='--', label='50% baseline')
        axes[0].legend()
        axes[0].grid(axis='y', alpha=0.3)
        
        for i, v in enumerate(df['win_rate']):
            axes[0].text(i, v + 0.02, f'{v:.1%}', ha='center', va='bottom')
        
        # Profit factor
        df['profit_factor'].plot(kind='bar', ax=axes[1], color='lightcoral', edgecolor='black')
        axes[1].set_title('Profit Factor', fontsize=12, fontweight='bold')
        axes[1].set_ylabel('Profit Factor')
        axes[1].axhline(y=1.0, color='r', linestyle='--', label='Break-even')
        axes[1].legend()
        axes[1].grid(axis='y', alpha=0.3)
        
        for i, v in enumerate(df['profit_factor']):
            axes[1].text(i, v + 0.05, f'{v:.2f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'model_comparison_trading.png', dpi=300, bbox_inches='tight')
        self.logger.info(f"Saved trading comparison to {output_dir / 'model_comparison_trading.png'}")
        plt.close()
        
        # 3. Confusion matrices
        n_models = len(self.results)
        fig, axes = plt.subplots(1, n_models, figsize=(6*n_models, 5))
        if n_models == 1:
            axes = [axes]
        
        fig.suptitle('Confusion Matrices', fontsize=16, fontweight='bold')
        
        for idx, (model_name, metrics) in enumerate(self.results.items()):
            cm = np.array(metrics['confusion_matrix'])
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx],
                       xticklabels=['Sell', 'Buy'], yticklabels=['Sell', 'Buy'])
            axes[idx].set_title(model_name, fontsize=12, fontweight='bold')
            axes[idx].set_ylabel('True Label')
            axes[idx].set_xlabel('Predicted Label')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'confusion_matrices.png', dpi=300, bbox_inches='tight')
        self.logger.info(f"Saved confusion matrices to {output_dir / 'confusion_matrices.png'}")
        plt.close()
    
    def save_results(self, output_file='data/models/evaluation_results.json'):
        """Save evaluation results to JSON"""
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert numpy types to Python types for JSON serialization
        results_json = {}
        for model_name, metrics in self.results.items():
            results_json[model_name] = {
                k: float(v) if isinstance(v, (np.floating, np.integer)) else v
                for k, v in metrics.items()
            }
        
        with open(output_file, 'w') as f:
            json.dump(results_json, f, indent=2)
        
        self.logger.info(f"Saved results to {output_file}")


def main():
    """Main evaluation function"""
    # Setup logging
    logger = setup_logger('model_evaluation', 'logs/model_evaluation.log')
    
    logger.info("="*60)
    logger.info("ML MODEL EVALUATION")
    logger.info("="*60)
    
    # Initialize evaluator
    evaluator = ModelEvaluator(logger)
    
    # Find available feature files
    training_dir = Path('data/training')
    feature_files = list(training_dir.glob('*_features.csv'))
    
    if not feature_files:
        logger.error("No feature files found in data/training/")
        return
    
    logger.info(f"Found {len(feature_files)} feature files")
    
    # Use the first feature file for evaluation
    data_file = feature_files[0]
    logger.info(f"Using data file: {data_file}")
    
    # Load test data
    X, y = evaluator.load_data(data_file)
    if X is None or y is None:
        logger.error("Failed to load data")
        return
    
    # Split into train/test (use last 20% as test)
    split_idx = int(len(X) * 0.8)
    X_test = X.iloc[split_idx:]
    y_test = y.iloc[split_idx:]
    
    logger.info(f"Test set size: {len(X_test)} samples")
    
    # Find and evaluate available models
    models_dir = Path('data/models')
    model_files = {
        'XGBoost': models_dir / 'xgboost_model.pkl',
        'LSTM': models_dir / 'lstm_model.pkl',
        'Ensemble': models_dir / 'ensemble_model.pkl'
    }
    
    evaluated_count = 0
    for model_name, model_path in model_files.items():
        if model_path.exists():
            logger.info(f"\nFound {model_name} model")
            model = evaluator.load_model(model_path)
            if model:
                evaluator.evaluate_model(model, X_test, y_test, model_name)
                evaluated_count += 1
        else:
            logger.info(f"{model_name} model not found at {model_path}")
    
    if evaluated_count == 0:
        logger.error("No models found to evaluate")
        logger.info("\nTrain models first:")
        logger.info("  python ml_training/3_train_xgboost.py")
        logger.info("  python ml_training/4_train_lstm.py")
        logger.info("  python ml_training/5_train_ensemble.py")
        return
    
    # Compare models
    comparison_df = evaluator.compare_models()
    
    # Create plots
    evaluator.plot_comparison()
    
    # Save results
    evaluator.save_results()
    
    logger.info("\n" + "="*60)
    logger.info("EVALUATION COMPLETE")
    logger.info("="*60)
    logger.info(f"Evaluated {evaluated_count} model(s)")
    logger.info("Results saved to:")
    logger.info("  - data/models/evaluation_results.json")
    logger.info("  - data/models/model_comparison_metrics.png")
    logger.info("  - data/models/model_comparison_trading.png")
    logger.info("  - data/models/confusion_matrices.png")


if __name__ == '__main__':
    main()
