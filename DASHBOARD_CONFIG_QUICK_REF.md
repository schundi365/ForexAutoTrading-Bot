# 📋 Dashboard Configuration - Quick Reference

## Access

```
URL: http://localhost:5000
Tab: Configuration
```

---

## Configuration Sections (58 Fields Total)

### 1. Symbol Selection (7 fields)
- ☑️ XAUUSD, XAGUSD, EURUSD, GBPUSD, USDJPY, BTCUSD, ETHUSD
- 🎯 Auto-Optimize button

### 2. Basic Settings (5 fields)
- Bot Mode: `realtime` | `standard`
- Strategy: `technical` | `ml` | `ensemble`
- Timeframe: `M1` | `M5` | `M15` | `M30` | `H1`
- Max Positions: `5`
- Update Interval: `60` seconds

### 3. Risk Management (4 fields)
- Risk per Trade: `1.0%`
- Max Daily Loss: `5.0%`
- Max Drawdown: `10.0%`
- Min R:R Ratio: `1.5`

### 4. Multi-Timeframe (8 fields)
- ☑️ Enable
- Timeframes: ☑️ M1 ☑️ M5 ☑️ M15 ☑️ M30 ☑️ H1 ☑️ H4
- Min Agreement: `0.6`

### 5. Pattern Recognition (3 fields)
- ☑️ Enable
- ☑️ Candlestick Patterns
- ☑️ Support/Resistance

### 6. Market Regime (4 fields)
- ☑️ Enable
- ☑️ Avoid Ranging
- ☑️ Avoid Extreme Volatility
- Min Trend Strength: `20`

### 7. Volatility Sizing (5 fields)
- ☑️ Enable
- Low Vol: `1.2x`
- Normal Vol: `1.0x`
- High Vol: `0.7x`
- Extreme Vol: `0.5x`

### 8. Technical Indicators (9 fields)
- RSI: Period `14`, OB `70`, OS `30`
- MACD: Fast `12`, Slow `26`, Signal `9`
- ATR: Period `14`
- ADX: Period `14`, Threshold `25`

### 9. Database (4 fields)
- ☑️ Enable
- Path: `data/trading.db`
- ☑️ Save Trades
- ☑️ Save Signals

### 10. Telegram (3 fields)
- ☑️ Enable
- Bot Token: `[from @BotFather]`
- Chat ID: `[from @userinfobot]`

### 11. Email (6 fields)
- ☑️ Enable
- Server: `smtp.gmail.com`
- Port: `587`
- Username: `[your email]`
- Password: `[app password]`
- To: `[your email]`

---

## Quick Actions

### Save Configuration
```
Click: 💾 Save All Configuration
```

### Restart Bot
```bash
python scripts/stop_bot.py
python scripts/start_realtime_bot.py
```

---

## Restart Required For

- ✅ Bot Mode changes
- ✅ Strategy Type changes
- ✅ Phase 4 enable/disable
- ✅ Phase 6 enable/disable

## No Restart Required For

- ✅ Symbol selection
- ✅ Timeframe
- ✅ Risk percentages
- ✅ Indicator parameters
- ✅ Notification credentials

---

## Recommended Settings

### Conservative
```
Risk: 0.5%
Max Daily Loss: 3%
MTF: M15, M30, H1
Agreement: 0.8
Trend Strength: 30
```

### Balanced (Recommended)
```
Risk: 1.0%
Max Daily Loss: 5%
MTF: M5, M15, M30
Agreement: 0.6
Trend Strength: 20
```

### Aggressive
```
Risk: 2.0%
Max Daily Loss: 8%
MTF: M1, M5, M15
Agreement: 0.5
Trend Strength: 15
```

---

## Common Tasks

### Enable All Phase 4 Features
1. ☑️ Multi-Timeframe Analysis
2. ☑️ Pattern Recognition
3. ☑️ Market Regime Detection
4. ☑️ Volatility-Adaptive Sizing
5. Save & Restart

### Setup Telegram Alerts
1. Create bot with @BotFather
2. Get chat ID from @userinfobot
3. ☑️ Enable Telegram
4. Enter token & chat ID
5. Save & Restart

### Change Trading Symbols
1. Check desired symbols
2. Click Auto-Optimize
3. Review recommendations
4. Apply settings
5. Save (no restart needed)

---

## Troubleshooting

### Settings Not Saving
- Check file permissions
- Verify config file writable
- Check dashboard logs

### Bot Not Using New Settings
- Restart bot
- Verify config file updated
- Check bot logs

### Notifications Not Working
- Verify credentials correct
- Test with test script
- Check bot logs

---

## Documentation

- **Full Guide:** `DASHBOARD_CONFIGURATION_GUIDE.md`
- **Summary:** `DASHBOARD_CONFIG_COMPLETE.md`
- **Enhancement:** `DASHBOARD_ENHANCEMENT_SUMMARY.md`

---

**Quick Reference - GEM Trading V2** 📋
