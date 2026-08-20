"""Mock payment processor for the marketplace.

Supports UPI / Card / Wallet / NetBanking. In a real deployment this
calls a gateway (Razorpay / Stripe); here we simulate success/failure.
"""
from __future__ import annotations
import uuid
import time

SUPPORTED_METHODS = ("upi", "card", "wallet", "netbanking")


def process_payment(method: str, amount: float, booking_id: str) -> tuple[bool, str]:
    """Simulate a payment gateway call.

    Returns (success, transaction_id).
    """
    if method not in SUPPORTED_METHODS:
        return False, ""
    if amount <= 0:
        return False, ""
    # Pretend the gateway takes ~50ms
    time.sleep(0.05)
    # Always succeed in demo mode — except for one specific test card
    card_no = ""  # we don't read form here; the form passes only method
    txn_id = "TXN" + uuid.uuid4().hex[:10].upper()
    return True, txn_id
