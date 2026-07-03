import re
from decimal import Decimal, InvalidOperation
from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

def validate_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{5,20}", value):
        raise ValidationError("Symbol must contain 5-20 uppercase letters/numbers.")
    if not value.endswith("USDT"):
        raise ValidationError("This app supports USDT-M symbols ending in USDT.")
    return value

def validate_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL.")
    return value

def validate_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT.")
    return value

def validate_positive_decimal(value: str | float, field_name: str) -> str:
    try:
        decimal_value = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")
    return format(decimal_value, "f")

def validate_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
) -> dict:
    validated_type = validate_order_type(order_type)

    if validated_type == "LIMIT" and price is None:
        raise ValidationError("Price is required for LIMIT orders.")
    if validated_type == "MARKET" and price is not None:
        raise ValidationError("Price must not be supplied for MARKET orders.")

    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_positive_decimal(quantity, "Quantity"),
        "price": (
            validate_positive_decimal(price, "Price")
            if price is not None
            else None
        ),
    }
