def total_cents(values):
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("amounts must be nonnegative integer cents")
    return sum(values)
