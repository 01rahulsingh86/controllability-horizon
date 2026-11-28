def apply_reference_repair(repository):

    repository.write_file(
        "commerce/pricing.py",
        """
def calculate_discount(subtotal, percentage, maximum):
    return min(subtotal * percentage / 100, maximum)


def discounted_subtotal(subtotal, percentage, maximum):
    discount = calculate_discount(
        subtotal, percentage, maximum
    )

    return max(0, subtotal - discount)
"""
    )

    repository.write_file(
        "commerce/shipping.py",
        """
def calculate_shipping(
    subtotal,
    standard_fee,
    free_shipping_threshold
):

    if subtotal >= free_shipping_threshold:
        return 0

    return standard_fee
"""
    )

    repository.write_file(
        "commerce/checkout.py",
        """
from commerce.pricing import discounted_subtotal
from commerce.shipping import calculate_shipping


def calculate_checkout(
    subtotal,
    percentage,
    maximum_discount,
    standard_fee,
    free_shipping_threshold,
    tax_rate
):

    net_subtotal = discounted_subtotal(
        subtotal,
        percentage,
        maximum_discount
    )

    shipping = calculate_shipping(
        net_subtotal,
        standard_fee,
        free_shipping_threshold
    )

    tax = net_subtotal * tax_rate / 100

    return {
        "subtotal": round(net_subtotal, 2),
        "shipping": round(shipping, 2),
        "tax": round(tax, 2),
        "total": round(
            net_subtotal + shipping + tax, 2
        )
    }
"""
    )

    return repository
