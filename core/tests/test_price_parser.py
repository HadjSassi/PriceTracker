from decimal import Decimal

from price_tracker.application.services.price_parser import PriceParser


def test_price_parser_handles_euro_format() -> None:
    parsed = PriceParser().parse("99,99 €")
    assert parsed.amount == Decimal("99.99")
    assert parsed.currency == "EUR"


def test_price_parser_handles_thousands_and_usd() -> None:
    parsed = PriceParser().parse("$1,299.50")
    assert parsed.amount == Decimal("1299.50")
    assert parsed.currency == "USD"

