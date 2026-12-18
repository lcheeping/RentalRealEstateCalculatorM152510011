"""Interactive MAXD 5213 lab dashboard - Rental Real Estate Calculator.

Run from the Exercise_1 folder with:
    python -m streamlit run streamlit_app.py
"""

import csv
import io
from html import escape

import pandas as pd
import streamlit as st

from calculator import RentalInputs, calculate, yearly_loan_balances


st.set_page_config(
    page_title="Rental Real Estate Calculator | Exercise 1",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Infineon-inspired accents, avoiding red for normal interface elements.
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"], [data-testid="stApp"] {
        font-family: 'Source Sans 3', Arial, sans-serif;
    }
    [data-testid="stApp"] { background: #F8FBFA; }
    .block-container { max-width: 1250px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: #183D37; }
    .eyebrow { color: #0A8276; font-size: .78rem; font-weight: 800;
        letter-spacing: .11em; text-transform: uppercase; }
    .hero { border-radius: 18px; background: linear-gradient(112deg,#E0F3EF 0%,#F8FCFA 100%);
        border: 1px solid #C5E7DF; padding: 22px 27px; margin-bottom: 22px; }
    .hero h1 { margin: 6px 0; font-size: clamp(1.65rem, 3vw, 2.45rem); line-height: 1.13; }
    .hero p { color: #52635D; margin: 6px 0 0; }
    .section-kicker { font-size: .84rem; font-weight: 800; text-transform: uppercase;
        letter-spacing: .075em; color: #0A8276; margin: 4px 0 12px; }
    .card-grid { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 13px; }
    .result-card { border: 1px solid #DBE9E5; border-radius: 14px; padding: 15px 17px;
        background: white; min-width: 0; box-shadow: 0 3px 14px rgba(21, 76, 62, .025); }
    .result-card.highlight { background: #E3F5F0; border-color: #B8DEDA; }
    .result-card.caution { background: #FFF5E9; border-color: #FCD8AC; }
    .card-label { color: #576C65; font-size: .89rem; line-height: 1.25; }
    .card-value { color: #16463C; font-size: clamp(1.2rem, 2vw, 1.7rem);
        font-weight: 800; margin-top: 8px; overflow-wrap: anywhere; }
    .card-note { color: #5C6D66; font-size: .77rem; margin-top: 3px; }
    .result-card.caution .card-value { color: #9A5B0A; }
    .fineprint { color: #63736D; font-size: .84rem; line-height: 1.55; }
    div[data-testid="stForm"] { background: white; border-color: #DBE9E5;
        border-radius: 15px; padding: 16px; }
    div.stButton > button, div.stDownloadButton > button { border-radius: 9px; }
    @media(max-width: 600px) { .card-grid { grid-template-columns: 1fr; }
        .hero { padding: 18px; } .block-container { padding-top: 1rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULTS = dict(
    house_price=350_000.0,
    monthly_rent=2_200.0,
    down_payment=70_000.0,
    loan_years=30,
    annual_interest_pct=4.20,
    monthly_taxes=160.0,
)
EXAMPLE = dict(
    house_price=315_000.0,  # $265,000 borrowed in the lab's mortgage example
    monthly_rent=2_500.0,
    down_payment=50_000.0,
    loan_years=15,
    annual_interest_pct=4.32,
    monthly_taxes=200.0,
)


def use_preset(preset: dict) -> None:
    """Restore widgets and calculated values together."""
    for name, value in preset.items():
        st.session_state[name] = value
    st.session_state["calculated_inputs"] = dict(preset)


for name, value in DEFAULTS.items():
    if name not in st.session_state:
        st.session_state[name] = value
if "calculated_inputs" not in st.session_state:
    st.session_state["calculated_inputs"] = dict(DEFAULTS)

with st.sidebar:
    st.markdown("### Exercise 1")
    st.caption("MAXD 5213 | Applied Data Science")
    st.divider()
    currency_name = st.selectbox("Display currency", ["MYR (RM)", "USD ($)"], index=0)
    currency = "RM" if currency_name.startswith("MYR") else "$"
    st.markdown("**Quick scenarios**")
    st.button("Load lab mortgage example", use_container_width=True,
              on_click=use_preset, args=(EXAMPLE,))
    st.button("Reset to default values", use_container_width=True,
              on_click=use_preset, args=(DEFAULTS,))
    st.divider()
    st.caption("Change the six inputs, then choose Calculate. The result will update without reloading the site.")

st.markdown(
    '<div class="hero"><div class="eyebrow">MAXD 5213  ·  LAB EXERCISE</div>'
    '<h1>Rental Real Estate Calculator</h1>'
    '<p>Explore a rental property investment using six inputs and an interactive financial summary.</p>'
    '</div>', unsafe_allow_html=True,
)

left, right = st.columns([0.9, 1.25], gap="large")

with left:
    st.markdown('<div class="section-kicker">01  ·  Property & loan inputs</div>', unsafe_allow_html=True)
    with st.form("rental_form", clear_on_submit=False):
        st.number_input(f"House price ({currency})", min_value=0.0, step=10_000.0,
                        format="%.2f", key="house_price",
                        help="Total purchase price of the property.")
        st.number_input(f"Monthly rent ({currency})", min_value=0.0, step=100.0,
                        format="%.2f", key="monthly_rent",
                        help="Expected rental income per month.")
        st.number_input(f"Down payment ({currency})", min_value=0.0, step=5_000.0,
                        format="%.2f", key="down_payment",
                        help="Money paid upfront, not part of the bank loan.")
        a, b = st.columns(2)
        with a:
            st.number_input("Loan term (years)", min_value=1, max_value=50,
                            step=1, key="loan_years")
        with b:
            st.number_input("Annual interest (%)", min_value=0.0,
                            max_value=100.0, step=0.1, format="%.2f",
                            key="annual_interest_pct")
        st.number_input(f"Monthly taxes ({currency})", min_value=0.0, step=25.0,
                        format="%.2f", key="monthly_taxes",
                        help="Property taxes paid per month.")
        submitted = st.form_submit_button("Calculate rental returns →", type="primary",
                                          use_container_width=True)
    if submitted:
        st.session_state["calculated_inputs"] = {
            name: st.session_state[name] for name in DEFAULTS
        }
    st.caption("All money amounts must use the same currency. No currency conversion is performed.")

with right:
    st.markdown('<div class="section-kicker">02  ·  Investment results</div>', unsafe_allow_html=True)
    stored = RentalInputs(**st.session_state["calculated_inputs"])
    try:
        output = calculate(stored)
    except ValueError as error:
        st.error(str(error))
        st.info("Correct the values on the left and select Calculate again.")
        st.stop()

    def money(value: float) -> str:
        return f"{currency} {value:,.2f}"

    def result_card(label: str, value: str, note: str = "", kind: str = "") -> str:
        return (f'<div class="result-card {kind}">'
                f'<div class="card-label">{escape(label)}</div>'
                f'<div class="card-value">{escape(value)}</div>'
                f'<div class="card-note">{escape(note)}</div></div>')

    profit_style = "highlight" if output.annual_profit >= 0 else "caution"
    cards = [
        result_card("Annual profit", money(output.annual_profit),
                    "Rent minus mortgage and taxes", profit_style),
        result_card("Monthly mortgage", money(output.monthly_mortgage),
                    f"{stored.loan_years} year fixed-rate repayment", "highlight"),
        result_card("House price", money(output.house_price), "Purchase value"),
        result_card("Down payment", money(output.down_payment),
                    f"{output.down_payment_pct:,.2f}% of house price"),
        result_card("Principal (bank loan)", money(output.principal),
                    "House price − down payment"),
        result_card("Monthly rent-to-value", f"{output.monthly_rent_to_value_pct:.2f}%",
                    "Monthly rent ÷ house price × 100"),
        result_card("Annual gross rental", money(output.annual_gross_rental),
                    "Monthly rent × 12"),
        result_card("Monthly cash flow", money(output.monthly_cash_flow),
                    "Rent − mortgage − taxes (extra detail)"),
    ]
    st.markdown('<div class="card-grid">' + ''.join(cards) + '</div>', unsafe_allow_html=True)
    if output.annual_profit < 0:
        st.warning("This scenario has a negative annual profit after mortgage and taxes.")
    else:
        st.success("This scenario has a positive or break-even annual profit after mortgage and taxes.")

st.divider()
st.markdown('<div class="section-kicker">03  ·  Explore the numbers</div>', unsafe_allow_html=True)
col_chart, col_loan = st.columns([1, 1], gap="large")
with col_chart:
    st.subheader("Annual rental breakdown")
    breakdown = pd.DataFrame({
        "Category": ["Rental income", "Mortgage payments", "Property taxes", "Annual profit"],
        "Amount": [output.annual_gross_rental, output.annual_mortgage,
                   output.annual_taxes, output.annual_profit],
    }).set_index("Category")
    st.bar_chart(breakdown, color="#0A8276", height=290)
    st.caption("Profit can be below zero when annual costs exceed rental income.")
with col_loan:
    st.subheader("Remaining bank loan by year")
    balance_table = pd.DataFrame(yearly_loan_balances(stored)).set_index("Year")
    st.line_chart(balance_table, color="#0A8276", height=290)
    st.caption("Assumes a fixed interest rate and regular payments without early repayments.")

with st.expander("See formulas and calculation assumptions", expanded=False):
    st.markdown(
        """
        - **Principal** = house price − down payment.
        - **Down payment %** = down payment ÷ house price × 100.
        - **Monthly rent-to-value %** = monthly rent ÷ house price × 100.
        - **Annual gross rental** = monthly rent × 12.
        - **Monthly mortgage** = principal × monthly rate ÷ [1 − (1 + monthly rate)⁻⁽ʸᵉᵃʳˢ × ¹²⁾],
          where monthly rate = annual interest percentage ÷ 100 ÷ 12.
        - **0% interest**: monthly mortgage = principal ÷ (loan years × 12).
        - **Annual profit** = annual gross rental − 12 × (monthly mortgage + monthly taxes).

        This is an educational calculator following the lab's simplified definition of profit.
        It **does not** subtract insurance, maintenance, service charges, vacant months,
        management fees, initial purchase costs or income taxes.
        """
    )

buffer = io.StringIO()
writer = csv.writer(buffer)
writer.writerow(["Exercise 1 - Rental Real Estate Calculator", f"Currency: {currency}"])
writer.writerow(["Measure", "Value"])
for key, value in [
    ("House price", output.house_price),
    ("Monthly rent", stored.monthly_rent),
    ("Down payment", output.down_payment),
    ("Loan term (years)", stored.loan_years),
    ("Annual interest (%)", stored.annual_interest_pct),
    ("Monthly taxes", stored.monthly_taxes),
    ("Down payment (%)", output.down_payment_pct),
    ("Principal", output.principal),
    ("Monthly rent-to-value (%)", output.monthly_rent_to_value_pct),
    ("Annual gross rental", output.annual_gross_rental),
    ("Annual profit", output.annual_profit),
    ("Monthly mortgage", output.monthly_mortgage),
    ("Monthly cash flow", output.monthly_cash_flow),
]:
    writer.writerow([key, f"{value:.2f}"])
st.download_button("Download results (CSV)", data=buffer.getvalue(),
                   file_name="exercise_1_rental_results.csv", mime="text/csv")
st.markdown('<p class="fineprint">Educational example for MAXD 5213 · Rental Real Estate Calculator</p>',
            unsafe_allow_html=True)
