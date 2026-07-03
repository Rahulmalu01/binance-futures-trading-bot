import os

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceFuturesClient
from bot.exceptions import TradingBotError, ValidationError
from bot.orders import OrderService
from bot.validators import validate_order

load_dotenv()

app = typer.Typer(help="Binance Futures Testnet Trading Bot")
console = Console()

def request_table(order: dict) -> Table:
    table = Table(title="ORDER REQUEST")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Symbol", order["symbol"])
    table.add_row("Side", order["side"])
    table.add_row("Order Type", order["order_type"])
    table.add_row("Quantity", order["quantity"])
    if order["price"] is not None:
        table.add_row("Price", order["price"])
    return table

def response_table(response: dict) -> Table:
    table = Table(title="ORDER RESPONSE")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Order ID", str(response.get("orderId", "N/A")))
    table.add_row("Status", str(response.get("status", "N/A")))
    table.add_row("Executed Qty", str(response.get("executedQty", "N/A")))

    avg_price = response.get("avgPrice")
    if not avg_price or avg_price == "0":
        executed_qty = response.get("executedQty")
        cum_quote = response.get("cumQuote")
        try:
            if float(executed_qty or 0) > 0 and cum_quote is not None:
                avg_price = str(float(cum_quote) / float(executed_qty))
        except (TypeError, ValueError, ZeroDivisionError):
            avg_price = None

    table.add_row("Average Price", str(avg_price or "N/A"))
    return table

@app.command()
def order(
    symbol: str = typer.Option(..., "--symbol", help="Example: BTCUSDT"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    order_type: str = typer.Option(..., "--type", help="MARKET or LIMIT"),
    quantity: str = typer.Option(..., "--quantity", help="Order quantity"),
    price: str | None = typer.Option(None, "--price", help="Required for LIMIT"),
):
    """Place a MARKET or LIMIT order on Binance Futures Testnet."""
    client = None
    try:
        validated = validate_order(symbol, side, order_type, quantity, price)
        console.print(request_table(validated))
        console.print("\nSubmitting order to Binance Futures Testnet...\n")

        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
            base_url=os.getenv(
                "BINANCE_BASE_URL",
                "https://testnet.binancefuture.com",
            ),
        )
        response = OrderService(client).place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
        )

        console.print(response_table(response))
        console.print(Panel.fit("[bold green]Order placed successfully[/bold green]"))
    except (ValidationError, TradingBotError, ValueError) as exc:
        console.print(Panel.fit(f"[bold red]Order failed[/bold red]\n{exc}"))
        raise typer.Exit(code=1)
    finally:
        if client is not None:
            client.close()

if __name__ == "__main__":
    app()
