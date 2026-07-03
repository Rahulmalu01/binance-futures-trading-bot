from bot.client import BinanceFuturesClient
from bot.validators import validate_order

class OrderService:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float,
        price: str | float | None = None,
    ) -> dict:
        order = validate_order(symbol, side, order_type, quantity, price)

        params = {
            "symbol": order["symbol"],
            "side": order["side"],
            "type": order["order_type"],
            "quantity": order["quantity"],
            "newOrderRespType": "RESULT",
        }

        if order["order_type"] == "LIMIT":
            params["price"] = order["price"]
            params["timeInForce"] = "GTC"

        return self.client.signed_request("POST", "/fapi/v1/order", params)
