# 📊 ML Model Evaluation Guide

Complete guide to evaluating and comparing your ML models.

---

## 🎯 What It Does

The evaluation script (`ml_training/6_evaluate_models.py`) provides:

1. **Classification Metrics**
   - Accuracy
   - Precision
   - Recall
   - F1 Score
   - ROC AUC

2. **Trading Metrics**
   - Total trades
   - Win rate
   - Profit factor
   - Confusion matrix

3. **Visual Comparisons**
   - Metrics comparison charts
   - Trading performance charts
   - Confusion matrices

4. **Results Export**
   - JSON file with all metrics
   - PNG charts for analysis

---

## 🚀 Quick Start

### Step 1: Train Models

First, train at least one model:

```bash
# Train XGBoost (recommended to start)
python ml_training/3_train_xgboost.py

# Optional: Train LSTM
python ml_training/4_train_lstm.py

# Optional: Train Ensemble
python ml_training/5_train_ensemble.py
```

### Step 2: Evaluate Models

Run the evaluation script:

```bash
python ml_training/6_evaluate_models.py
```

### Step 3: Review Results

Check the output:
- Console: Detailed metrics for each model
- `data/models/evaluation_results.json`: All metrics in JSON
- `data/models/model_comparison_metrics.png`: Classification metrics chart
- `data/models/model_comparison_trading.png`: Trading metrics chart
- `data/models/confusion_matrices.png`: Confusion matrices

---

## 📈 Understanding the Metrics

### Classification Metrics

**Accuracy**: Overall correctness
- Formula: (TP + TN) / Total
- Good: > 0.55
- Excellent: > 0.60

**Precision**: When model predicts BUY, how often is it correct?
- Formula: TP / (TP + FP)
- Good: > 0.55
- Excellent: > 0.65

**Recall**: Of all actual BUY opportunities, how many did we catch?
- Formula: TP / (TP + FN)
- Good: > 0.50
- Excellent: > 0.60

**F1 Score**: Balance between precision and recall
- Formula: 2 * (Precision * Recall) / (Precision + Recall)
- Good: > 0.55
- Excellent: > 0.62

**ROC AUC**: Model's ability to distinguish between classes
- Range: 0.5 (random) to 1.0 (perfect)
- Good: > 0.60
- Excellent: > 0.70

### Trading Metrics

**Win Rate**: Percentage of profitable trades
- Formula: Winning Trades / Total Trades
- Break-even: 50% (with 1:1 R:R)
- Good: > 55%
- Excellent: > 60%

**Profit Factor**: Ratio of gross profit to gross loss
- Formula: Gross Profit / Gross Loss
- Break-even: 1.0
- Good: > 1.5
- Excellent: > 2.0

### Confusion Matrix

```
                Predicted
              Sell    Buy
Actual Sell   TN      FP
       Buy    FN      TP
```

- **TN (True Negative)**: Correctly predicted SELL
- **FP (False Positive)**: Predicted BUY, was SELL (bad trade)
- **FN (False Negative)**: Predicted SELL, was BUY (missed opportunity)
- **TP (True Positive)**: Correctly predicted BUY (good trade)

---

## 📊 Example Output

### Console Output

```
============================================================
ML MODEL EVALUATION
============================================================
Found 2 feature files
Using data file: data/training/XAUUSD_M30_365d_features.csv
Features: 77, Samples: 17494
Test set size: 3499 samples

============================================================
Evaluating XGBoost
============================================================

Classification Metrics:
  Accuracy:  0.5873
  Precision: 0.6012
  Recall:    0.5234
  F1 Score:  0.5597
  ROC AUC:   0.6234

Trading Metrics:
  Total Trades:  1823
  Win Rate:      52.34%
  Profit Factor: 1.45

Confusion Matrix:
  TN:  1089  FP:   587
  FN:   858  TP:   965

============================================================
MODEL COMPARISON
============================================================

Performance Comparison:
          accuracy  precision  recall  f1_score  win_rate  profit_factor
XGBoost     0.5873     0.6012  0.5234    0.5597    0.5234           1.45
LSTM        0.5645     0.5823  0.5012    0.5389    0.5012           1.32

🏆 Best Model: XGBoost
   F1 Score: 0.5597
   Win Rate: 52.34%
   Profit Factor: 1.45

============================================================
EVALUATION COMPLETE
============================================================
Evaluated 2 model(s)
Results saved to:
  - data/models/evaluation_results.json
  - data/models/model_comparison_metrics.png
  - data/models/model_comparison_trading.png
  - data/models/confusion_matrices.png
```

---

## 🎨 Visual Outputs

### 1. Metrics Comparison Chart
Shows accuracy, precision, recall, and F1 score for all models side-by-side.

### 2. Trading Performance Chart
Shows win rate and profit factor for all models.

### 3. Confusion Matrices
Visual representation of prediction accuracy for each model.

---

## 📁 Output Files

### evaluation_results.json

```json
{
  "XGBoost": {
    "model_name": "XGBoost",
    "accuracy": 0.5873,
    "precision": 0.6012,
    "recall": 0.5234,
    "f1_score": 0.5597,
    "roc_auc": 0.6234,
    "total_trades": 1823,
    "win_rate": 0.5234,
    "profit_factor": 1.45,
    "confusion_matrix": [[1089, 587], [858, 965]]
  }
}
```

---

## 🔍 Interpreting Results

### Good Model Characteristics

✅ **F1 Score > 0.55**: Balanced performance
✅ **Win Rate > 52%**: Profitable with 1:1 R:R
✅ **Profit Factor > 1.5**: Good risk/reward
✅ **Precision > 0.55**: Reliable signals
✅ **ROC AUC > 0.60**: Good discrimination

### Warning Signs

⚠️ **F1 Score < 0.50**: Poor performance
⚠️ **Win Rate < 50%**: Losing strategy
⚠️ **Profit Factor < 1.0**: Losing money
⚠️ **High FP (False Positives)**: Too many bad trades
⚠️ **High FN (False Negatives)**: Missing opportunities

---

## 🎯 Model Selection Guide

### Choose XGBoost If:
- ✅ Best F1 score
- ✅ Highest win rate
- ✅ Best profit factor
- ✅ Fast predictions

### Choose LSTM If:
- ✅ Better at capturing sequences
- ✅ Good for trending markets
- ✅ Higher recall (catches more opportunities)

### Choose Ensemble If:
- ✅ Combines strengths of both
- ✅ Most stable performance
- ✅ Best overall metrics

---

## 🔧 Customization

### Evaluate Specific Model

Edit the script to evaluate only one model:

```python
# In main() function, comment out models you don't want:
model_files = {
    'XGBoost': models_dir / 'xgboost_model.pkl',
    # 'LSTM': models_dir / 'lstm_model.pkl',  # Skip LSTM
    # 'Ensemble': models_dir / 'ensemble_model.pkl'  # Skip Ensemble
}
```

### Change Test Split

Modify the train/test split ratio:

```python
# Use last 30% as test instead of 20%
split_idx = int(len(X) * 0.7)  # Changed from 0.8
```

### Add Custom Metrics

Add your own metrics in the `evaluate_model` method:

```python
# Add Sharpe ratio, max drawdown, etc.
metrics['sharpe_ratio'] = calculate_sharpe(returns)
metrics['max_drawdown'] = calculate_max_drawdown(equity_curve)
```

---

## 📊 Comparison with Backtesting

### Evaluation Script
- Uses historical data
- Tests prediction accuracy
- Fast (seconds)
- Good for model selection

### Backtesting
- Simulates real trading
- Tests full strategy
- Slower (minutes)
- Good for strategy validation

**Recommendation**: Use evaluation for quick model comparison, then backtest the best model.

---

## 🔄 Re-evaluation Workflow

### When to Re-evaluate

1. **After retraining models** (monthly)
2. **After adding new features**
3. **After parameter tuning**
4. **When performance degrades**

### Workflow

```bash
# 1. Extract fresh data
python ml_training/1_extract_data.py

# 2. Prepare features
python ml_training/2_prepare_features.py

# 3. Retrain models
python ml_training/3_train_xgboost.py
python ml_training/4_train_lstm.py
python ml_training/5_train_ensemble.py

# 4. Evaluate and compare
python ml_training/6_evaluate_models.py

# 5. Review results and choose best model
```

---

## 💡 Tips

### 1. Compare Multiple Runs
Save results with timestamps to track improvements:
```bash
python ml_training/6_evaluate_models.py
# Rename output: evaluation_results_2024_02_23.json
```

### 2. Focus on Trading Metrics
Classification metrics are good, but trading metrics (win rate, profit factor) matter more for profitability.

### 3. Consider Market Conditions
Models may perform differently in:
- Trending vs ranging markets
- High vs low volatility
- Different symbols

### 4. Use Ensemble for Production
If XGBoost and LSTM both perform well, ensemble usually provides the most stable results.

---

## 🐛 Troubleshooting

### Error: No models found

**Solution**: Train at least one model first
```bash
python ml_training/3_train_xgboost.py
```

### Error: No feature files found

**Solution**: Prepare features first
```bash
python ml_training/2_prepare_features.py
```

### Error: Module not found

**Solution**: Install required packages
```bash
pip install matplotlib seaborn scikit-learn
```

### Charts not displaying

**Solution**: Charts are saved as PNG files in `data/models/`, open them manually

---

## 📈 Next Steps

After evaluation:

1. **Choose best model** based on metrics
2. **Update config** to use that model
3. **Backtest** the strategy
4. **Test on demo** account
5. **Monitor performance** in live trading

---

## 🎓 Advanced Usage

### Cross-Validation

For more robust evaluation, implement k-fold cross-validation:

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(model, X, y, cv=5, scoring='f1')
print(f"CV F1 Score: {scores.mean():.4f} (+/- {scores.std():.4f})")
```

### Feature Importance

Analyze which features contribute most:

```python
# For XGBoost
import matplotlib.pyplot as plt
from xgboost import plot_importance

plot_importance(model, max_num_features=20)
plt.savefig('feature_importance.png')
```

### Learning Curves

Plot learning curves to detect overfitting:

```python
from sklearn.model_selection import learning_curve

train_sizes, train_scores, val_scores = learning_curve(
    model, X, y, cv=5, scoring='f1'
)
# Plot train_scores vs val_scores
```

---

## 📚 Summary

### Quick Commands

```bash
# Evaluate all models
python ml_training/6_evaluate_models.py

# View results
cat data/models/evaluation_results.json

# View charts
# Open PNG files in data/models/
```

### Key Metrics to Watch

1. **F1 Score** - Overall model quality
2. **Win Rate** - Trading profitability
3. **Profit Factor** - Risk/reward ratio

### Decision Criteria

- F1 > 0.55 → Good model
- Win Rate > 52% → Profitable
- Profit Factor > 1.5 → Good risk/reward

---

**ML Model Evaluation - Complete!** 📊

Evaluate your models and choose the best one for trading!

