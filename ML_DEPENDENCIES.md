# 📦 ML Dependencies Guide

## Overview

The GEM Trading V2 bot supports multiple ML strategies, each with different dependencies. You can choose which models to use based on your needs.

---

## Dependency Levels

### Level 1: Core Trading (No ML)

**What's Included:**
- Technical strategy (20+ indicators)
- All Phase 4 features
- All Phase 6 features
- Dashboard

**Dependencies:**
```bash
pip install MetaTrader5 pandas numpy pyyaml fastapi uvicorn websockets psutil
```

**Use Case:** Trade with technical indicators only (no ML needed)

---

### Level 2: XGBoost ML (Lightweight)

**What's Included:**
- Everything from Level 1
- XGBoost ML model
- Feature engineering

**Additional Dependencies:**
```bash
pip install xgboost scikit-learn
```

**Use Case:** ML trading with fast, lightweight model

**Model Size:** ~10MB
**Training Time:** ~1-5 minutes
**Prediction Speed:** Very fast (~1ms)

---

### Level 3: LSTM ML (Deep Learning)

**What's Included:**
- Everything from Level 2
- LSTM neural network model
- Sequence-based predictions

**Additional Dependencies:**
```bash
pip install tensorflow scikit-learn
```

**Use Case:** Advanced ML with deep learning

**Model Size:** ~50-100MB
**Training Time:** ~10-30 minutes
**Prediction Speed:** Fast (~10ms)

**Note:** TensorFlow is large (~500MB) and requires more resources

---

### Level 4: Full Ensemble (All Models)

**What's Included:**
- Everything from Level 3
- Ensemble model (XGBoost + LSTM + Technical)
- Best accuracy

**Dependencies:**
```bash
pip install xgboost tensorflow scikit-learn
```

**Use Case:** Maximum accuracy with all models combined

---

## Installation Options

### Option 1: Technical Only (Recommended for Beginners)

```bash
# Install core dependencies
pip install -r requirements.txt

# Configure bot to use technical strategy
# In config/default_config.yaml:
strategy:
  type: technical
```

**Pros:**
- ✅ Fast installation
- ✅ Small footprint
- ✅ No ML training needed
- ✅ Works immediately

**Cons:**
- ❌ No ML predictions

---

### Option 2: XGBoost Only (Recommended for Most Users)

```bash
# Install core + XGBoost
pip install -r requirements.txt
pip install xgboost scikit-learn

# Train XGBoost model
python ml_training/1_extract_data.py
python ml_training/2_prepare_features.py
python ml_training/3_train_xgboost.py

# Configure bot
# In config/default_config.yaml:
strategy:
  type: ml
ml:
  use_xgboost: true
  use_lstm: false
```

**Pros:**
- ✅ ML predictions
- ✅ Fast training
- ✅ Fast predictions
- ✅ Small model size

**Cons:**
- ❌ Requires training data
- ❌ Need to retrain periodically

---

### Option 3: Full ML (Advanced Users)

```bash
# Install all ML dependencies
pip install -r requirements.txt
pip install xgboost tensorflow scikit-learn

# Train all models
python ml_training/1_extract_data.py
python ml_training/2_prepare_features.py
python ml_training/3_train_xgboost.py
python ml_training/4_train_lstm.py
python ml_training/5_train_ensemble.py

# Configure bot
# In config/default_config.yaml:
strategy:
  type: ensemble
ml:
  use_xgboost: true
  use_lstm: true
  use_ensemble: true
```

**Pros:**
- ✅ Best accuracy
- ✅ Multiple models
- ✅ Ensemble voting

**Cons:**
- ❌ Large installation (~500MB)
- ❌ Longer training time
- ❌ More resources needed

---

## Current Error Solution

### Error Message
```
ImportError: TensorFlow not installed. Run: pip install tensorflow
```

### Solution Options

#### Option A: Install TensorFlow (Use LSTM)

```bash
pip install tensorflow
```

Then continue with LSTM training:
```bash
python ml_training/4_train_lstm.py
```

#### Option B: Skip LSTM (Use XGBoost Only)

Don't install TensorFlow. Just use XGBoost:

```bash
# Train XGBoost only
python ml_training/3_train_xgboost.py

# Configure to use XGBoost only
# In config/default_config.yaml:
ml:
  use_xgboost: true
  use_lstm: false
  use_ensemble: false
```

#### Option C: Use Technical Strategy Only

Skip all ML training:

```bash
# Configure to use technical strategy
# In config/default_config.yaml:
strategy:
  type: technical
```

---

## Recommended Approach

### For Most Users

1. **Start with Technical Strategy**
   - No ML dependencies needed
   - Works immediately
   - Good performance

2. **Add XGBoost Later** (Optional)
   - Install: `pip install xgboost scikit-learn`
   - Train model
   - Switch to ML strategy

3. **Add LSTM If Needed** (Optional)
   - Install: `pip install tensorflow`
   - Train LSTM model
   - Switch to ensemble strategy

---

## Training Scripts by Dependency

| Script | Requires | Optional |
|--------|----------|----------|
| 1_extract_data.py | Core only | - |
| 2_prepare_features.py | Core + scikit-learn | - |
| 3_train_xgboost.py | Core + XGBoost | - |
| 4_train_lstm.py | Core + TensorFlow | ✅ |
| 5_train_ensemble.py | XGBoost + TensorFlow | ✅ |
| 6_evaluate_models.py | Depends on models | - |

---

## Configuration Examples

### Technical Only
```yaml
strategy:
  type: technical
```

### XGBoost Only
```yaml
strategy:
  type: ml
ml:
  use_xgboost: true
  use_lstm: false
  use_ensemble: false
```

### LSTM Only
```yaml
strategy:
  type: ml
ml:
  use_xgboost: false
  use_lstm: true
  use_ensemble: false
```

### Ensemble (All Models)
```yaml
strategy:
  type: ensemble
ml:
  use_xgboost: true
  use_lstm: true
  use_ensemble: true
```

---

## Performance Comparison

| Strategy | Training Time | Prediction Speed | Accuracy | Resources |
|----------|--------------|------------------|----------|-----------|
| Technical | None | Instant | Good | Low |
| XGBoost | 1-5 min | Very Fast | Better | Low |
| LSTM | 10-30 min | Fast | Better | Medium |
| Ensemble | 15-35 min | Fast | Best | Medium |

---

## Installation Size

| Component | Size | Required |
|-----------|------|----------|
| Core | ~50MB | ✅ Yes |
| XGBoost | ~10MB | ❌ Optional |
| TensorFlow | ~500MB | ❌ Optional |
| scikit-learn | ~30MB | ❌ Optional |

---

## Quick Decision Guide

### Choose Technical If:
- ✅ You want to start trading immediately
- ✅ You don't want to train models
- ✅ You have limited disk space
- ✅ You prefer simplicity

### Choose XGBoost If:
- ✅ You want ML predictions
- ✅ You want fast training
- ✅ You have limited resources
- ✅ You want good accuracy

### Choose LSTM If:
- ✅ You want deep learning
- ✅ You have more resources
- ✅ You want sequence modeling
- ✅ You can wait for training

### Choose Ensemble If:
- ✅ You want best accuracy
- ✅ You have all resources
- ✅ You can train all models
- ✅ You want maximum performance

---

## Summary

### Current Situation

You're trying to train LSTM but TensorFlow is not installed.

### Your Options

1. **Install TensorFlow** - `pip install tensorflow` (then train LSTM)
2. **Skip LSTM** - Use XGBoost only (already works)
3. **Skip ML** - Use technical strategy only (no training needed)

### Recommendation

**For now:** Skip LSTM and use XGBoost only
- Faster to get started
- Smaller installation
- Still get ML predictions
- Can add LSTM later if needed

**Command:**
```bash
# Just train XGBoost (no TensorFlow needed)
python ml_training/3_train_xgboost.py

# Configure to use XGBoost only
# Edit config/default_config.yaml:
ml:
  use_xgboost: true
  use_lstm: false
```

---

**GEM Trading V2 - ML Dependencies Guide** 📦

Choose the right ML level for your needs!
