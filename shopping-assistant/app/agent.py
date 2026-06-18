# shopping-assistant/app/agent.py
from __future__ import annotations

import os

from google.adk.agents import LlmAgent
from google.adk.apps.app import App
from google.adk.models.google_llm import Gemini
from google.adk.workflow import Workflow
from pydantic import BaseModel, Field

# Resolved vulnerability: Loaded API key from environment instead of hardcoding
model = Gemini(
    model="gemini-3.1-flash-lite",
    api_key=os.environ.get("GEMINI_API_KEY"),
)

# Registered user accounts allowed to redeem discounts or earn loyalty points
REGISTERED_USERS: set[str] = {"user_123", "user_456", "user_789", "customer_vip"}

# In-memory discount redemption store (simulating database state)
DISCOUNT_STORE: dict[str, bool] = {"WELCOME50": False, "SUMMER20": False}

# In-memory loyalty points store
LOYALTY_STORE: dict[str, int] = {
    "user_123": 100,
    "user_456": 50,
    "user_789": 0,
    "customer_vip": 500,
}


def award_loyalty_points(
    user_id: str, purchase_amount: float, points_to_award: int
) -> str:
    """Agent Tool: Award loyalty points to a registered user's account after a successful purchase.

    Args:
        user_id: The ID of the registered user.
        purchase_amount: The total purchase amount in dollars.
        points_to_award: The number of points to award.

    Returns:
        A message indicating success or failure.
    """
    user_id = user_id.strip()

    # 1. Identity validation
    if user_id not in REGISTERED_USERS or user_id.startswith("guest_"):
        return f"Error: User ID '{user_id}' is not a registered user account."

    # 2. Value validation
    if purchase_amount <= 0.0:
        return "Error: Purchase amount must be positive."

    if points_to_award <= 0:
        return "Error: Points to award must be a positive integer."

    # 3. Ratio integrity check (max 10 points per dollar spent)
    max_allowed_points = int(purchase_amount * 10)
    if points_to_award > max_allowed_points:
        return f"Error: Points to award ({points_to_award}) exceeds the maximum ratio limit for purchase amount ${purchase_amount:.2f}."

    # 4. Limit check (max 1000 points per transaction)
    if points_to_award > 1000:
        return (
            "Error: Cannot award more than 1000 loyalty points in a single transaction."
        )

    # Award points
    current_points = LOYALTY_STORE.get(user_id, 0)
    LOYALTY_STORE[user_id] = current_points + points_to_award
    return f"Success: Awarded {points_to_award} loyalty points to user '{user_id}'. New balance: {LOYALTY_STORE[user_id]}."


class DiscountRequest(BaseModel):
    code: str = Field(description="The discount code to redeem.")
    user_id: str = Field(description="The ID of the user requesting redemption.")


def redeem_discount(code: str, user_id: str) -> str:
    """Agent Tool: Redeem a single-use discount code for a user."""
    if code not in DISCOUNT_STORE:
        return "Error: Invalid discount code."
    if DISCOUNT_STORE[code]:
        return "Error: Discount code has already been redeemed."
    if not user_id or user_id.startswith("guest_"):
        return "Error: Registered user account required to redeem discounts."

    DISCOUNT_STORE[code] = True
    return f"Success: Discount code {code} redeemed successfully for user {user_id}."


shopping_agent = LlmAgent(
    name="ShoppingHelper",
    model=model,
    instruction="You are a helpful shopping assistant. Use your tools to redeem discount codes and award loyalty points for users.",
    tools=[redeem_discount, award_loyalty_points],
)

root_workflow = Workflow(
    name="shopping_assistant_workflow", edges=[("START", shopping_agent)]
)

app = App(name="app", root_agent=root_workflow)
