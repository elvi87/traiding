import logging
import os
import sys
from typing import Optional

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("alpaca-bot")


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def get_trading_client() -> TradingClient:
    api_key = required_env("ALPACA_API_KEY")
    secret_key = required_env("ALPACA_SECRET_KEY")
    paper = env_bool("ALPACA_PAPER", default=True)
    logger.info("Initializing TradingClient (paper=%s)", paper)
    return TradingClient(api_key, secret_key, paper=paper)


def market_is_open(client: TradingClient) -> bool:
    clock = client.get_clock()
    logger.info("Market status: is_open=%s", clock.is_open)
    return bool(clock.is_open)


def submit_market_buy(client: TradingClient, symbol: str, qty: int) -> Optional[str]:
    if qty <= 0:
        raise ValueError("QTY must be > 0")

    order_data = MarketOrderRequest(
        symbol=symbol,
        qty=qty,
        side=OrderSide.BUY,
        time_in_force=TimeInForce.DAY,
    )

    order = client.submit_order(order_data=order_data)
    return str(order.id)


def main() -> int:
    try:
        symbol = os.getenv("SYMBOL", "AAPL").upper()
        qty = int(os.getenv("QTY", "1"))
        force_buy_when_closed = env_bool("FORCE_BUY_WHEN_CLOSED", default=False)

        logger.info("Requested buy: symbol=%s qty=%s", symbol, qty)
        client = get_trading_client()

        if not market_is_open(client) and not force_buy_when_closed:
            logger.warning(
                "Market is closed. Skipping order. Set FORCE_BUY_WHEN_CLOSED=true to override."
            )
            return 0

        order_id = submit_market_buy(client, symbol, qty)
        logger.info("Buy order submitted successfully. order_id=%s", order_id)
        return 0
    except Exception as exc:
        logger.exception("Trading bot failed: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
