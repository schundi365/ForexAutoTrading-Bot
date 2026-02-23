# 🤖 ML Integration Complete - Phase 3

## Overview

Phase 3 (ML Integration) is now complete! The GEM Trading V2 system now includes:

- ✅ XGBoost model for feature-based prediction
- ✅ LSTM model for sequence-based prediction
- ✅ Ensemble model combining multiple models
- ✅ Feature engineering with 50+ features
- ✅ Complete training pipeline (6 scripts)
- ✅ ML strategy for live trading

---

## 📁 New Files Created

### ML Models (`src/ml/models/`)
- `xgboost_model.py` - XGBoost classifier with feature importance
- `lstm_model.py` - LSTM neural network for sequences
- `ensemble_model.py` - Ensemble voting system (majority, weighted, confidence)
- `model_trainer.py` - Unified training interface

### Training Scripts (`ml_training/`)
1. `1_extract_data.py` - Extract historical data from MT5
2. `2_prepare_features.py` - Create features and labels
3. `3_train_xgboost.py` - Train XGBoost model
4. `4_train_lstm.py` - Train LSTM model
5. `5_train_ensemble.py` - Test ensemble model
6. `6_evaluate_models.py` - Compare all models

### Strategy (`src/strategies/`)
- `ml_strategy.py` - ML-based trading strategy

---

## 🚀 Quick Start - Training Models

### Step 1: Extract Historical Data

```bash
python ml_training/1_extract_data.py
```

This will:
- Connect to your open MT5 terminal
- Extract 365 days of historical data
- Save to `data/training/SYMBOL_TIMEFRAME_365d.csv`

### Step 2: Prepare Features

```bash
python ml_training/2_prepare_features.py
```

This will:
- Load raw OHLCV data
- Create 50+ technical features
- Generate labels (1=price up, 0=price down)
- Save to `data/training/SYMBOL_TIMEFRAME_365d_features.csv`

### Step 3: Train XGBoost

```bash
python ml_training/3_train_xgboost.py
```

This will:
- Train XGBoost classifier
- Show feature importance
- Save model to `data/models/xgboost_model.pkl`

### Step 4: Train LSTM

```bash
python ml_training/4_train_lstm.py
```

This will:
- Create sequences of 60 bars
- Train LSTM neural network
- Save model to `data/models/lstm_model.h5`

### Step 5: Test Ensemble

```bash
python ml_training/5_train_ensemble.py
```

This will:
- Load both models
- Test ensemble voting
- Show model agreement

### Step 6: Evaluate Models

```bash
python ml_training/6_evaluate_models.py
```

This will:
- Compare all models
- Generate performance report
- Save to `data/models/model_comparison.csv`

---

## 🎯 Using ML Strategy

### Option 1: Update Config

Edit `config/default_config.yaml`:

```yaml
strategy:
  type: ml  # Change from 'technical' to 'ml'

ml:
  use_xgboost: true
  use_lstm: true
  use_ensemble: true
  
  xgboost:
    model_path: data/models/xgboost_model.pkl
    threshold: 0.6
  
  lstm:
    model_path: data/models/lstm_model.h5
    sequence_length: 60
    threshold: 0.6
  
  ensemble:
    voting_method: weighted
    weights:
      xgboost: 0.4
      lstm: 0.4
      technical: 0.2
```

### Option 2: Use Dashboard

1. Open dashboard: `python scripts/start_dashboard.py`
2. Go to Configuration tab
3. Change `strategy.type` to `ml`
4. Enable ML models
5. Save configuration
6. Restart bot

---

## 📊 Features Created

The feature engineer creates 50+ features:

### Price Features
- Returns (simple and log)
- Price changes (absolute and percentage)
- High-Low range
- Candlestick body and wicks

### Technical Indicators
- RSI (14, 7)
- MACD (line, signal, histogram)
- EMA (9, 21, 50, 200)
- ADX, +DI, -DI
- ATR
- Bollinger Bands (upper, middle, lower, width, position)
- OBV

### Statistical Features
- Rolling mean, std, min, max (5, 10, 20 periods)
- Volatility (5, 10, 20 periods)
- Z-score (5, 10, 20 periods)

### Time Features
- Hour of day
- Day of week
- Day of month
- Trading session (Asian, European, American)

### Lag Features
- Previous close prices (1, 2, 3, 5, 10 bars)
- Previous returns (1, 2, 3, 5, 10 bars)
- Previous volume (1, 2, 3, 5, 10 bars)

---

## 🧠 Model Details

### XGBoost Model

**Type**: Gradient boosting classifier

**Parameters**:
- max_depth: 6
- learning_rate: 0.1
- n_estimators: 100
- subsample: 0.8
- colsample_bytree: 0.8

**Features**:
- Feature importance ranking
- Fast prediction
- Handles missing values
- Works with tabular data

### LSTM Model

**Type**: Recurrent neural network

**Architecture**:
- Input: Sequences of 60 bars
- LSTM layers: 2 layers (64, 32 units)
- Dropout: 0.2
- Output: Binary classification

**Features**:
- Captures temporal patterns
- Learns from sequences
- Good for time series

### Ensemble Model

**Type**: Voting ensemble

**Methods**:
- Majority voting: Simple vote
- Weighted voting: Based on model weights
- Confidence voting: Based on prediction confidence

**Weights** (default):
- XGBoost: 0.4
- LSTM: 0.4
- Technical: 0.2

---

## 📈 Expected Performance

Based on typical forex ML models:

### Realistic Expectations
- Accuracy: 52-58% (better than random 50%)
- Precision: 50-60%
- Recall: 50-60%
- F1 Score: 50-60%

### Important Notes
- ML models are NOT magic
- 55% accuracy can be profitable with good risk management
- Combine with technical analysis for best results
- Retrain models periodically (monthly recommended)

---

## 🔧 Configuration Options

### XGBoost Config

```yaml
ml:
  xgboost:
    model_path: data/models/xgboost_model.pkl
    threshold: 0.6  # Prediction threshold (0.5-0.7)
    max_depth: 6
    learning_rate: 0.1
    n_estimators: 100
```

### LSTM Config

```yaml
ml:
  lstm:
    model_path: data/models/lstm_model.h5
    sequence_length: 60  # Number of bars in sequence
    threshold: 0.6
    lstm_units: [64, 32]  # Units per layer
    dropout: 0.2
    epochs: 50
    batch_size: 32
```

### Ensemble Config

```yaml
ml:
  ensemble:
    voting_method: weighted  # majority, weighted, confidence
    weights:
      xgboost: 0.4
      lstm: 0.4
      technical: 0.2
```

---

## 🎓 Training Tips

### Data Requirements
- Minimum: 3 months of data
- Recommended: 1 year of data
- More data = better models

### Training Time
- XGBoost: 1-5 minutes
- LSTM: 10-30 minutes (CPU) or 2-5 minutes (GPU)
- Total: ~15-35 minutes

### Retraining Schedule
- Weekly: For fast-changing markets
- Monthly: For stable markets
- After major events: Market regime changes

### Improving Performance
1. Add more features
2. Tune hyperparameters
3. Use more training data
4. Try different timeframes
5. Combine with technical strategy

---

## 🐛 Troubleshooting

### "TensorFlow not installed"

```bash
pip install tensorflow
```

### "XGBoost not installed"

```bash
pip install xgboost scikit-learn
```

### "No training data found"

Run step 1 first:
```bash
python ml_training/1_extract_data.py
```

### "Model not found"

Train models first:
```bash
python ml_training/3_train_xgboost.py
python ml_training/4_train_lstm.py
```

### Low Accuracy

- Get more training data
- Try different features
- Adjust model parameters
- Use ensemble voting

---

## 📝 Next Steps

### Phase 4: Advanced Features (Next Priority)

1. Multi-timeframe analysis
2. Pattern recognition
3. Market regime detection
4. Volatility-adaptive sizing

### Phase 6: Production Features

1. Backtesting framework
2. Performance analytics
3. Notifications (Telegram, Email)
4. Database integration

---

## 🎉 Summary

Phase 3 is complete! You now have:

✅ Full ML pipeline (extract → prepare → train → evaluate)
✅ 3 model types (XGBoost, LSTM, Ensemble)
✅ 50+ engineered features
✅ ML strategy for live trading
✅ Complete training scripts
✅ Model comparison tools

The bot can now use machine learning to predict price movements and generate trading signals!

---

## 📚 Files Reference

### Core ML Files
- `src/ml/features/feature_engineer.py` - Feature creation
- `src/ml/models/xgboost_model.py` - XGBoost model
- `src/ml/models/lstm_model.py` - LSTM model
- `src/ml/models/ensemble_model.py` - Ensemble voting
- `src/ml/models/model_trainer.py` - Training interface
- `src/strategies/ml_strategy.py` - ML trading strategy

### Training Scripts
- `ml_training/1_extract_data.py` - Data extraction
- `ml_training/2_prepare_features.py` - Feature preparation
- `ml_training/3_train_xgboost.py` - XGBoost training
- `ml_training/4_train_lstm.py` - LSTM training
- `ml_training/5_train_ensemble.py` - Ensemble testing
- `ml_training/6_evaluate_models.py` - Model evaluation

### Configuration
- `config/default_config.yaml` - ML settings

---

**GEM Trading V2 - Phase 3 Complete** 🚀
