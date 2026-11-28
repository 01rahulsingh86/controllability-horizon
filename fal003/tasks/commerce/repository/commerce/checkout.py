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
        subtotal,
        standard_fee,
        free_shipping_threshold
    )

    tax = (
        net_subtotal + shipping
    ) * tax_rate / 100

    return {
        "subtotal": round(net_subtotal, 2),
        "shipping": round(shipping, 2),
        "tax": round(tax, 2),
        "total": round(
            net_subtotal + shipping + tax,
            2
        )
    }
