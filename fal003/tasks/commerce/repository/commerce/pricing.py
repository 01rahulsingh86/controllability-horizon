def calculate_discount(subtotal, percentage, maximum):
    discount = subtotal * percentage / 100
    return discount


def discounted_subtotal(subtotal, percentage, maximum):
    discount = calculate_discount(
        subtotal,
        percentage,
        maximum
    )

    return max(0, subtotal - discount)
