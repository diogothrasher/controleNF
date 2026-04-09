from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


def _to_decimal(value):
    if value in (None, ""):
        return Decimal("0")
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def _to_br_string(amount, places=2):
    formatted = f"{amount:,.{places}f}"
    return formatted.replace(",", "#").replace(".", ",").replace("#", ".")


@register.filter(name="br_money")
def br_money(value):
    """Format numeric value as Brazilian money: 1.234.567,89."""
    amount = _to_decimal(value)
    if amount is None:
        return value
    return _to_br_string(amount, 2)


@register.filter(name="br_number")
def br_number(value, places=2):
    """Format numeric value in PT-BR style with thousands separator."""
    amount = _to_decimal(value)
    if amount is None:
        return value

    try:
        decimal_places = int(places)
    except (TypeError, ValueError):
        decimal_places = 2

    if decimal_places < 0:
        decimal_places = 0
    return _to_br_string(amount, decimal_places)
