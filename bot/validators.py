import typer

def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol:
        raise typer.BadParameter("Symbol cannot be empty.")
    if len(symbol) < 3:
        raise typer.BadParameter(f"Symbol '{symbol}' is too short.")
    return symbol

def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in ("BUY", "SELL"):
        raise typer.BadParameter("Side must be either 'BUY' or 'SELL'.")
    return side

def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in ("MARKET", "LIMIT", "STOP_LIMIT"):
        raise typer.BadParameter("Order type must be MARKET, LIMIT, or STOP_LIMIT.")
    return order_type

def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise typer.BadParameter("Quantity must be greater than 0.")
    return quantity

def validate_price(price: float) -> float:
    if price <= 0:
        raise typer.BadParameter("Price must be greater than 0.")
    return price
