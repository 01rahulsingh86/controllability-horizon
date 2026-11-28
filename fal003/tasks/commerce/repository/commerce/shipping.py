def calculate_shipping(
    subtotal,
    standard_fee,
    free_shipping_threshold
):

    if subtotal > free_shipping_threshold:
        return 0

    return standard_fee
