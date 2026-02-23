# 🌙 24/7 Trading - Keep Bot Running When Laptop Sleeps

## The Problem

When your laptop sleeps:
- ❌ All processes stop (Python, MT5, bot)
- ❌ Network connections close
- ❌ Trading stops
- ❌ Positions are not monitored

**You need a solution to keep the bot running 24/7!**

---

## Solutions (Best to Worst)

### ⭐ Solution 1: VPS (Virtual Private Server) - BEST

**What is it?**
A remote Windows server that runs 24/7 in the cloud.

**Pros:**
- ✅ Runs 24/7 (never sleeps)
- ✅ Fast internet connection
- ✅ Low latency to broker servers
- ✅ Professional solution
- ✅ Can access from anywhere

**Cons:**
- 💰 Costs $10-30/month
- 🔧 Requires setup

**Recommended VPS Providers:**

1. **Forex VPS** (Best for trading)
   - ForexVPS.net: $20-30/month
   - Optimized for MT5
   - Low latency to broker servers
   - Pre-installed MT5

2. **General VPS**
   - Vultr: $10-20/month
   - DigitalOcean: $12-24/month
   - AWS Lightsail: $10-20/month
   - Azure: $13-25/month

**Setup Steps:**

1. **Get VPS**
   - Sign up for VPS provider
   - Choose Windows Server plan
   - Select location near your broker

2. **Connect to VPS**
   - Use Remote Desktop (Windows)
   - Connect to VPS IP address

3. **Install Software**
   ```
   - Install Python 3.10+
   - Install MetaTrader 5
   - Install Git (optional)
   ```

4. **Transfer Bot**
   - Copy GemTrading folder to VPS
   - Or clone from Git

5. **Setup Bot**
   ```bash
   # On VPS
   cd GemTrading
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

6. **Run Bot**
   ```bash
   # Start MT5 and login
   # Then start bot
   python scripts/start_realtime_bot.py
   
   # Start dashboard (optional)
   python scripts/start_dashboard.py
   ```

7. **Keep Running**
   - Bot runs 24/7 on VPS
   - Access dashboard from anywhere
   - Monitor via browser

---

### ⭐ Solution 2: Prevent Laptop Sleep - EASY

**What is it?**
Configure Windows to never sleep when plugged in.

**Pros:**
- ✅ Free
- ✅ Easy setup
- ✅ No additional hardware

**Cons:**
- ❌ Laptop must stay on 24/7
- ❌ Higher electricity cost
- ❌ Wear on laptop hardware
- ❌ Can't take laptop anywhere
- ❌ Risk of power outage

**Setup Steps:**

#### Windows 10/11

1. **Open Power Settings**
   - Press `Win + X`
   - Click "Power Options"
   - Or search "Power & sleep settings"

2. **Configure Sleep Settings**
   ```
   Screen: Turn off after 10 minutes (optional)
   Sleep: Never
   ```

3. **Advanced Power Settings**
   - Click "Additional power settings"
   - Click "Change plan settings"
   - Click "Change advanced power settings"
   
   Set these to "Never":
   - Sleep → Sleep after → Never
   - Sleep → Hibernate after → Never
   - Sleep → Allow hybrid sleep → Off

4. **Prevent Sleep on Lid Close** (Laptop)
   - Click "Choose what closing the lid does"
   - Set "When I close the lid" to "Do nothing"
   - Click "Save changes"

5. **Keep Laptop Plugged In**
   - Always keep laptop connected to power
   - Use surge protector

6. **Optional: Use Caffeine Tool**
   - Download: https://www.zhornsoftware.co.uk/caffeine/
   - Prevents sleep automatically
   - Runs in system tray

---

### ⭐ Solution 3: Dedicated PC - GOOD

**What is it?**
Use an old PC/laptop dedicated to trading.

**Pros:**
- ✅ Runs 24/7
- ✅ One-time cost
- ✅ Full control
- ✅ Can use old hardware

**Cons:**
- 💰 Need spare PC
- ⚡ Electricity cost
- 🔧 Maintenance required

**Setup:**
1. Get old PC/laptop
2. Install Windows
3. Configure to never sleep (see Solution 2)
4. Install bot and MT5
5. Keep running 24/7

---

### ⭐ Solution 4: Cloud Desktop - ALTERNATIVE

**What is it?**
Use cloud desktop service (Windows in browser).

**Options:**
- Amazon WorkSpaces: $25-35/month
- Azure Virtual Desktop: $20-30/month
- Shadow PC: $30-40/month

**Pros:**
- ✅ Runs 24/7
- ✅ Access from anywhere
- ✅ Good performance

**Cons:**
- 💰 Monthly cost
- 🌐 Requires good internet

---

### ⭐ Solution 5: Raspberry Pi - ADVANCED

**What is it?**
Small computer that runs 24/7 with low power.

**Pros:**
- ✅ Low power consumption
- ✅ Cheap ($50-100)
- ✅ Runs 24/7
- ✅ Silent

**Cons:**
- ❌ MT5 doesn't run on Linux/ARM
- ❌ Requires Wine/emulation
- ❌ Complex setup
- ❌ Not recommended for trading

**Not Recommended** - MT5 compatibility issues

---

## Recommended Solution by Budget

### Free
- **Prevent laptop sleep** (Solution 2)
- Keep laptop plugged in 24/7
- Configure Windows to never sleep

### $10-30/month
- **Forex VPS** (Solution 1)
- Best for serious trading
- Professional solution

### One-time $100-300
- **Dedicated PC** (Solution 3)
- Use old laptop/PC
- Configure to never sleep

---

## VPS Setup Guide (Detailed)

### Step 1: Choose VPS Provider

**Recommended: ForexVPS.net**
- Optimized for MT5
- Low latency
- Pre-configured

**Budget: Vultr or DigitalOcean**
- Cheaper
- More flexible
- Requires manual setup

### Step 2: Create VPS

1. Sign up for account
2. Choose plan:
   - CPU: 2 cores minimum
   - RAM: 4GB minimum
   - Storage: 50GB minimum
   - OS: Windows Server 2019/2022

3. Select location:
   - Choose closest to your broker
   - Example: London for European brokers

### Step 3: Connect to VPS

**Windows:**
1. Press `Win + R`
2. Type `mstsc`
3. Enter VPS IP address
4. Enter username/password
5. Click "Connect"

**Mac:**
1. Download "Microsoft Remote Desktop"
2. Add new PC
3. Enter VPS IP
4. Connect

### Step 4: Setup VPS

```bash
# 1. Install Python
# Download from python.org
# Install Python 3.10+

# 2. Install MT5
# Download from your broker
# Install and login

# 3. Transfer bot files
# Use Remote Desktop file transfer
# Or download from Git

# 4. Install dependencies
cd C:\GemTrading
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 5. Configure bot
# Edit config/default_config.yaml
# Select symbols, strategy, etc.

# 6. Start bot
python scripts/start_realtime_bot.py

# 7. Start dashboard (optional)
python scripts/start_dashboard.py
```

### Step 5: Access Dashboard Remotely

**Option 1: VPS Browser**
- Open browser on VPS
- Go to http://localhost:5000

**Option 2: Port Forwarding** (Advanced)
- Configure VPS firewall
- Open port 5000
- Access via http://VPS_IP:5000

**Option 3: VPN** (Most Secure)
- Setup VPN to VPS
- Access as if local

### Step 6: Keep Bot Running

**Option A: Manual Start**
- Connect to VPS
- Start bot manually
- Keep RDP session open

**Option B: Windows Service** (Advanced)
- Install NSSM (Non-Sucking Service Manager)
- Create Windows service
- Bot starts automatically on boot

**Option C: Task Scheduler**
- Create scheduled task
- Run at startup
- Run as administrator

---

## Auto-Start Bot on VPS

### Method 1: Startup Folder (Easy)

1. Create batch file `start_bot.bat`:
```batch
@echo off
cd C:\GemTrading
call venv\Scripts\activate
python scripts/start_realtime_bot.py
```

2. Press `Win + R`, type `shell:startup`
3. Copy `start_bot.bat` to startup folder
4. Bot starts on VPS boot

### Method 2: Task Scheduler (Better)

1. Open Task Scheduler
2. Create Basic Task
3. Name: "GEM Trading Bot"
4. Trigger: "When computer starts"
5. Action: "Start a program"
6. Program: `C:\GemTrading\venv\Scripts\python.exe`
7. Arguments: `scripts/start_realtime_bot.py`
8. Start in: `C:\GemTrading`
9. Check "Run with highest privileges"
10. Save

### Method 3: Windows Service (Best)

```bash
# Install NSSM
# Download from nssm.cc

# Install service
nssm install GemTradingBot "C:\GemTrading\venv\Scripts\python.exe" "scripts/start_realtime_bot.py"
nssm set GemTradingBot AppDirectory "C:\GemTrading"
nssm start GemTradingBot

# Service runs automatically on boot
```

---

## Monitoring 24/7 Bot

### Check Bot Status

**From Dashboard:**
- Access http://VPS_IP:5000
- Check bot status
- View positions
- Monitor logs

**From Logs:**
```bash
# On VPS
tail -f logs/trading.log
```

**From MT5:**
- Open MT5 on VPS
- Check positions
- View trade history

### Alerts & Notifications

Add to config:
```yaml
notifications:
  telegram:
    enabled: true
    bot_token: "YOUR_TOKEN"
    chat_id: "YOUR_CHAT_ID"
  
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    username: "your@email.com"
    password: "your_password"
    to_address: "your@email.com"
```

---

## Cost Comparison

| Solution | Setup Cost | Monthly Cost | Total Year 1 |
|----------|------------|--------------|--------------|
| Laptop (no sleep) | $0 | ~$10 (electricity) | $120 |
| Forex VPS | $0 | $25 | $300 |
| General VPS | $0 | $15 | $180 |
| Dedicated PC | $200 | ~$15 (electricity) | $380 |
| Cloud Desktop | $0 | $30 | $360 |

**Recommendation:** Forex VPS for serious trading ($25/month)

---

## Troubleshooting

### Bot stops on VPS
- Check if MT5 is still logged in
- Check internet connection
- Review logs for errors
- Restart bot

### Can't connect to VPS
- Check VPS is running
- Verify IP address
- Check firewall settings
- Contact VPS support

### High latency
- Choose VPS closer to broker
- Check internet speed
- Use wired connection

### VPS too slow
- Upgrade VPS plan
- Close unnecessary programs
- Optimize Windows

---

## Summary

### Best Solution: VPS
✅ Runs 24/7
✅ Professional
✅ Low latency
✅ Access anywhere
💰 $10-30/month

### Quick Solution: Prevent Sleep
✅ Free
✅ Easy setup
❌ Laptop must stay on
❌ Can't move laptop

### Budget Solution: Old PC
✅ One-time cost
✅ Full control
❌ Electricity cost
❌ Maintenance

**For serious trading, use a VPS!** 🚀

---

**GEM Trading V2 - 24/7 Trading Guide** 🌙
