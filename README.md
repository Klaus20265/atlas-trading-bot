# 🚀 ATLAS TRADING BOT - RAILWAY DEPLOYMENT GUIDE

## Quick Start

### 1. Create GitHub Repository
```bash
# Go to github.com/Klaus20265
# Create new repository: atlas-trading-bot
# Make it PRIVATE
```

### 2. Upload Files to GitHub
```bash
# Download these files:
- railway_bot.py
- requirements.txt
- Dockerfile
- railway.json
- .env.example
- README.md

# Upload to your GitHub repo
# Or use git push:
git clone https://github.com/Klaus20265/atlas-trading-bot.git
cd atlas-trading-bot
# Copy files here
git add .
git commit -m "Add atlas trading bot"
git push origin main
```

### 3. Connect to Railway
```
1. Go to railway.app
2. [ + New Project ]
3. "Deploy from GitHub"
4. Select: Klaus20265/atlas-trading-bot
5. Railway auto-builds and deploys!
```

### 4. Add Environment Variables
In Railway Project Settings:
```
HYPERLIQUID_PRIVATE_KEY = 0x80597f57e9d583a7830c73cc760e1460130ff94b2c3470938fa2936b26714f59
WALLET_ADDRESS = 0xa50A3e54FcE715f7fb32C8558fbB004BB83c79dD
BOT_BUDGET = 50
TELEGRAM_BOT_TOKEN = (optional for notifications)
TELEGRAM_CHAT_ID = 8731687889
ENVIRONMENT = production
```

### 5. Start Service
```
Railway → Start Service
Bot is now LIVE! 🚀
```

## Environment Variables

| Variable | Required | Value |
|----------|----------|-------|
| `HYPERLIQUID_PRIVATE_KEY` | ✅ | Your wallet private key |
| `WALLET_ADDRESS` | ✅ | Your trading wallet |
| `BOT_BUDGET` | ✅ | Starting capital (e.g., 50) |
| `TELEGRAM_BOT_TOKEN` | ⚠️ | For alerts (optional) |
| `TELEGRAM_CHAT_ID` | ⚠️ | For alerts (optional) |
| `ENVIRONMENT` | ✅ | production or staging |

## Monitoring

Check logs in Railway dashboard:
- Real-time trading updates
- Error logs
- Performance metrics

## Security

⚠️ **IMPORTANT:**
- Private key is stored in Railway Secrets (encrypted)
- Never commit `.env` file to GitHub
- Use `.env.example` as template only
- Secrets are only accessible to the service

## Support

For issues:
1. Check Railway logs
2. Verify environment variables
3. Ensure Hyperliquid wallet has funds
4. Check Telegram notifications

## Files Explained

- `railway_bot.py` - Main trading bot
- `requirements.txt` - Python dependencies
- `Dockerfile` - Container configuration
- `railway.json` - Railway deployment config
- `.env.example` - Template for environment variables

## Expected Performance

- **Cycle**: Every 5 minutes
- **Assets**: 9 (ZCASH, SOL, DOGE, CARDANO, AVAX, XRP, TRON, PEPE, ETH)
- **Budget**: $50
- **Target**: +57% Month 1
- **Strategy**: Aggressive Momentum Breakout (RSI>60, TP3%, SL0.5%)

## Cost

- Railway: FREE or $5/month
- Hyperliquid API: FREE
- Total: $0-5/month

Deployed: 2026-02-27
Status: 🚀 LIVE
