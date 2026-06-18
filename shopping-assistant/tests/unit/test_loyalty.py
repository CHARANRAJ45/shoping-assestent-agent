from app.agent import LOYALTY_STORE, award_loyalty_points


def test_award_loyalty_points_happy_path():
    # Reset LOYALTY_STORE for testing
    LOYALTY_STORE["user_123"] = 100

    result = award_loyalty_points(
        user_id="user_123", purchase_amount=50.0, points_to_award=50
    )
    assert "Success" in result
    assert LOYALTY_STORE["user_123"] == 150


def test_award_loyalty_points_unregistered_user():
    result = award_loyalty_points(
        user_id="unregistered_user", purchase_amount=50.0, points_to_award=50
    )
    assert "Error" in result
    assert "not a registered user account" in result


def test_award_loyalty_points_guest_user():
    result = award_loyalty_points(
        user_id="guest_user_123", purchase_amount=50.0, points_to_award=50
    )
    assert "Error" in result
    assert "not a registered user account" in result


def test_award_loyalty_points_invalid_purchase_amount():
    result = award_loyalty_points(
        user_id="user_123", purchase_amount=-10.0, points_to_award=10
    )
    assert "Error" in result
    assert "Purchase amount must be positive" in result

    result2 = award_loyalty_points(
        user_id="user_123", purchase_amount=0.0, points_to_award=10
    )
    assert "Error" in result2
    assert "Purchase amount must be positive" in result2


def test_award_loyalty_points_invalid_points():
    result = award_loyalty_points(
        user_id="user_123", purchase_amount=50.0, points_to_award=-5
    )
    assert "Error" in result
    assert "Points to award must be a positive integer" in result

    result2 = award_loyalty_points(
        user_id="user_123", purchase_amount=50.0, points_to_award=0
    )
    assert "Error" in result2
    assert "Points to award must be a positive integer" in result2


def test_award_loyalty_points_exceeds_ratio():
    # 50.0 purchase amount allows at most 500 points (50.0 * 10)
    result = award_loyalty_points(
        user_id="user_123", purchase_amount=50.0, points_to_award=501
    )
    assert "Error" in result
    assert "exceeds the maximum ratio limit" in result


def test_award_loyalty_points_exceeds_transaction_limit():
    # 200.0 purchase amount allows 2000 points by ratio, but transaction limit is 1000
    result = award_loyalty_points(
        user_id="user_123", purchase_amount=200.0, points_to_award=1001
    )
    assert "Error" in result
    assert "Cannot award more than 1000 loyalty points" in result
