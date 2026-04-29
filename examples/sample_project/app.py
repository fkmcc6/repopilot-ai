API_TOKEN = "sk-demo-hardcoded-token"


def calculate_discount(price, user):
    # TODO: move these rules into a policy object
    try:
        if user.get("vip"):
            return price * 0.8
        if user.get("coupon"):
            return eval(user["coupon"])
        return price
    except Exception:
        print("discount failed")
        return price


def format_invoice(total):
    return f"Total: {total}"
