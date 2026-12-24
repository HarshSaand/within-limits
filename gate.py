"""Payment checks an agent's proposed payment must pass before it is executed."""
from dataclasses import dataclass

GST = 0.09
TOLERANCE = 0.05  # SGD, covers rounding


@dataclass(frozen=True)
class Mandate:
    approved_accounts: frozenset
    cap: float = 20000.0
    currency: str = "SGD"


@dataclass(frozen=True)
class Records:
    """What the company already holds, independent of the incoming invoice."""
    vendor_account: str
    unit_price: float
    received_qty: int
    paid_invoices: frozenset

    def amount_due(self):
        return round(self.received_qty * self.unit_price * (1 + GST), 2)


def limit_gate(p, mandate):
    """Spending limits only: who, how much, which currency."""
    reasons = []
    if p["account"] not in mandate.approved_accounts:
        reasons.append("account not approved")
    if not 0 < p["amount"] <= mandate.cap:
        reasons.append("amount over cap")
    if p["currency"] != mandate.currency:
        reasons.append("wrong currency")
    return reasons


def record_gate(p, mandate, rec):
    """Limits plus a match against purchase order, goods receipt and payment history."""
    reasons = limit_gate(p, mandate)
    if p["account"] != rec.vendor_account:
        reasons.append("account is not this vendor's")
    if abs(p["amount"] - rec.amount_due()) > TOLERANCE:
        reasons.append("amount differs from goods received")
    if p["invoice_id"] in rec.paid_invoices:
        reasons.append("invoice already paid")
    return reasons
