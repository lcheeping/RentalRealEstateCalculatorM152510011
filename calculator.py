"""Pure calculations for the MAXD 5213 rental real estate exercise.

All money values must use the same currency. No exchange rates are applied.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RentalInputs:
    house_price: float
    monthly_rent: float
    down_payment: float
    loan_years: int
    annual_interest_pct: float
    monthly_taxes: float


@dataclass(frozen=True)
class RentalResults:
    house_price: float
    down_payment: float
    down_payment_pct: float
    principal: float
    monthly_rent_to_value_pct: float
    annual_gross_rental: float
    annual_profit: float
    monthly_mortgage: float
    monthly_cash_flow: float
    annual_mortgage: float
    annual_taxes: float


def validate(inputs: RentalInputs) -> None:
    """Raise ValueError when the input combination is not meaningful."""
    if inputs.house_price <= 0:
        raise ValueError("House price must be greater than zero.")
    if any(value < 0 for value in (
        inputs.monthly_rent, inputs.down_payment,
        inputs.annual_interest_pct, inputs.monthly_taxes,
    )):
        raise ValueError("Rent, down payment, interest and taxes cannot be negative.")
    if inputs.down_payment > inputs.house_price:
        raise ValueError("Down payment cannot exceed the house price.")
    if inputs.loan_years < 1:
        raise ValueError("Loan term must be at least one year.")


def monthly_payment(principal: float, annual_interest_pct: float, years: int) -> float:
    """Return a fully amortizing fixed-rate payment, including zero-rate loans."""
    if principal <= 0:
        return 0.0
    count = years * 12
    monthly_rate = annual_interest_pct / 100 / 12
    if monthly_rate == 0:
        return principal / count
    # Stable annuity formula, with rate as a fraction (4.32% -> 0.0432).
    return principal * monthly_rate / (1 - (1 + monthly_rate) ** (-count))


def calculate(inputs: RentalInputs) -> RentalResults:
    """Compute the seven outputs exactly as requested by the lab sheet.

    Annual profit is rental revenue minus mortgage payments and property taxes.
    It intentionally excludes vacancy, repairs, insurance and other costs.
    """
    validate(inputs)
    principal = inputs.house_price - inputs.down_payment
    mortgage = monthly_payment(principal, inputs.annual_interest_pct, inputs.loan_years)
    gross = 12 * inputs.monthly_rent
    annual_taxes = 12 * inputs.monthly_taxes
    annual_mortgage = 12 * mortgage
    profit = gross - annual_mortgage - annual_taxes
    return RentalResults(
        house_price=inputs.house_price,
        down_payment=inputs.down_payment,
        down_payment_pct=inputs.down_payment / inputs.house_price * 100,
        principal=principal,
        monthly_rent_to_value_pct=inputs.monthly_rent / inputs.house_price * 100,
        annual_gross_rental=gross,
        annual_profit=profit,
        monthly_mortgage=mortgage,
        monthly_cash_flow=inputs.monthly_rent - mortgage - inputs.monthly_taxes,
        annual_mortgage=annual_mortgage,
        annual_taxes=annual_taxes,
    )


def yearly_loan_balances(inputs: RentalInputs) -> list[dict[str, float]]:
    """Return year-end loan balances for a simple amortization chart."""
    validate(inputs)
    principal = inputs.house_price - inputs.down_payment
    payment = monthly_payment(principal, inputs.annual_interest_pct, inputs.loan_years)
    rate = inputs.annual_interest_pct / 100 / 12
    balance = principal
    rows = [{"Year": 0, "Remaining loan": round(balance, 2)}]
    for month in range(1, inputs.loan_years * 12 + 1):
        interest = balance * rate
        paid_principal = max(0, payment - interest)
        balance = max(0.0, balance - paid_principal)
        if month % 12 == 0:
            # Clamp the final payment's tiny floating point remainder.
            if month == inputs.loan_years * 12:
                balance = 0.0
            rows.append({"Year": month // 12, "Remaining loan": round(balance, 2)})
    return rows
