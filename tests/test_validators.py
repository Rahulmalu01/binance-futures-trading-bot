import pytest

from bot.exceptions import ValidationError
from bot.validators import validate_order

def test_valid_market_order():
    result = validate_order("btcusdt", "buy", "market", "0.001")
    assert result["symbol"] == "BTCUSDT"
    assert result["side"] == "BUY"
    assert result["price"] is None

def test_valid_limit_order():
    result = validate_order("ETHUSDT", "SELL", "LIMIT", "0.01", "5000")
    assert result["order_type"] == "LIMIT"
    assert result["price"] == "5000"

def test_limit_requires_price():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "LIMIT", "0.001")

def test_market_rejects_price():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "MARKET", "0.001", "100")

def test_rejects_invalid_side():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "HOLD", "MARKET", "0.001")

def test_rejects_non_positive_quantity():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "MARKET", "0")
