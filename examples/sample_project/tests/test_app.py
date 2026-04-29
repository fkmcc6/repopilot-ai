from app import calculate_discount, format_invoice


def test_vip_discount():
    assert calculate_discount(100, {"vip": True}) == 80


def test_invoice_format():
    assert format_invoice(12) == "Total: 12"
