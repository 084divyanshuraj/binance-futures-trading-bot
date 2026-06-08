import logging
from bot.client import BinanceClient

logger = logging.getLogger(__name__)

class OrderError(Exception):
    pass

class OrderManager:
    def __init__(self, client: BinanceClient):
        self.client = client

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        logger.info(f"Placing MARKET {side} for {quantity} {symbol}...")
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity
        }
        try:
            response = self.client._post("/fapi/v1/order", params)
            self._log_response(response)
            return response
        except Exception as e:
            raise OrderError(str(e))

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> dict:
        logger.info(f"Placing LIMIT {side} for {quantity} {symbol} at {price}...")
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "timeInForce": "GTC",
            "quantity": quantity,
            "price": price
        }
        try:
            response = self.client._post("/fapi/v1/order", params)
            self._log_response(response)
            return response
        except Exception as e:
            raise OrderError(str(e))

    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float) -> dict:
        logger.info(f"Placing STOP_LIMIT {side} for {quantity} {symbol} at {price} (Stop: {stop_price})...")
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "timeInForce": "GTC",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price
        }
        try:
            response = self.client._post("/fapi/v1/order", params)
            self._log_response(response)
            return response
        except Exception as e:
            raise OrderError(str(e))

    def _log_response(self, response: dict):
        order_id = response.get("orderId")
        status = response.get("status")
        executed_qty = response.get("executedQty")
        avg_price = response.get("avgPrice")
        logger.info(f"Order Success - orderId: {order_id}, status: {status}, executedQty: {executed_qty}, avgPrice: {avg_price}")
