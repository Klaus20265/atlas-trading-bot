#!/usr/bin/env python3
"""
🚀 ATLAS TRADING BOT - RAILWAY.APP CLOUD DEPLOYMENT
Hyperliquid Direct API Trading with Private Key
"""

import os
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests
import hashlib
import hmac
from eth_account import Account
from eth_account.messages import encode_defunct

# ============================================================================
# CONFIGURATION FROM ENVIRONMENT
# ============================================================================

PRIVATE_KEY = os.getenv("HYPERLIQUID_PRIVATE_KEY")
WALLET_ADDRESS = os.getenv("WALLET_ADDRESS", "0xa50A3e54FcE715f7fb32C8558fbB004BB83c79dD")
BOT_BUDGET = float(os.getenv("BOT_BUDGET", "50"))
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

HYPERLIQUID_API = "https://api.hyperliquid.com"
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")

# ============================================================================
# LOGGING
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

logger.info("=" * 80)
logger.info("🚀 ATLAS TRADING BOT - RAILWAY DEPLOYMENT")
logger.info("=" * 80)
logger.info(f"Wallet: {WALLET_ADDRESS}")
logger.info(f"Budget: ${BOT_BUDGET}")
logger.info(f"Environment: {ENVIRONMENT}")
logger.info("")

# ============================================================================
# HYPERLIQUID API CLIENT
# ============================================================================

class HyperliquidClient:
    def __init__(self, private_key: str, wallet: str):
        self.private_key = private_key
        self.wallet = wallet
        self.account = Account.from_key(private_key)
        
    def sign_message(self, message: str) -> str:
        """Sign message with private key"""
        message_hash = encode_defunct(text=message)
        signed = self.account.sign_message(message_hash)
        return signed.signature.hex()
    
    def post(self, endpoint: str, data: Dict) -> Optional[Dict]:
        """Make signed POST request to Hyperliquid API"""
        try:
            timestamp = int(time.time() * 1000)
            payload = json.dumps(data)
            
            # Sign the request
            signature = self.sign_message(f"{timestamp}{payload}")
            
            headers = {
                "Content-Type": "application/json",
                "HYPERLIQUID-SIGNATURE": signature,
                "HYPERLIQUID-TIMESTAMP": str(timestamp),
            }
            
            response = requests.post(
                f"{HYPERLIQUID_API}{endpoint}",
                json=data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"API Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Request failed: {e}")
            return None
    
    def get_account_info(self) -> Optional[Dict]:
        """Get current account info"""
        data = {"type": "clearinghouseState", "user": self.wallet}
        return self.post("/info", data)
    
    def get_prices(self) -> Optional[Dict]:
        """Get all current prices"""
        data = {"type": "allMids"}
        return self.post("/info", data)
    
    def get_open_orders(self) -> Optional[List]:
        """Get open orders"""
        data = {"type": "openOrders", "user": self.wallet}
        return self.post("/info", data)
    
    def place_order(self, asset: str, price: float, size: float, is_buy: bool) -> Optional[Dict]:
        """Place a new order"""
        data = {
            "type": "order",
            "orders": [{
                "coin": asset,
                "price": price,
                "sz": size,
                "side": "B" if is_buy else "S",
                "orderType": {"limit": {"tif": "Ioc"}},
                "cloid": f"atlas_{int(time.time())}",
            }],
            "action": "create",
        }
        return self.post("/action", data)
    
    def cancel_order(self, order_id: str) -> Optional[Dict]:
        """Cancel an order"""
        data = {
            "type": "cancel",
            "cancels": [{"coin": order_id["coin"], "oid": order_id["id"]}],
        }
        return self.post("/action", data)

# ============================================================================
# TRADING STATE
# ============================================================================

class TradingState:
    def __init__(self):
        self.open_positions = {}
        self.trade_history = []
        self.capital = BOT_BUDGET
        self.total_pnl = 0
        self.daily_pnl = 0
        self.start_time = datetime.now()
        self.paused = False
        
    def to_dict(self):
        return {
            'timestamp': datetime.now().isoformat(),
            'capital': self.capital,
            'open_positions': len(self.open_positions),
            'total_pnl': self.total_pnl,
            'daily_pnl': self.daily_pnl,
            'paused': self.paused,
            'trades_today': len([t for t in self.trade_history if t['timestamp'].date() == datetime.now().date()]),
        }

state = TradingState()
client = HyperliquidClient(PRIVATE_KEY, WALLET_ADDRESS)

# ============================================================================
# TRADING STRATEGY
# ============================================================================

ASSETS = ["ZCASH", "SOL", "DOGE", "CARDANO", "AVAX", "XRP", "TRON", "PEPE", "ETH"]
STRATEGY = {
    "rsi_min": 60,
    "tp_percent": 3.0,
    "sl_percent": 0.5,
    "leverage": 3,
}

def check_entry_signal(asset: str, price: float, prices_history: List[float]) -> bool:
    """Simple momentum signal check"""
    if len(prices_history) < 14:
        return False
    
    # Simple RSI calculation
    deltas = [prices_history[i] - prices_history[i-1] for i in range(1, len(prices_history))]
    gains = sum([d for d in deltas if d > 0]) / 14
    losses = -sum([d for d in deltas if d < 0]) / 14
    
    if losses == 0:
        return False
    
    rs = gains / losses
    rsi = 100 - (100 / (1 + rs))
    
    return rsi > STRATEGY['rsi_min']

def place_trade(asset: str, entry_price: float, budget: float):
    """Place a new trade"""
    size = (budget * STRATEGY['leverage']) / entry_price
    
    result = client.place_order(asset, entry_price, size, is_buy=True)
    
    if result:
        sl = entry_price * (1 - STRATEGY['sl_percent'] / 100)
        tp = entry_price * (1 + STRATEGY['tp_percent'] / 100)
        
        position = {
            'asset': asset,
            'entry_price': entry_price,
            'tp': tp,
            'sl': sl,
            'size': size,
            'budget': budget,
            'entry_time': datetime.now(),
            'order_id': result.get('oid'),
        }
        
        state.open_positions[asset] = position
        logger.info(f"✅ OPEN {asset} @ ${entry_price:.4f} | SL: ${sl:.4f} | TP: ${tp:.4f}")
        send_telegram(f"🟢 OPEN {asset} @ ${entry_price:.4f}")
        
        return True
    
    return False

def close_trade(asset: str, exit_price: float, status: str):
    """Close a trade"""
    if asset not in state.open_positions:
        return False
    
    position = state.open_positions[asset]
    pnl_percent = (exit_price - position['entry_price']) / position['entry_price'] * 100
    pnl_amount = position['budget'] * (pnl_percent / 100)
    
    state.capital += pnl_amount
    state.total_pnl += pnl_amount
    state.daily_pnl += pnl_amount
    
    state.trade_history.append({
        'asset': asset,
        'entry': position['entry_price'],
        'exit': exit_price,
        'pnl': pnl_percent,
        'status': status,
        'timestamp': datetime.now(),
    })
    
    del state.open_positions[asset]
    
    symbol = "🟢" if pnl_percent > 0 else "🔴"
    logger.info(f"{symbol} CLOSE {asset} @ ${exit_price:.4f} | {status} | P/L: {pnl_percent:+.2f}%")
    send_telegram(f"{symbol} CLOSE {asset} @ ${exit_price:.4f} | {status} | {pnl_percent:+.2f}%")
    
    return True

# ============================================================================
# TELEGRAM NOTIFICATIONS
# ============================================================================

def send_telegram(message: str):
    """Send message to Telegram"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML",
        }
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        logger.error(f"Telegram error: {e}")

# ============================================================================
# MAIN TRADING LOOP
# ============================================================================

def run_trading_cycle():
    """Execute one trading cycle"""
    logger.info(f"📊 CYCLE START - Capital: ${state.capital:.2f}")
    
    # Get current prices
    try:
        prices = client.get_prices()
        if not prices:
            logger.warning("Could not fetch prices")
            return
        
        # Check each asset
        for asset in ASSETS:
            if asset in state.open_positions:
                # Check for exits
                position = state.open_positions[asset]
                current_price = float(prices.get(f"{asset}-USD", position['entry_price']))
                
                if current_price >= position['tp']:
                    close_trade(asset, current_price, "TP")
                elif current_price <= position['sl']:
                    close_trade(asset, current_price, "SL")
            else:
                # Check for entries
                current_price = float(prices.get(f"{asset}-USD", 0))
                if current_price > 0 and len(state.open_positions) < 9:
                    # Generate synthetic price history for signal check
                    prices_history = [current_price * (1 + (i * 0.001)) for i in range(20)]
                    
                    if check_entry_signal(asset, current_price, prices_history):
                        budget = BOT_BUDGET / len(ASSETS)
                        place_trade(asset, current_price, budget)
        
        logger.info(f"Open Positions: {len(state.open_positions)}")
        
    except Exception as e:
        logger.error(f"Cycle error: {e}")

# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main bot loop"""
    
    logger.info("🤖 Bot initialized")
    send_telegram(f"🚀 ATLAS BOT STARTED\nBudget: ${BOT_BUDGET}\nWallet: {WALLET_ADDRESS}")
    
    cycle_count = 0
    
    try:
        while True:
            cycle_count += 1
            
            try:
                run_trading_cycle()
            except Exception as e:
                logger.error(f"Error in cycle {cycle_count}: {e}")
            
            # Send status every 10 cycles (50 minutes)
            if cycle_count % 10 == 0:
                status = state.to_dict()
                logger.info(f"📊 Status: {json.dumps(status, indent=2, default=str)}")
                send_telegram(f"📊 Status Update\nCapital: ${state.capital:.2f}\nP/L: {state.total_pnl:+.2f}\nPositions: {len(state.open_positions)}")
            
            # Wait 5 minutes before next cycle
            time.sleep(300)
    
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        send_telegram("🛑 ATLAS BOT STOPPED")

if __name__ == "__main__":
    main()
