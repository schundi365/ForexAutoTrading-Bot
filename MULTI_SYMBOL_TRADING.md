# 🎯 Multi-Symbol Trading with Auto-Optimization

## Overview

GEM Trading V2 now supports trading multiple symbols simultaneously with intelligent auto-optimization! The system automatically configures optimal settings based on the symbols you select.

---

## Features

### 1. Multi-Symbol Support

Trade multiple symbols at once:
- **Metals**: XAUUSD (Gold), XAGUSD (Silver)
- **Forex Majors**: EURUSD, GBPUSD, USDJPY
- **Crypto**: BTCUSD, ETHUSD
- **Custom**: Any symbol your broker supports

### 2. Auto-Optimization

The system automatically optimizes:
- ✅ Timeframe (M1, M5, M15, M30, H1)
- ✅ Risk percentage (0.5% - 1.0%)
- ✅ Strategy type (Technical, ML, Ensemble)
- ✅ Bot mode (Real-time vs Standard)
- ✅ Spread limits per symbol
- ✅ Tick interval settings

### 3. Symbol-Specific Defaults

Each symbol has optimized defaults:

| Symbol | Category | Timeframe | Risk % | Strategy | Bot Mode |
|--------|----------|-----------|--------|----------|----------|
| XAUUSD | Metal | M5 | 1.0 | Ensemble | Real-time |
| XAGUSD | Metal | M5 | 1.0 | Ensemble | Real-time |
| EURUSD | Forex | M15 | 1.0 | Technical | Real-time |
| GBPUSD | Forex | M15 | 1.0 | Technical | Real-time |
| USDJPY | Forex | M15 | 1.0 | Technical | Real-time |
| BTCUSD | Crypto | M5 | 0.5 | Ensemble | Real-time |
| ETHUSD | Crypto | M5 | 0.5 | Ensemble | Real-time |

---

## How to Use

### Method 1: Dashboard (Recommended)

1. **Open Dashboard**
   ```bash
   python scripts/start_dashboard.py
   ```
   Open http://localhost:5000

2. **Go to Configuration Tab**

3. **Select Symbols**
   - Check the boxes for symbols you want to trade
   - You can select multiple symbols

4. **Click "Auto-Optimize Settings"**
   - System analyzes your selected symbols
   - Shows recommended settings
   - Displays optimization results

5. **Review Recommendations**
   - Timeframe: Best for all selected symbols
   - Risk %: Most conservative across symbols
   - Strategy: Best overall strategy
   - Bot Mode: Recommended mode

6. **Click "Apply These Settings"**
   - Settings are saved to config
   - Ready to trade!

7. **Restart Bot**
   - Click "Restart" button
   - Bot starts with optimized settings

### Method 2: Manual Configuration

Edit `config/default_config.yaml`:

```yaml
trading:
  symbols:
    - XAUUSD
    - XAGUSD
    - EURUSD
  timeframe: M5
  bot_mode: realtime

strategy:
  type: ensemble

risk:
  risk_percentage: 1.0
```

---

## Optimization Logic

### How Auto-Optimization Works

1. **Analyze Each Symbol**
   - Detect symbol category (metal, forex, crypto)
   - Load symbol-specific defaults
   - Check volatility characteristics

2. **Find Best Overall Settings**
   - **Timeframe**: Most common across symbols
   - **Risk %**: Lowest (most conservative)
   - **Strategy**: Ensemble if any symbol benefits from it
   - **Bot Mode**: Real-time for best results

3. **Apply Conservative Approach**
   - Uses safest settings across all symbols
   - Prevents over-risking on volatile symbols
   - Ensures compatibility

### Example Optimizations

#### Example 1: Gold + Silver
```
Selected: XAUUSD, XAGUSD
Recommended:
  - Timeframe: M5 (both are metals, fast-moving)
  - Risk: 1.0% (both have same risk profile)
  - Strategy: Ensemble (ML + Technical for metals)
  - Bot Mode: Real-time (tick-based for scalping)
```

#### Example 2: Mixed (Gold + Forex)
```
Selected: XAUUSD, EURUSD, GBPUSD
Recommended:
  - Timeframe: M15 (compromise between M5 and M15)
  - Risk: 1.0% (all have 1.0%)
  - Strategy: Ensemble (best for mixed)
  - Bot Mode: Real-time (best for all)
```

#### Example 3: Crypto Only
```
Selected: BTCUSD, ETHUSD
Recommended:
  - Timeframe: M5 (crypto is fast-moving)
  - Risk: 0.5% (crypto is high volatility)
  - Strategy: Ensemble (ML helps with crypto)
  - Bot Mode: Real-time (essential for crypto)
```

---

## Symbol Categories

### Metals (High Volatility)
- **Symbols**: XAUUSD, XAGUSD
- **Characteristics**: Fast-moving, high volatility
- **Best Timeframe**: M5
- **Best Strategy**: Ensemble
- **Risk**: 1.0%

### Forex Majors (Medium Volatility)
- **Symbols**: EURUSD, GBPUSD, USDJPY
- **Characteristics**: Stable, predictable
- **Best Timeframe**: M15
- **Best Strategy**: Technical
- **Risk**: 1.0%

### Crypto (Very High Volatility)
- **Symbols**: BTCUSD, ETHUSD
- **Characteristics**: Extremely volatile
- **Best Timeframe**: M5
- **Best Strategy**: Ensemble
- **Risk**: 0.5% (lower due to volatility)

---

## Training ML Models for Multiple Symbols

### Extract Data for All Symbols

The training script automatically extracts data for all configured symbols:

```bash
python ml_training/1_extract_data.py
```

This will:
- Read symbols from config
- Extract 365 days of data for each
- Save to `data/training/SYMBOL_TIMEFRAME_365d.csv`

### Train Models Per Symbol

```bash
# Prepare features for all symbols
python ml_training/2_prepare_features.py

# Train XGBoost (works on all symbol data)
python ml_training/3_train_xgboost.py

# Train LSTM (works on all symbol data)
python ml_training/4_train_lstm.py
```

The models learn patterns from all symbols, making them more robust!

---

## Configuration File Structure

```yaml
trading:
  symbols:
    - XAUUSD
    - XAGUSD
    - EURUSD
  timeframe: M5
  bot_mode: realtime

filters:
  spread:
    enabled: true
    max_spread:
      XAUUSD: 30
      XAGUSD: 5
      EURUSD: 2
```

Symbol-specific spread limits are automatically set during optimization.

---

## API Endpoints

### Get Available Symbols
```
GET /api/symbols/available
```

Returns list of pre-configured symbols with their settings.

### Optimize for Symbols
```
POST /api/symbols/optimize
Body: ["XAUUSD", "EURUSD"]
```

Returns recommended settings for selected symbols.

### Apply Optimization
```
POST /api/symbols/apply
Body: ["XAUUSD", "EURUSD"]
```

Applies optimized settings and saves to config.

---

## Best Practices

### 1. Start with Similar Symbols
- Trade metals together (XAUUSD + XAGUSD)
- Trade forex majors together (EURUSD + GBPUSD)
- Don't mix very different categories initially

### 2. Use Auto-Optimization
- Always run optimization when changing symbols
- Review recommendations before applying
- Restart bot after applying

### 3. Monitor Performance
- Watch each symbol's performance
- Remove underperforming symbols
- Adjust risk per symbol if needed

### 4. Train ML Models
- Extract data for all symbols
- Retrain models monthly
- More symbols = better ML models

---

## Troubleshooting

### "No data for symbol X"
- Check if symbol is available on your broker
- Verify MT5 is logged in
- Try a different symbol

### "Optimization failed"
- Select at least one symbol
- Check internet connection
- Restart dashboard

### "Bot not trading symbol X"
- Verify symbol is in config
- Check spread limits
- Review logs for errors

---

## Examples

### Scalping Setup (Metals)
```yaml
symbols: [XAUUSD, XAGUSD]
timeframe: M5
bot_mode: realtime
strategy: ensemble
risk: 1.0%
```

### Day Trading Setup (Forex)
```yaml
symbols: [EURUSD, GBPUSD, USDJPY]
timeframe: M15
bot_mode: realtime
strategy: technical
risk: 1.0%
```

### Diversified Setup (Mixed)
```yaml
symbols: [XAUUSD, EURUSD, BTCUSD]
timeframe: M5
bot_mode: realtime
strategy: ensemble
risk: 0.8%  # Conservative for mixed
```

---

## Summary

✅ Trade multiple symbols simultaneously
✅ Auto-optimization for best settings
✅ Symbol-specific defaults
✅ Dashboard UI for easy management
✅ ML training for all symbols
✅ Conservative risk management

**Now you can trade multiple symbols with optimized settings!** 🎯

---

**GEM Trading V2 - Multi-Symbol Trading** 🚀
