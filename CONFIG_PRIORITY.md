# ⚙️ GEM Trading V2 - Configuration Priority & Validation

## Configuration Priority System

All configuration values follow this priority order:

1. **Dashboard Web UI** (Highest) - Saved to `config/default_config.yaml`
2. **Config File** - `config/default_config.yaml`
3. **Environment Variables** - `.env` file
4. **Code Defaults** (Lowest) - Fallback only if not in config

---

## How It Works

### ✅ Correct Flow

```
Dashboard Change → config/default_config.yaml → Bot Reads Config → Uses New Values
```

### ❌ Wrong Flow (Hardcoded)

```
Dashboard Change → config/default_config.yaml → Bot Ignores → Uses Hardcoded Values
```

---

## Configuration Loading

### All Components Load from Config

**Trading Bot:**
```python
# ✅ CORRECT - Loads from config
self.symbols = self.config.get('trading.symbols', ['XAUUSD'])
self.timeframe = self.config.get('trading.timeframe', 'M30')
self.max_positions = self.config.get('trading.max_positions', 5)

# ❌ WRONG - Hardcoded
self.symbols = ['XAUUSD', 'XAGUSD']  # Never do this!
```

**Risk Manager:**
```python
# ✅ CORRECT
self.risk_percentage = config.get('risk.risk_percentage', 1.0)
self.max_daily_loss = config.get('risk.max_daily_loss', 5.0)

# ❌ WRONG
self.risk_percentage = 1.0  # Hardcoded!
```

**Strategy:**
```python
# ✅ CORRECT
self.rsi_period = config.get('indicators.rsi.period', 14)

# ❌ WRONG
self.rsi_period = 14  # Hardcoded!
```

---

## Dashboard Configuration Flow

### 1. User Changes Config in Dashboard

```javascript
// User edits values in web UI
symbols: "XAUUSD,XAGUSD"
timeframe: "M5"
risk_percentage: 2.0
```

### 2. Dashboard Saves to File

```python
# dashboard/app.py
@app.post("/api/config")
async def update_config(update: ConfigUpdate):
    # Deep merge into existing config
    deep_merge(config.config, update.config)
    
    # Save to config/default_config.yaml
    config.save()
    
    return {"status": "success"}
```

### 3. Bot Reads Updated Config

```python
# On restart, bot loads fresh config
config = ConfigLoader("config/default_config.yaml")

# All components use config values
self.symbols = config.get('trading.symbols')  # Gets new values!
```

---

## Ensuring Config Overrides Hardcoded Values

### Audit Checklist

✅ **Trading Bot** (`src/core/trading_bot.py`)
- [x] Symbols from config
- [x] Timeframe from config
- [x] Max positions from config
- [x] Update interval from config

✅ **Order Manager** (`src/core/order_manager.py`)
- [x] Magic number from config
- [x] Slippage from config
- [x] Max retries from config
- [x] Retry delay from config

✅ **Position Manager** (`src/core/position_manager.py`)
- [x] Trailing stop from config
- [x] Trailing stop pips from config

✅ **Risk Manager** (`src/core/risk_manager.py`)
- [x] Risk percentage from config
- [x] Max daily loss from config
- [x] Max drawdown from config
- [x] Min risk/reward from config

✅ **Technical Strategy** (`src/strategies/technical_strategy.py`)
- [x] RSI period from config
- [x] MACD settings from config
- [x] EMA periods from config
- [x] ATR period from config
- [x] ADX settings from config

---

## Configuration Validation

### Required Fields

```yaml
# config/default_config.yaml

# REQUIRED - Trading settings
trading:
  symbols: [XAUUSD, XAGUSD]  # Must have at least one
  timeframe: M30              # Must be valid MT5 timeframe
  max_positions: 5            # Must be > 0

# REQUIRED - Risk settings
risk:
  risk_percentage: 1.0        # Must be 0.1-10.0
  max_daily_loss: 5.0         # Must be 1.0-20.0
  max_drawdown: 10.0          # Must be 1.0-50.0
  min_risk_reward: 1.5        # Must be > 1.0

# REQUIRED - Data settings
data:
  update_interval: 60         # Must be > 0
  historical_bars: 500        # Must be >= 100
```

### Validation Rules

```python
def validate_config(config: dict) -> bool:
    """Validate configuration"""
    
    # Trading validation
    assert len(config['trading']['symbols']) > 0, "Must have symbols"
    assert config['trading']['max_positions'] > 0, "Max positions must be > 0"
    
    # Risk validation
    assert 0.1 <= config['risk']['risk_percentage'] <= 10.0, "Risk must be 0.1-10%"
    assert 1.0 <= config['risk']['max_daily_loss'] <= 20.0, "Daily loss must be 1-20%"
    assert config['risk']['min_risk_reward'] >= 1.0, "R:R must be >= 1.0"
    
    # Data validation
    assert config['data']['update_interval'] > 0, "Update interval must be > 0"
    assert config['data']['historical_bars'] >= 100, "Need >= 100 bars"
    
    return True
```

---

## Testing Configuration Changes

### Test 1: Change Risk Percentage

```bash
# 1. Open dashboard: http://localhost:5000
# 2. Go to Configuration tab
# 3. Change "Risk Percentage" from 1.0 to 2.0
# 4. Click "Save Configuration"
# 5. Restart bot
# 6. Check logs for: "Risk Manager initialized - Risk: 2.0%"
```

### Test 2: Change Symbols

```bash
# 1. Dashboard → Configuration
# 2. Change symbols from "XAUUSD,XAGUSD" to "XAUUSD"
# 3. Save
# 4. Restart bot
# 5. Check logs for: "Trading symbols: XAUUSD"
```

### Test 3: Change Timeframe

```bash
# 1. Dashboard → Configuration
# 2. Change timeframe from M30 to M5
# 3. Save
# 4. Restart bot
# 5. Check logs for: "Timeframe: M5"
```

---

## Restart Required

**Important**: After changing configuration in dashboard, you must restart the bot for changes to take effect.

### Why Restart?

1. Bot loads config on startup
2. Components initialize with config values
3. Changing config file doesn't affect running bot
4. Restart reads fresh config

### How to Restart

**From Dashboard:**
```
Click "Restart" button in Bot Status card
```

**From Command Line:**
```bash
python scripts/stop_bot.py
python scripts/run_background.py
```

---

## Live Config Reload (Future Enhancement)

To avoid restarts, implement live reload:

```python
# In trading_bot.py
def reload_config(self):
    """Reload configuration without restart"""
    self.config = ConfigLoader()
    
    # Reload all components
    self.risk_manager.reload_config(self.config)
    self.strategy.reload_config(self.config.config)
    
    self.logger.info("Configuration reloaded")

# In dashboard/app.py
@app.post("/api/config/reload")
async def reload_config():
    """Trigger bot to reload config"""
    # Send signal to bot process
    # Bot calls reload_config()
    pass
```

---

## Configuration Backup

### Auto-Backup

```python
# Before saving, backup current config
import shutil
from datetime import datetime

backup_file = f"config/backups/config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
shutil.copy("config/default_config.yaml", backup_file)

# Then save new config
config.save()
```

### Restore Backup

```bash
# List backups
ls config/backups/

# Restore specific backup
cp config/backups/config_20260222_103045.yaml config/default_config.yaml

# Restart bot
python scripts/stop_bot.py
python scripts/run_background.py
```

---

## Summary

✅ **All configuration comes from `config/default_config.yaml`**

✅ **Dashboard saves to `config/default_config.yaml`**

✅ **No hardcoded values in components**

✅ **Restart bot after config changes**

✅ **Config priority: Dashboard > File > Env > Defaults**

---

## Quick Reference

| Component | Config Source | Restart Required |
|-----------|--------------|------------------|
| Trading symbols | `trading.symbols` | Yes |
| Timeframe | `trading.timeframe` | Yes |
| Risk % | `risk.risk_percentage` | Yes |
| Max positions | `trading.max_positions` | Yes |
| Indicators | `indicators.*` | Yes |
| Update interval | `data.update_interval` | Yes |

**All changes require bot restart to take effect!**

---

*GEM Trading V2 - Configuration Management*
