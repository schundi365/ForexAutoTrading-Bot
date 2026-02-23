# 🚀 GEM Trading V2 - Quick Reference Card

**Status**: Production Ready ✅  
**Version**: 2.0 with Phase 4 & 6

---

## ⚡ Quick Start (3 Steps)

```bash
# 1. Configure MT5 (edit .env file)
MT5_LOGIN=your_login
MT5_PASSWORD=your_password
MT5_SERVER=your_server

# 2. Start Dashboard
python scripts/start_dashboard.py

# 3. Open Browser
http://localhost:5000
```

**Then**: Configure → Start Bot → Monitor

---

## 📊 Dashboard Tabs

| Tab | Purpose | Key Actions |
|-----|---------|-------------|
| **Status** | Monitor bot | View positions, signals, metrics |
| **Configuration** | Adjust settings | 58 fields, save, restart |
| **Control** | Start/stop bot | Start, stop, restart |

---

## ⚙️ Key Settings

### Basic
```yaml
Bot Mode: Realtime / Standard
Strategy: Technical / ML / Ensemble
Timeframe: M1 / M5 / M15 / M30 / H1
Risk: 0.5-2% per trade
Max Positions: 3-7
```

### Phase 4 (Advanced)
```yaml
Multi-Timeframe: ✅ Enabled
Pattern Recognition: ✅ Enabled
Market Regime: ✅ Enabled
Volatility Sizing: ✅ Enabled
```

### Phase 6 (Production)
```yaml
Database: ✅ Enabled
Telegram: ❌ Needs credentials
Email: ❌ Needs credentials
```

---

## 🎯 Recommended Presets

### Conservative
- Risk: 0.5%
- Positions: 3
- Strategy: Technical
- Symbols: XAUUSD

### Balanced ⭐
- Risk: 1.0%
- Positions: 5
- Strategy: ML
- Symbols: XAUUSD, XAGUSD

### Aggressive
- Risk: 2.0%
- Positions: 7
- Strategy: Ensemble
- Symbols: All 7

---

## 🤖 ML Training (Optional)

### XGBoost Only (Recommended)
```bash
python ml_training/1_extract_data.py      # 5 min
python ml_training/2_prepare_features.py  # 2 min
python ml_training/3_train_xgboost.py     # 3 min
```

### Full ML (Advanced)
```bash
pip install tensorflow                    # First time only
python ml_training/4_train_lstm.py        # 20 min
python ml_training/5_train_ensemble.py    # 5 min
```

---

## 🔔 Enable Notifications

### Telegram
1. Create bot: @BotFather
2. Get chat ID: @userinfobot
3. Configure in dashboard
4. Test: `python scripts/test_notifications.py`

### Email
1. Gmail: Enable 2FA, get app password
2. Configure in dashboard
3. Test: `python scripts/test_notifications.py`

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `.env` | MT5 credentials |
| `config/default_config.yaml` | Main config |
| `data/trading.db` | Trade database |
| `data/models/*.pkl` | ML models |

---

## 🐛 Troubleshooting

### Bot Won't Start
```bash
# Check MT5 running
# Check .env file
# Check console errors
# Restart dashboard
```

### No Signals
```bash
# Check market hours
# Check symbols available
# Try different timeframe
# Reduce Phase 4 thresholds
```

### ML Training Error
```bash
# XGBoost: Should work
# LSTM: Install tensorflow
# Or skip LSTM, use XGBoost only
```

### WebSocket Cancellation Error
```bash
# This is normal when closing/refreshing dashboard
# Fixed in dashboard/app.py
# No action needed - just cosmetic
```

---

## 📈 Performance Expectations

| Strategy | Win Rate | Profit Factor | Drawdown |
|----------|----------|---------------|----------|
| Technical | ~45% | 1.5-2.0 | 5-15% |
| ML | ~50% | 1.8-2.3 | 5-12% |
| Ensemble | ~55% | 2.0-2.5 | 5-10% |

**Note**: Results vary. No guarantees.

---

## 🔧 Common Commands

```bash
# Start dashboard
python scripts/start_dashboard.py

# Test Phase 4 & 6
python scripts/test_phase4_phase6.py

# Test notifications
python scripts/test_notifications.py

# Train XGBoost
python ml_training/3_train_xgboost.py

# Evaluate models
python ml_training/6_evaluate_models.py
```

---

## 📚 Documentation Quick Links

### Essential
- `WHATS_NEXT.md` - Your action plan
- `CURRENT_SYSTEM_STATUS.md` - System overview
- `QUICK_START.md` - Basic setup

### Configuration
- `DASHBOARD_CONFIGURATION_GUIDE.md` - All settings
- `DASHBOARD_CONFIG_QUICK_REF.md` - Quick ref

### Features
- `PHASE4_PHASE6_INTEGRATION_COMPLETE.md` - Advanced
- `ML_DEPENDENCIES.md` - ML options

### Fixes
- `FIX_ML_TRAINING_DTYPE_ERROR.md` - Training fixes
- `FIX_ABSTRACT_METHOD_ERROR.md` - Strategy fixes

---

## ✅ Pre-Flight Checklist

Before starting:
- [ ] MT5 installed and running
- [ ] `.env` file configured
- [ ] Dashboard accessible
- [ ] Settings reviewed
- [ ] Demo account ready

---

## 🎯 Success Path

**Week 1**: Test on demo
- Configure settings
- Start bot
- Monitor daily
- Check for errors

**Week 2-4**: Evaluate
- Review performance
- Adjust settings
- Enable notifications
- Consider ML

**Month 2+**: Optimize
- Fine-tune settings
- Add more symbols
- Scale position sizes
- Go live (when ready)

---

## 💡 Pro Tips

1. **Start small** - Demo account, 1 symbol, low risk
2. **Monitor closely** - Check daily for first month
3. **Be patient** - Don't expect instant profits
4. **Use Phase 4** - Advanced features help a lot
5. **Enable notifications** - Stay informed
6. **Backup database** - Export trades regularly
7. **Retrain models** - Monthly for ML strategies
8. **Test changes** - Always test on demo first

---

## 🚨 Important Warnings

⚠️ **Risk Warning**
- Trading involves risk
- Test on demo first
- Never risk more than you can afford to lose
- Past performance ≠ future results

⚠️ **System Requirements**
- Stable internet connection
- MT5 running continuously
- Sufficient account balance
- Monitor regularly

⚠️ **Configuration**
- Restart bot after config changes
- Verify settings before going live
- Keep credentials secure
- Backup important data

---

## 📞 Need Help?

### Check These First
1. Console output
2. Dashboard status tab
3. MT5 terminal
4. Documentation files

### Common Solutions
- **Connection issues**: Check MT5 credentials
- **No signals**: Check market hours
- **Trades not executing**: Check account balance
- **Performance issues**: Adjust Phase 4 settings

---

## 🎉 You're Ready!

**System Status**: ✅ Production Ready

**Your Next Step**: 
```bash
python scripts/start_dashboard.py
```

**Then**: Configure → Start → Monitor → Profit! 📈

---

**GEM Trading V2 - Quick Reference** 🚀

Keep this handy for quick access to key information!

