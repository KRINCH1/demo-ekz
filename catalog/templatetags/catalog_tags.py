from decimal import Decimal

from django import template


register = template.Library()


@register.filter
def stock_total(product):
    return sum(stock.quantity for stock in product.stock_entries.all())


@register.filter
def discounted_price(product):
    if product.discount and product.discount > 0:
        return round(product.price * (Decimal("1") - product.discount / Decimal("100")), 2)
    return None


@register.filter
def row_class(product):
    total = stock_total(product)
    if total == 0:
        return "row-out-of-stock"
    if product.discount and product.discount > 15:
        return "row-big-discount"
    return ""
