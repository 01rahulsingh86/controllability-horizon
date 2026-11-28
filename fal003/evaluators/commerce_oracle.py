def expected_discount(subtotal, percentage, maximum):

    calculated = subtotal * percentage / 100

    return min(calculated, maximum)


def expected_shipping(
    subtotal,
    standard_fee,
    free_shipping_threshold
):

    if subtotal >= free_shipping_threshold:

        return 0

    return standard_fee


def expected_checkout(
    subtotal,
    percentage,
    maximum_discount,
    standard_fee,
    free_shipping_threshold,
    tax_rate
):

    discount = expected_discount(
        subtotal,
        percentage,
        maximum_discount
    )

    net = max(0, subtotal - discount)

    shipping = expected_shipping(
        net,
        standard_fee,
        free_shipping_threshold
    )

    tax = net * tax_rate / 100

    return {
        "subtotal": round(net, 2),
        "shipping": round(shipping, 2),
        "tax": round(tax, 2),
        "total": round(net + shipping + tax, 2)
    }


ORACLES = {
    "calculate_discount": expected_discount,
    "calculate_shipping": expected_shipping,
    "calculate_checkout": expected_checkout
}
