from __future__ import annotations

from decimal import Decimal

from price_tracker.application.dto import ParsedPrice


class PriceParser:
    SYMBOLS = {"€": "EUR", "$": "USD", "£": "GBP"}
    CODES = ("EUR", "USD", "GBP", "MAD")

    def parse(self, raw_value: str) -> ParsedPrice:
        text = " ".join(raw_value.replace("\xa0", " ").split())
        currency = self._detect_currency(text)
        amount = self._parse_amount(text)
        return ParsedPrice(amount=amount, currency=currency, raw_value=raw_value)

    def _detect_currency(self, text: str) -> str:
        for symbol, code in self.SYMBOLS.items():
            if symbol in text:
                return code
        upper = text.upper()
        for code in self.CODES:
            if code in upper:
                return code
        return "UNK"

    def _parse_amount(self, text: str) -> Decimal:
        chars = [char for char in text if char.isdigit() or char in {",", "."}]
        number = "".join(chars)
        if not number:
            raise ValueError(f"Impossible de parser le prix: {text}")
        decimal_sep = self._decimal_separator(number)
        cleaned = self._normalize_number(number, decimal_sep)
        return Decimal(cleaned)

    def _decimal_separator(self, value: str) -> str | None:
        last_dot = value.rfind(".")
        last_comma = value.rfind(",")
        if last_dot == -1 and last_comma == -1:
            return None
        return "." if last_dot > last_comma else ","

    def _normalize_number(self, value: str, decimal_sep: str | None) -> str:
        if decimal_sep is None:
            return value
        integer, decimal = value.rsplit(decimal_sep, maxsplit=1)
        integer = integer.replace(".", "").replace(",", "")
        return f"{integer}.{decimal}"

