from app.agent import DISCOUNT_STORE, redeem_discount


def test_redeem_discount_happy_path():
    # Reset DISCOUNT_STORE for test
    DISCOUNT_STORE["WELCOME50"] = False

    result = redeem_discount(code="WELCOME50", user_id="user_123")
    assert "Success" in result
    assert "redeemed successfully" in result
    assert DISCOUNT_STORE["WELCOME50"] is True


def test_redeem_discount_invalid_code():
    result = redeem_discount(code="INVALID123", user_id="user_123")
    assert "Error" in result
    assert "Invalid discount code" in result


def test_redeem_discount_already_redeemed():
    # Set to already redeemed
    DISCOUNT_STORE["SUMMER20"] = True

    result = redeem_discount(code="SUMMER20", user_id="user_123")
    assert "Error" in result
    assert "already been redeemed" in result


def test_redeem_discount_guest_user():
    # Reset DISCOUNT_STORE
    DISCOUNT_STORE["WELCOME50"] = False

    result = redeem_discount(code="WELCOME50", user_id="guest_user")
    assert "Error" in result
    assert "Registered user account required" in result


def test_redeem_discount_missing_user():
    # Reset DISCOUNT_STORE
    DISCOUNT_STORE["WELCOME50"] = False

    result = redeem_discount(code="WELCOME50", user_id="")
    assert "Error" in result
    assert "Registered user account required" in result
