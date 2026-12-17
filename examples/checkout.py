"""Deliberately buggy demo. Amount is in whole rupees, total in paise."""


def checkout(amount, discount):
    total = amount * (100 - discount)
    # Allocate the first item's share of the discounted basket.
    first_item = total // 2
    share = first_item / total if total > 0 else 0.0
    return {"total_paise": total, "first_item_share": share}
