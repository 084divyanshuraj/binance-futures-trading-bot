import os
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price
)
from bot.client import BinanceClient
from bot.orders import OrderManager, OrderError

# Initialize logging before other logic
logger = setup_logging()

app = typer.Typer(help="Binance Futures Testnet Trading Bot CLI")
console = Console()

@app.command()
def place_order(
    symbol: str = typer.Option(..., "--symbol", help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    order_type: str = typer.Option(..., "--type", help="MARKET, LIMIT, STOP_LIMIT"),
    quantity: float = typer.Option(..., "--quantity", help="Order quantity"),
    price: float = typer.Option(None, "--price", help="Order price (required for LIMIT/STOP_LIMIT)"),
    stop_price: float = typer.Option(None, "--stop-price", help="Stop price (required for STOP_LIMIT)")
):
    """
    Place an order on the Binance Futures Testnet.
    """
    try:
        # Validations
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity = validate_quantity(quantity)
        
        if order_type in ("LIMIT", "STOP_LIMIT"):
            if price is None:
                raise typer.BadParameter(f"Price is required for {order_type} orders.")
            price = validate_price(price)
            
        if order_type == "STOP_LIMIT":
            if stop_price is None:
                raise typer.BadParameter("Stop price is required for STOP_LIMIT orders.")
            stop_price = validate_price(stop_price)

    except typer.BadParameter as e:
        console.print(f"[red]Validation Error:[/red] {str(e)}")
        raise typer.Exit(1)

    load_dotenv()
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        console.print("[red]Error:[/red] API_KEY and API_SECRET must be set in the .env file.")
        raise typer.Exit(1)

    client = BinanceClient(api_key, api_secret)
    manager = OrderManager(client)

    # Order Summary Box
    summary_text = f"Symbol: [bold]{symbol}[/bold]\nSide: [bold]{side}[/bold]\nType: [bold]{order_type}[/bold]\nQuantity: [bold]{quantity}[/bold]"
    if price:
        summary_text += f"\nPrice: [bold]{price}[/bold]"
    if stop_price:
        summary_text += f"\nStop Price: [bold]{stop_price}[/bold]"

    console.print(Panel(summary_text, title="Order Summary", border_style="blue"))

    with console.status(f"[yellow]Placing {order_type} {side} order...[/yellow]", spinner="dots"):
        try:
            if order_type == "MARKET":
                res = manager.place_market_order(symbol, side, quantity)
            elif order_type == "LIMIT":
                res = manager.place_limit_order(symbol, side, quantity, price)
            elif order_type == "STOP_LIMIT":
                res = manager.place_stop_limit_order(symbol, side, quantity, price, stop_price)
                
            # Success output
            table = Table(title="Order Response", style="green")
            table.add_column("Order ID", style="cyan")
            table.add_column("Status", style="green")
            table.add_column("Executed Qty", style="magenta")
            table.add_column("Avg Price", style="magenta")
            
            table.add_row(
                str(res.get("orderId", "N/A")),
                str(res.get("status", "N/A")),
                str(res.get("executedQty", "N/A")),
                str(res.get("avgPrice", "N/A"))
            )
            console.print(table)
            console.print("[bold green]Order placed successfully![/bold green]")
            
        except OrderError as e:
            console.print(Panel(f"[red]{str(e)}[/red]", title="Order Failed", border_style="red"))
            raise typer.Exit(1)
        except Exception as e:
            console.print(Panel(f"[red]Connection or API error: {str(e)}[/red]", title="Error", border_style="red"))
            raise typer.Exit(1)

if __name__ == "__main__":
    app()
