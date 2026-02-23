# GEM Trading V2 - Deployment Guide

## 🚀 Deployment Options

### Option 1: Background Process (Recommended for Windows)
Run bot as background process while you continue development.

### Option 2: Docker (For supporting services only)
MT5 requires Windows, so Docker is used for Redis/Dashboard only.

### Option 3: Windows Service (Advanced)
Run bot as Windows service for production.

---

## 📦 Option 1: Background Process (RECOMMENDED)

### Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install psutil  # For process management

# 2. Configure MT5 credentials
copy .env.example .env
# Edit .env with your credentials

# 3. Start bot in background
python scripts/run_background.py

# 4. Check status
python scripts/check_status.py

# 5. View logs
Get-Content logs/trading.log -Wait -Tail 20

# 6. Stop bot
python scripts/stop_bot.py
```

### Commands

```bash
# Start bot
python scripts/run_background.py

# Stop bot
python scripts/stop_bot.py

# Check status
python scripts/check_status.py

# View logs (live)
tail -f logs/trading.log
# Or on Windows:
Get-Content logs/trading.log -Wait
```

### What Happens

1. Bot starts as detached background process
2. PID saved to `bot.pid`
3. All output goes to `logs/trading.log`
4. You can continue development
5. Bot runs independently

---

## 🐳 Option 2: Docker (Supporting Services)

**Note**: MT5 requires Windows, so the main bot cannot run in Docker on Linux.
Use Docker for supporting services (Redis, Dashboard).

### Start Supporting Services

```bash
# Start Redis
docker-compose up -d redis

# Check status
docker-compose ps

# View logs
docker-compose logs -f redis

# Stop services
docker-compose down
```

### Run Bot on Host

```bash
# Bot must run on Windows host (not in container)
python scripts/run_background.py
```

---

## 🔧 Option 3: PowerShell Deployment Script

### Using PowerShell Script

```powershell
# Install
.\deploy_windows.ps1 -Install

# Start bot
.\deploy_windows.ps1 -Start

# Check status
.\deploy_windows.ps1 -Status

# View logs
.\deploy_windows.ps1 -Logs

# Stop bot
.\deploy_windows.ps1 -Stop
```

---

## ⚙️ Configuration

### 1. MT5 Credentials (.env)

```env
MT5_LOGIN=your_demo_account
MT5_PASSWORD=your_password
MT5_SERVER=your_broker_server
TRADING_MODE=demo
```

### 2. Trading Settings (config/default_config.yaml)

```yaml
trading:
  symbols: [XAUUSD, XAGUSD]
  timeframe: M30
  max_positions: 5

risk:
  risk_percentage: 1.0
  max_daily_loss: 5.0
```

---

## 📊 Monitoring

### Check Bot Status

```bash
python scripts/check_status.py
```

Output:
```
============================================================
GEM Trading V2 - Status Check
============================================================

Status: ✅ RUNNING
PID: 12345
Started: 2026-02-22 10:30:15
CPU: 2.5%
Memory: 125.3 MB

Recent Activity (last 10 lines):
------------------------------------------------------------
2026-02-22 10:30:15 | TradingBot | INFO | Connected to MT5
2026-02-22 10:30:15 | TradingBot | INFO | Balance: 10000.00
2026-02-22 10:31:15 | TradingBot | INFO | Signal generated for XAUUSD
...
```

### View Live Logs

```bash
# Windows PowerShell
Get-Content logs/trading.log -Wait -Tail 20

# Git Bash / Linux
tail -f logs/trading.log
```

### Check MT5 Connection

```bash
python -c "import MetaTrader5 as mt5; print('MT5 OK' if mt5.initialize() else 'MT5 FAIL')"
```

---

## 🔄 Development Workflow

### While Bot is Running

```bash
# 1. Start bot in background
python scripts/run_background.py

# 2. Continue development
# Edit code, test features, etc.

# 3. Check bot status anytime
python scripts/check_status.py

# 4. View logs if needed
Get-Content logs/trading.log -Tail 50

# 5. Stop bot when needed
python scripts/stop_bot.py

# 6. Restart with changes
python scripts/run_background.py
```

### Testing Changes

```bash
# Stop current bot
python scripts/stop_bot.py

# Make your changes
# Edit files...

# Test changes
python scripts/start_bot.py  # Run in foreground to see output

# If OK, run in background
python scripts/run_background.py
```

---

## 🛡️ Safety Features

### Automatic Protection

- ✅ Daily loss limits (5% default)
- ✅ Maximum drawdown (10% default)
- ✅ Position size limits
- ✅ Spread filtering
- ✅ Trading hour restrictions

### Manual Controls

```bash
# Emergency stop
python scripts/stop_bot.py

# Check current positions in MT5
# Close manually if needed
```

---

## 📝 Logs

### Log Locations

- Main log: `logs/trading.log`
- Error log: `logs/errors.log` (if configured)
- PID file: `bot.pid`

### Log Levels

```yaml
# In config/default_config.yaml
logging:
  level: INFO  # DEBUG, INFO, WARNING, ERROR
  file: logs/trading.log
  console: true
```

### Analyzing Logs

```bash
# Show all signals
grep "Signal generated" logs/trading.log

# Show all trades
grep "Order executed" logs/trading.log

# Show errors
grep "ERROR" logs/trading.log

# Show today's activity
grep "2026-02-22" logs/trading.log
```

---

## 🚨 Troubleshooting

### Bot Won't Start

```bash
# Check Python
python --version

# Check MT5
python -c "import MetaTrader5 as mt5; print(mt5.initialize())"

# Check dependencies
pip install -r requirements.txt

# Check .env file
cat .env
```

### Bot Stops Unexpectedly

```bash
# Check logs
tail -100 logs/trading.log

# Look for errors
grep "ERROR" logs/trading.log

# Check system resources
python scripts/check_status.py
```

### No Trades Executing

```bash
# Check signal generation
grep "Signal generated" logs/trading.log

# Check filters
grep "filter" logs/trading.log -i

# Check risk limits
grep "risk" logs/trading.log -i
```

---

## 🔐 Security

### Protect Credentials

```bash
# Never commit .env
echo ".env" >> .gitignore

# Use environment variables
# Or encrypted config files
```

### Secure Logs

```bash
# Logs may contain sensitive data
# Don't share publicly
# Rotate logs regularly
```

---

## 📈 Performance

### Resource Usage

- CPU: 1-5% (idle)
- Memory: 100-200 MB
- Disk: Minimal (logs only)
- Network: Minimal (MT5 API calls)

### Optimization

```yaml
# Reduce update frequency
data:
  update_interval: 120  # 2 minutes instead of 1

# Reduce historical data
data:
  historical_bars: 300  # Instead of 500
```

---

## 🎯 Production Checklist

Before going live:

- [ ] Tested on demo account (2+ weeks)
- [ ] Reviewed all trades
- [ ] Verified win rate and R:R
- [ ] Checked max drawdown
- [ ] Configured risk limits
- [ ] Set up monitoring
- [ ] Prepared emergency stop procedure
- [ ] Backed up configuration
- [ ] Documented settings

---

## 📞 Support

### Check Documentation

- `README.md` - Overview
- `TRADING_NOW.md` - Quick start
- `PHASE2_COMPLETE.md` - Technical details

### Check Logs

```bash
python scripts/check_status.py
tail -100 logs/trading.log
```

### Common Issues

1. **MT5 not connecting**: Check credentials, ensure MT5 is running
2. **No signals**: Check data fetching, indicator calculation
3. **No trades**: Check filters, risk limits, signal strength
4. **Bot stops**: Check logs for errors, system resources

---

## 🎉 Quick Deploy

```bash
# Complete deployment in 3 commands:

# 1. Install
pip install -r requirements.txt psutil

# 2. Configure
copy .env.example .env
# Edit .env

# 3. Deploy
python scripts/run_background.py

# Done! Bot is running in background.
```

---

**Status**: 🟢 Ready for Deployment

**Recommended**: Start with background process (Option 1)

**Next**: Monitor for 24 hours, then adjust settings

---

*GEM Trading V2 - Advanced ML Trading Bot*
