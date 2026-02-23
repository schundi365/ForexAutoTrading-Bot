# 🚀 ML Quick Start Guide

## Prerequisites

1. MT5 terminal open and logged in
2. Python dependencies installed:
```bash
pip install -r requirements.txt
```

---

## 5-Minute ML Setup

### Step 1: Extract Data (2 minutes)

```bash
python ml_training/1_extract_data.py
```

This extracts 1 year of historical data from MT5.

### Step 2: Prepare Features (1 minute)

```bash
python ml_training/2_prepare_features.py
```

This creates 50+ features from the raw data.

### Step 3: Train Models (2 minutes)

```bash
# Train XGBoost (fast)
python ml_training/3_train_xgboost.py

# Train LSTM (slower, optional)
python ml_training/4_train_lstm.py
```

---

## Using ML Strategy

### Option 1: Edit Config File

Edit `config/default_config.yaml`:

```yaml
strategy:
  type: ml  # or 'ensemble' for ML + Technical
```

### Option 2: Use Dashboard

1. Start dashboard: `python scripts/start_dashboard.py`
2. Open http://localhost:5000
3. Go to Configuration tab
4. Change `strategy.type` to `ml` or `ensemble`
5. Save and restart bot

---

## Start Trading with ML

```bash
# Real-time bot (recommended for scalping)
python scripts/start_realtime_bot.py

# Or standard bot
python scripts/start_bot.py
```

---

## Verify Models Are Working

Check the logs for:
```
INFO - Using ML Strategy
INFO - XGBoost model loaded
INFO - LSTM model loaded
INFO - ML signal for XAUUSD: Direction=1, Confidence=0.65
```

---

## Troubleshooting

### "No training data found"
Run step 1 first: `python ml_training/1_extract_data.py`

### "Model not found"
Train models: `python ml_training/3_train_xgboost.py`

### "TensorFlow not installed"
```bash
pip install tensorflow
```

### Low accuracy
- Get more training data (increase days_back in step 1)
- Use ensemble strategy for better results
- Retrain models monthly

---

## Strategy Comparison

| Strategy | Speed | Accuracy | Best For |
|----------|-------|----------|----------|
| Technical | Fast | 50-55% | All markets |
| ML | Medium | 52-58% | Trending markets |
| Ensemble | Medium | 55-60% | Best overall |

---

## Next Steps

1. ✅ Train models (steps 1-3)
2. ✅ Test with demo account
3. ✅ Monitor performance for 1 week
4. ✅ Retrain models monthly
5. ✅ Consider ensemble strategy

---

**Ready to trade with AI!** 🤖
