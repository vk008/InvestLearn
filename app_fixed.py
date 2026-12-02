
import streamlit as st
import pandas as pd
import plotly.express as px
from learning_content import COURSES
from gemini_learning import generate_questions
from auth import register_student, login_student, logout_student
from database import get_supabase
from portfolio import get_or_create_portfolio

# NEW: Integrated simulated market-data module
from market_data import (
    get_market_data,
    get_stock_quote,
    get_historical_data,
    get_stock_list
)


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="InvestLearn | Investment Lab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. APPLICATION DESIGN
# ============================================================

st.markdown("""
<style>
.main {
    background-color: #F5F7FB;
}

[data-testid="stSidebar"] {
    background-color: #101C32;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.brand {
    font-size: 28px;
    font-weight: 800;
    color: white;
    padding: 12px 0;
}

.subbrand {
    color: #AAB8CF;
    font-size: 12px;
}

div.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. CONFIGURATION
# ============================================================

INITIAL_VIRTUAL_CAPITAL = 100000.0


# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def money(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"


def get_user_value(user, key, default=None):
    if isinstance(user, dict):
        return user.get(key, default)

    return getattr(user, key, default)


def get_user_metadata(user):
    metadata = get_user_value(
        user, "user_metadata", {}
    ) or {}

    return metadata if isinstance(metadata, dict) else {}


def show_database_error(message, error):
    st.error(message)

    with st.expander("Technical details"):
        st.code(str(error))


# ============================================================
# 5. MARKET DATA INTEGRATION
# ============================================================

@st.cache_data(ttl=60)
def load_market_data():

    df = get_market_data()

    if df is None or df.empty:
        return pd.DataFrame()

    return df


def get_market_dictionary():

    df = load_market_data()

    market = {}

    for _, row in df.iterrows():

        symbol = str(row["Symbol"]).upper()

        market[symbol] = {
            "name": row["Company"],
            "sector": row["Sector"],
            "price": float(row["Price"]),
            "previous_close": float(row["Previous Close"]),
            "change": float(row["Change"]),
            "change_percent": float(row["Change %"])
        }

    return market


MARKET = get_market_dictionary()


if not MARKET:
    st.error(
        "Market data could not be loaded. "
        "Check your market_data.py module."
    )
    st.stop()


# ============================================================
# 6. AUTHENTICATION SESSION
# ============================================================

if "student" not in st.session_state:
    st.session_state.student = None


# ============================================================
# 7. REGISTRATION AND LOGIN
# ============================================================

def render_authentication():

    st.title("📈 InvestLearn")

    st.subheader("Student Registration & Login")

    st.caption(
        "Your financial learning journey starts here."
    )

    registration_tab, login_tab = st.tabs([
        "Student Registration",
        "Student Login"
    ])

    # --------------------------------------------------------
    # REGISTRATION
    # --------------------------------------------------------

    with registration_tab:

        st.subheader("Create Student Account")

        with st.form("registration_form"):

            full_name = st.text_input("Full Name")

            student_id = st.text_input("Student ID")

            email = st.text_input("Email")

            password = st.text_input(
                "Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_clicked = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

        if register_clicked:

            if not all([
                full_name.strip(),
                student_id.strip(),
                email.strip(),
                password,
                confirm_password
            ]):

                st.error("Please complete all fields.")

            elif password != confirm_password:

                st.error("Passwords do not match.")

            elif len(password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                success, response = register_student(
                    full_name.strip(),
                    student_id.strip(),
                    email.strip().lower(),
                    password
                )

                if success:

                    st.success(
                        "Registration submitted successfully."
                    )

                    st.info(
                        "Verify your email if Supabase email "
                        "confirmation is enabled."
                    )

                else:

                    st.error(
                        f"Registration failed: {response}"
                    )

    # --------------------------------------------------------
    # LOGIN
    # --------------------------------------------------------

    with login_tab:

        st.subheader("Student Login")

        with st.form("login_form"):

            login_email = st.text_input(
                "Email",
                key="login_email"
            )

            login_password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            login_clicked = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_clicked:

            if not login_email.strip() or not login_password:

                st.error("Enter email and password.")

            else:

                success, response = login_student(
                    login_email.strip().lower(),
                    login_password
                )

                if success:

                    user = get_user_value(
                        response, "user"
                    )

                    if user is None:

                        st.error(
                            "User information was not returned."
                        )

                    else:

                        st.session_state.student = user
                        st.rerun()

                else:

                    st.error(
                        f"Login failed: {response}"
                    )


# ============================================================
# 8. AUTHENTICATION CHECK
# ============================================================

if st.session_state.student is None:

    render_authentication()

    st.stop()


# ============================================================
# 9. CONNECT TO SUPABASE
# ============================================================

student = st.session_state.student

user_id = get_user_value(student, "id")

student_email = (
    get_user_value(student, "email", "") or ""
)

student_metadata = get_user_metadata(student)

if not user_id:

    st.error("Student ID could not be retrieved.")

    st.session_state.clear()

    st.stop()


try:

    supabase = get_supabase()

except Exception as exc:

    show_database_error(
        "Could not connect to Supabase.",
        exc
    )

    st.stop()


# ============================================================
# 10. STUDENT PROFILE
# ============================================================

student_code = str(
    student_metadata.get("student_id")
    or str(user_id)[:8]
)

student_name = str(
    student_metadata.get("full_name")
    or student_email
    or "Student"
)


try:

    profile_result = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not profile_result.data:

        profile_payload = {
            "id": user_id,
            "student_id": student_code,
            "full_name": student_name,
            "email": student_email,
            "research_group": "Unassigned",
            "role": "student"
        }

        supabase.table("profiles").insert(
            profile_payload
        ).execute()

    else:

        saved_profile = profile_result.data[0]

        student_code = (
            saved_profile.get("student_id")
            or student_code
        )

        student_name = (
            saved_profile.get("full_name")
            or student_name
        )

except Exception as exc:

    show_database_error(
        "Login succeeded, but profile setup failed.",
        exc
    )


# ============================================================
# 11. INITIALIZE VIRTUAL PORTFOLIO
# ============================================================

try:

    portfolio_ok, portfolio_result = (
        get_or_create_portfolio(
            user_id,
            INITIAL_VIRTUAL_CAPITAL
        )
    )

    if not portfolio_ok:

        show_database_error(
            "Portfolio initialization failed.",
            portfolio_result
        )

        st.stop()

    portfolio_response = (
        supabase.table("portfolios")
        .select("*")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if not portfolio_response.data:

        st.error("Portfolio record was not found.")

        st.stop()

    portfolio_data = portfolio_response.data[0]

    portfolio_id = portfolio_data["id"]

    initial_capital = float(
        portfolio_data["initial_capital"]
    )

    available_cash = float(
        portfolio_data["available_cash"]
    )

except Exception as exc:

    show_database_error(
        "Could not load your virtual portfolio.",
        exc
    )

    st.stop()


# ============================================================
# 12. LOAD STUDENT RECORDS
# ============================================================

try:

    holdings_response = (
        supabase.table("holdings")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )

    holdings_rows = holdings_response.data or []

    transactions_response = (
        supabase.table("transactions")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    transaction_rows = (
        transactions_response.data or []
    )

    decisions_response = (
        supabase.table("decision_logs")
        .select("*")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )

    decision_rows = (
        decisions_response.data or []
    )

except Exception as exc:

    show_database_error(
        "Could not load student investment records.",
        exc
    )

    st.stop()


# ============================================================
# 13. PORTFOLIO CALCULATIONS
# ============================================================

def calculate_portfolio():

    invested_amount = 0.0

    current_market_value = 0.0

    holdings_by_symbol = {}

    for row in holdings_rows:

        symbol = str(
            row.get("symbol", "")
        ).upper()

        quantity = int(
            row.get("quantity", 0) or 0
        )

        average_price = float(
            row.get("average_price", 0) or 0
        )

        if quantity <= 0:
            continue

        holdings_by_symbol[symbol] = {
            "quantity": quantity,
            "average_price": average_price
        }

        current_price = MARKET.get(
            symbol, {}
        ).get(
            "price",
            average_price
        )

        invested_amount += (
            quantity * average_price
        )

        current_market_value += (
            quantity * current_price
        )

    total_portfolio_value = (
        available_cash + current_market_value
    )

    unrealized_pnl = (
        current_market_value - invested_amount
    )

    total_pnl = (
        total_portfolio_value - initial_capital
    )

    total_return = (
        (total_pnl / initial_capital) * 100
        if initial_capital > 0
        else 0.0
    )

    return (
        holdings_by_symbol,
        invested_amount,
        current_market_value,
        total_portfolio_value,
        unrealized_pnl,
        total_pnl,
        total_return
    )


(
    holdings,
    invested,
    market_value,
    total_value,
    unrealized_pnl,
    total_pnl,
    total_return
) = calculate_portfolio()

# ============================================================
# PORTFOLIO ANALYTICS HELPERS
# ============================================================

SECTOR_MAP = {
    "RELIANCE": "Energy",
    "TCS": "IT",
    "INFY": "IT",
    "HDFCBANK": "Banking",
    "ICICIBANK": "Banking",
    "SBIN": "Banking",
    "ITC": "FMCG",
    "BHARTIARTL": "Telecom"
}


def calculate_realized_pnl(transactions):
    """
    Calculate realized profit/loss using weighted
    average purchase cost for each stock.
    """

    if not transactions:
        return 0.0

    df = pd.DataFrame(transactions)

    required = [
        "transaction_type",
        "symbol",
        "quantity",
        "execution_price"
    ]

    if not all(col in df.columns for col in required):
        return 0.0

    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(
            df["created_at"],
            errors="coerce",
            utc=True
        )

        df = df.sort_values(
            "created_at",
            na_position="first"
        )

    positions = {}
    realized_pnl = 0.0

    for row in df.to_dict("records"):

        action = str(
            row["transaction_type"]
        ).upper()

        symbol = str(
            row["symbol"]
        ).upper()

        quantity = int(row["quantity"])
        price = float(row["execution_price"])

        if quantity <= 0:
            continue

        if action == "BUY":

            existing = positions.get(
                symbol,
                {
                    "quantity": 0,
                    "average_price": 0.0
                }
            )

            old_quantity = existing["quantity"]
            old_average = existing["average_price"]

            new_quantity = old_quantity + quantity

            new_average = (
                old_quantity * old_average
                + quantity * price
            ) / new_quantity

            positions[symbol] = {
                "quantity": new_quantity,
                "average_price": new_average
            }

        elif action == "SELL":

            existing = positions.get(symbol)

            if not existing:
                continue

            available_quantity = existing["quantity"]

            sold_quantity = min(
                quantity,
                available_quantity
            )

            average_cost = existing["average_price"]

            realized_pnl += (
                price - average_cost
            ) * sold_quantity

            remaining = (
                available_quantity - sold_quantity
            )

            if remaining > 0:

                positions[symbol]["quantity"] = remaining

            else:

                positions.pop(symbol, None)

    return round(realized_pnl, 2)


def build_analytics_dataframe(holdings):

    rows = []

    for symbol, item in holdings.items():

        quantity = int(item["quantity"])

        average_price = float(
            item["average_price"]
        )

        market_info = MARKET.get(symbol, {})

        current_price = float(
            market_info.get(
                "price",
                average_price
            )
        )

        market_value = quantity * current_price

        invested_value = quantity * average_price

        unrealized = market_value - invested_value

        rows.append({
            "Symbol": symbol,
            "Company": market_info.get(
                "name",
                symbol
            ),
            "Sector": SECTOR_MAP.get(
                symbol,
                "Other"
            ),
            "Quantity": quantity,
            "Average Cost": average_price,
            "Current Price": current_price,
            "Invested Value": invested_value,
            "Market Value": market_value,
            "Unrealized P&L": unrealized,
            "Return %": (
                unrealized / invested_value * 100
                if invested_value > 0 else 0
            )
        })

    return pd.DataFrame(rows)


# ============================================================
# 14. VIRTUAL TRADING FUNCTION
# ============================================================

def execute_trade(
    symbol,
    action,
    quantity,
    reason
):

    symbol = symbol.upper()

    if symbol not in MARKET:

        return False, "Stock is not available."

    if action not in ("BUY", "SELL"):

        return False, "Invalid transaction type."

    if quantity <= 0:

        return False, "Quantity must be greater than zero."

    # Use integrated market-data module
    quote = get_stock_quote(symbol)

    if quote is None:

        return False, "Could not retrieve stock quote."

    price = float(quote["Price"])

    try:

        response = supabase.rpc(
            "execute_virtual_trade",
            {
                "p_symbol": symbol,
                "p_action": action,
                "p_quantity": int(quantity),
                "p_price": price,
                "p_reason": reason
            }
        ).execute()

        result = response.data

        if isinstance(result, list) and result:
            result = result[0]

        if isinstance(result, dict):

            if result.get("success") is False:

                return (
                    False,
                    result.get(
                        "message",
                        "Trade was rejected."
                    )
                )

            return (
                True,
                result.get(
                    "message",
                    f"{action} order completed."
                )
            )

        return True, f"{action} order completed."

    except Exception as exc:

        return (
            False,
            f"Virtual trade failed: {exc}"
        )


# ============================================================
# 15. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">📈 InvestLearn</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subbrand">INVESTMENT LEARNING LAB</div>',
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Market Watch",
            "Virtual Trading",
            "My Portfolio",
            "Portfolio Analytics",
            "Transaction Ledger",
            "Learning Center",
            "Research Panel"
        ]
    )

    st.divider()

    st.markdown("**STUDENT ACCOUNT**")

    st.write(student_name)

    st.caption(student_email)

    st.caption(f"Student ID: {student_code}")

    st.caption("Virtual trading environment")

    st.divider()

    st.caption("VIRTUAL CAPITAL")

    st.write(money(initial_capital))

    if st.button(
        "Logout",
        use_container_width=True
    ):

        try:

            logout_student()

        finally:

            st.session_state.clear()

            st.rerun()

    st.divider()

    st.caption("InvestLearn | MVP")


# ============================================================
# 16. DASHBOARD
# ============================================================

if page == "Dashboard":

    st.title("Investment Dashboard")

    st.caption(
        "Monitor your virtual investments and financial learning journey."
    )

    st.success(
        "Virtual investment environment | No real money involved"
    )

    st.info(
        "Market prices are simulated demonstration data, "
        "not live NSE market quotes."
    )

    # PORTFOLIO SUMMARY

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Portfolio Value",
        money(total_value)
    )

    c2.metric(
        "Invested Amount",
        money(invested)
    )

    c3.metric(
        "Total P&L",
        money(total_pnl),
        f"{total_return:.2f}%"
    )

    c4.metric(
        "Available Cash",
        money(available_cash)
    )

    st.divider()

    left, right = st.columns([1.6, 1])

    # RECENT TRANSACTIONS

    with left:

        st.subheader("Recent Transaction Activity")

        if transaction_rows:

            history = pd.DataFrame(transaction_rows)

            display_columns = [
                column
                for column in [
                    "created_at",
                    "symbol",
                    "transaction_type",
                    "quantity",
                    "execution_price",
                    "total_value"
                ]
                if column in history.columns
            ]

            st.dataframe(
                history[display_columns].head(10),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Your transaction activity will appear "
                "after your first trade."
            )

    # ASSET ALLOCATION

    with right:

        st.subheader("Asset Allocation")

        if holdings:

            allocation = pd.DataFrame([
                {
                    "Stock": symbol,
                    "Value": (
                        item["quantity"]
                        * MARKET.get(
                            symbol, {}
                        ).get(
                            "price",
                            item["average_price"]
                        )
                    )
                }
                for symbol, item in holdings.items()
            ])

            fig = px.pie(
                allocation,
                names="Stock",
                values="Value",
                hole=0.55
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No active holdings yet.")

    # MARKET OVERVIEW

    st.divider()

    st.subheader("Indian Market Overview")

    market_df = load_market_data()

    st.dataframe(
        market_df,
        use_container_width=True,
        hide_index=True
    )

    if st.button("Refresh Market Data"):

        load_market_data.clear()

        st.rerun()


# ============================================================
# 17. MARKET WATCH
# ============================================================

elif page == "Market Watch":

    st.title("📈 Indian Market Watch")

    st.caption(
        "Explore simulated Indian equity market prices, "
        "sector information and historical price movements."
    )

    st.warning(
        "Educational simulation only. These prices are "
        "not live exchange quotes."
    )

    # REFRESH MARKET DATA

    col_refresh, col_date = st.columns([1, 3])

    with col_refresh:

        if st.button("🔄 Refresh Market"):

            load_market_data.clear()

            st.rerun()

    with col_date:

        st.caption(
            "Market prices are generated for the current date."
        )

    market_df = load_market_data()

    if market_df.empty:

        st.error("Market data is unavailable.")

        st.stop()

    # MARKET SUMMARY

    gainers = market_df[
        market_df["Change %"] > 0
    ]

    losers = market_df[
        market_df["Change %"] < 0
    ]

    best_stock = market_df.loc[
        market_df["Change %"].idxmax()
    ]

    worst_stock = market_df.loc[
        market_df["Change %"].idxmin()
    ]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Stocks Available",
        len(market_df)
    )

    c2.metric(
        "Market Gainers",
        len(gainers)
    )

    c3.metric(
        "Market Losers",
        len(losers)
    )

    c4.metric(
        "Top Performer",
        best_stock["Symbol"],
        f"{best_stock['Change %']:+.2f}%"
    )

    st.divider()

    # STOCK SEARCH AND FILTER

    st.subheader("Explore Stocks")

    search_col, sector_col = st.columns(2)

    with search_col:

        search_text = st.text_input(
            "Search company or symbol",
            placeholder="Example: RELIANCE"
        )

    with sector_col:

        sectors = [
            "All Sectors"
        ] + sorted(
            market_df["Sector"].dropna().unique().tolist()
        )

        selected_sector = st.selectbox(
            "Filter by Sector",
            sectors
        )

    filtered_df = market_df.copy()

    if search_text.strip():

        query = search_text.strip().lower()

        filtered_df = filtered_df[
            filtered_df["Symbol"].str.lower().str.contains(
                query, na=False
            )
            |
            filtered_df["Company"].str.lower().str.contains(
                query, na=False
            )
        ]

    if selected_sector != "All Sectors":

        filtered_df = filtered_df[
            filtered_df["Sector"] == selected_sector
        ]

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Price": st.column_config.NumberColumn(
                "Price (₹)",
                format="₹%.2f"
            ),
            "Previous Close": st.column_config.NumberColumn(
                "Previous Close (₹)",
                format="₹%.2f"
            ),
            "Change": st.column_config.NumberColumn(
                "Change (₹)",
                format="₹%.2f"
            ),
            "Change %": st.column_config.NumberColumn(
                "Change (%)",
                format="%.2f%%"
            )
        }
    )

    st.divider()

    # TOP GAINERS AND LOSERS

    st.subheader("Market Performance")

    gain_col, loss_col = st.columns(2)

    with gain_col:

        st.markdown("#### 🟢 Top Gainers")

        top_gainers = market_df.sort_values(
            "Change %",
            ascending=False
        ).head(5)

        st.dataframe(
            top_gainers[
                ["Symbol", "Company", "Price", "Change %"]
            ],
            use_container_width=True,
            hide_index=True
        )

    with loss_col:

        st.markdown("#### 🔴 Top Losers")

        top_losers = market_df.sort_values(
            "Change %",
            ascending=True
        ).head(5)

        st.dataframe(
            top_losers[
                ["Symbol", "Company", "Price", "Change %"]
            ],
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # INDIVIDUAL STOCK ANALYSIS

    st.subheader("Individual Stock Analysis")

    selected_symbol = st.selectbox(
        "Select a stock for detailed analysis",
        get_stock_list(),
        format_func=lambda x: (
            f"{x} - {MARKET[x]['name']}"
        )
    )

    quote = get_stock_quote(selected_symbol)

    if quote:

        q1, q2, q3, q4 = st.columns(4)

        q1.metric(
            "Current Price",
            money(quote["Price"])
        )

        q2.metric(
            "Previous Close",
            money(quote["Previous Close"])
        )

        q3.metric(
            "Price Change",
            money(quote["Change"]),
            f"{quote['Change %']:+.2f}%"
        )

        q4.metric(
            "Sector",
            quote["Sector"]
        )

        # HISTORICAL CHART

        st.markdown("#### Historical Price Movement")

        chart_days = st.selectbox(
            "Historical period",
            [7, 15, 30],
            index=2,
            format_func=lambda x: f"Last {x} days"
        )

        historical_df = get_historical_data(
            selected_symbol,
            days=chart_days
        )

        if not historical_df.empty:

            fig = px.line(
                historical_df,
                x="Date",
                y="Price",
                title=(
                    f"{selected_symbol} - "
                    f"{chart_days} Day Price History"
                ),
                markers=True
            )

            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Price (₹)",
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("Historical data is unavailable.")

    st.caption(
        "All market prices and historical records in this "
        "module are simulated for educational purposes."
    )


# ============================================================
# 18. VIRTUAL TRADING TERMINAL
# ============================================================

elif page == "Virtual Trading":

    st.title("Virtual Trading Terminal")

    st.caption(
        "Practise investing without using real money."
    )

    st.metric(
        "Available Virtual Cash",
        money(available_cash)
    )

    st.warning(
        "Orders use simulated market prices. "
        "No real exchange orders are placed."
    )

    with st.form("trade_form"):

        symbol = st.selectbox(
            "Select Stock",
            get_stock_list(),
            format_func=lambda x: (
                f"{x} - {MARKET[x]['name']}"
            )
        )

        selected_quote = get_stock_quote(symbol)

        current_price = float(
            selected_quote["Price"]
        )

        st.write(
            f"**Company:** {MARKET[symbol]['name']}"
        )

        st.write(
            f"**Sector:** {MARKET[symbol]['sector']}"
        )

        st.metric(
            "Current Simulated Price",
            money(current_price),
            f"{selected_quote['Change %']:+.2f}%"
        )

        action = st.radio(
            "Transaction Type",
            ["BUY", "SELL"],
            horizontal=True
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            max_value=10000,
            value=1,
            step=1
        )

        reason = st.selectbox(
            "Reason for investment decision",
            [
                "Company fundamentals",
                "Price movement",
                "News",
                "Diversification",
                "AI learning suggestion",
                "Personal judgment",
                "Other"
            ]
        )

        estimated_value = (
            quantity * current_price
        )

        st.write(
            f"**Estimated Order Value:** "
            f"{money(estimated_value)}"
        )

        submitted = st.form_submit_button(
            "Execute Virtual Trade",
            use_container_width=True
        )

    if submitted:

        success, message = execute_trade(
            symbol,
            action,
            int(quantity),
            reason
        )

        if success:

            st.success(message)

            st.rerun()

        else:

            st.error(message)


# ============================================================
# 19. MY PORTFOLIO
# ============================================================

elif page == "My Portfolio":

    st.title("My Investment Portfolio")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Portfolio Value",
        money(total_value)
    )

    c2.metric(
        "Invested Amount",
        money(invested)
    )

    c3.metric(
        "Available Cash",
        money(available_cash)
    )

    st.metric(
        "Unrealized P&L",
        money(unrealized_pnl)
    )

    st.metric(
        "Overall Return",
        f"{total_return:.2f}%"
    )

    if holdings:

        rows = []

        for symbol, item in holdings.items():

            quote = get_stock_quote(symbol)

            price = (
                float(quote["Price"])
                if quote
                else item["average_price"]
            )

            quantity = item["quantity"]

            average_price = item["average_price"]

            rows.append({
                "Symbol": symbol,
                "Company": MARKET.get(
                    symbol, {}
                ).get("name", symbol),
                "Quantity": quantity,
                "Average Cost": average_price,
                "Current Price": price,
                "Market Value": quantity * price,
                "Unrealized P&L": (
                    price - average_price
                ) * quantity
            })

        holdings_df = pd.DataFrame(rows)

        st.dataframe(
            holdings_df.style.format({
                "Average Cost": "₹{:,.2f}",
                "Current Price": "₹{:,.2f}",
                "Market Value": "₹{:,.2f}",
                "Unrealized P&L": "₹{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No stocks in your portfolio. "
            "Visit Virtual Trading to buy shares."
        )


# ============================================================
# PORTFOLIO ANALYTICS
# ============================================================

elif page == "Portfolio Analytics":

    st.title("Portfolio Analytics")

    st.caption(
        "Analyse your virtual investment performance, "
        "profitability and portfolio diversification."
    )

    st.info(
        "Analytics are based on your Supabase transaction "
        "history and illustrative demonstration market prices."
    )

    # --------------------------------------------------------
    # CALCULATE ANALYTICS
    # --------------------------------------------------------

    analytics_df = build_analytics_dataframe(holdings)

    realized_pnl = calculate_realized_pnl(
        transaction_rows
    )

    total_invested = invested

    total_market_value = market_value

    total_portfolio_value = total_value

    portfolio_profit = total_pnl

    portfolio_return = total_return

    # --------------------------------------------------------
    # KEY PERFORMANCE INDICATORS
    # --------------------------------------------------------

    st.subheader("Portfolio Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Portfolio Value",
        money(total_portfolio_value)
    )

    c2.metric(
        "Total Invested",
        money(total_invested)
    )

    c3.metric(
        "Total P&L",
        money(portfolio_profit),
        f"{portfolio_return:.2f}%"
    )

    c4.metric(
        "Available Cash",
        money(available_cash)
    )

    st.divider()

    # --------------------------------------------------------
    # REALIZED AND UNREALIZED P&L
    # --------------------------------------------------------

    st.subheader("Profit & Loss Analysis")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Realized P&L",
        money(realized_pnl)
    )

    col2.metric(
        "Unrealized P&L",
        money(unrealized_pnl)
    )

    col3.metric(
        "Total Return",
        f"{portfolio_return:.2f}%"
    )

    st.caption(
        "Realized P&L is calculated using weighted average "
        "purchase cost. Unrealized P&L represents the "
        "current estimated gain or loss on open holdings."
    )

    st.divider()

    # --------------------------------------------------------
    # INDIVIDUAL STOCK PERFORMANCE
    # --------------------------------------------------------

    st.subheader("Individual Stock Performance")

    if not analytics_df.empty:

        display_df = analytics_df.copy()

        st.dataframe(
            display_df.style.format({
                "Average Cost": "₹{:,.2f}",
                "Current Price": "₹{:,.2f}",
                "Invested Value": "₹{:,.2f}",
                "Market Value": "₹{:,.2f}",
                "Unrealized P&L": "₹{:,.2f}",
                "Return %": "{:.2f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No active holdings available. "
            "Start virtual trading to generate portfolio analytics."
        )

    st.divider()

    # --------------------------------------------------------
    # ASSET ALLOCATION
    # --------------------------------------------------------

    st.subheader("Portfolio Allocation")

    if not analytics_df.empty:

        left, right = st.columns(2)

        with left:

            st.markdown("**Stock-wise Allocation**")

            fig = px.pie(
                analytics_df,
                names="Symbol",
                values="Market Value",
                hole=0.45,
                title="Allocation by Stock"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.markdown("**Sector-wise Allocation**")

            sector_df = (
                analytics_df
                .groupby("Sector", as_index=False)
                ["Market Value"]
                .sum()
            )

            fig = px.pie(
                sector_df,
                names="Sector",
                values="Market Value",
                hole=0.45,
                title="Allocation by Sector"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info("Allocation charts will appear after your first purchase.")

    st.divider()

    # --------------------------------------------------------
    # DIVERSIFICATION AND CONCENTRATION
    # --------------------------------------------------------

    st.subheader("Portfolio Risk & Diversification")

    if not analytics_df.empty and total_market_value > 0:

        weights = (
            analytics_df["Market Value"]
            / total_market_value
        )

        hhi = float((weights ** 2).sum())

        diversification_score = (
            1 - hhi
        ) * 100

        highest_weight = float(
            weights.max() * 100
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Diversification Indicator",
            f"{diversification_score:.2f}/100"
        )

        col2.metric(
            "Largest Stock Exposure",
            f"{highest_weight:.2f}%"
        )

        col3.metric(
            "Number of Active Stocks",
            len(analytics_df)
        )

        st.caption(
            "The diversification indicator is an educational "
            "HHI-based measure. A higher score indicates a "
            "more evenly distributed portfolio. It does not "
            "measure all forms of investment risk."
        )

        if highest_weight > 60:

            st.warning(
                "Your portfolio has high concentration "
                "in one stock. Study the impact of "
                "concentration risk."
            )

        else:

            st.success(
                "Your portfolio does not have a single "
                "stock representing more than 60% "
                "of its market value."
            )

    else:

        st.info(
            "Diversification analysis requires active holdings."
        )

    st.divider()

    # --------------------------------------------------------
    # STOCK PROFITABILITY CHART
    # --------------------------------------------------------

    st.subheader("Stock-wise Profit & Loss")

    if not analytics_df.empty:

        fig = px.bar(
            analytics_df,
            x="Symbol",
            y="Unrealized P&L",
            color="Unrealized P&L",
            title="Unrealized Profit / Loss by Stock",
            text_auto=".2f"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # PORTFOLIO SUMMARY
    # --------------------------------------------------------

    st.divider()

    st.subheader("Portfolio Summary")

    summary = pd.DataFrame([
        {
            "Metric": "Initial Capital",
            "Value": initial_capital
        },
        {
            "Metric": "Available Cash",
            "Value": available_cash
        },
        {
            "Metric": "Total Invested",
            "Value": total_invested
        },
        {
            "Metric": "Current Market Value",
            "Value": total_market_value
        },
        {
            "Metric": "Realized P&L",
            "Value": realized_pnl
        },
        {
            "Metric": "Unrealized P&L",
            "Value": unrealized_pnl
        },
        {
            "Metric": "Total Portfolio P&L",
            "Value": portfolio_profit
        },
        {
            "Metric": "Total Portfolio Return (%)",
            "Value": portfolio_return
        }
    ])

    st.dataframe(
        summary.style.format({
            "Value": lambda x: (
                f"{x:.2f}%"
                if "Return" in str(summary.loc[
                    summary["Value"] == x,
                    "Metric"
                ].iloc[0])
                else money(x)
            )
        }),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "InvestLearn Portfolio Analytics | "
        "Virtual investment environment | "
        "Demonstration market prices"
    )

elif page == "Transaction Ledger":

    st.title("Transaction Ledger")

    st.caption(
        "Complete record of your simulated investment activity."
    )

    if transaction_rows:

        ledger_df = pd.DataFrame(transaction_rows)

        st.metric(
            "Total Transactions",
            len(ledger_df)
        )

        display_order = [
            "created_at",
            "transaction_type",
            "symbol",
            "quantity",
            "execution_price",
            "total_value",
            "investment_reason"
        ]

        display_columns = [
            column
            for column in display_order
            if column in ledger_df.columns
        ]

        st.dataframe(
            ledger_df[display_columns],
            use_container_width=True,
            hide_index=True
        )

        csv_data = ledger_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download Transaction Ledger",
            data=csv_data,
            file_name="investlearn_ledger.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No transactions have been recorded yet."
        )


# ============================================================
# 21. FINANCIAL LEARNING CENTER
# ============================================================

from learning_content import COURSES
from gemini_learning import generate_questions


def get_course_material(course_ids):

    material = []

    for course_id in course_ids:

        course = COURSES[course_id]

        material.append(
            f"\nCOURSE: {course['title']}\n"
        )

        for lesson in course["lessons"]:

            material.append(
                f"\n{lesson['heading']}\n"
                f"{lesson['content']}\n"
            )

    return "\n".join(material)


def save_lesson_completion(
    course_id,
    course_title
):

    existing = (
        supabase.table("learning_progress")
        .select("*")
        .eq("user_id", user_id)
        .eq("module_id", course_id)
        .limit(1)
        .execute()
    )

    old = (
        existing.data[0]
        if existing.data
        else {}
    )

    payload = {
        "user_id": user_id,
        "module_id": course_id,
        "module_name": course_title,
        "module_title": course_title,
        "lesson_completed": True,
        "quiz_best_score": old.get("quiz_best_score", 0),
        "quiz_attempts": old.get("quiz_attempts", 0),
        "updated_at": pd.Timestamp.now(tz="UTC").isoformat()
    }

    supabase.table("learning_progress").upsert(
        payload,
        on_conflict="user_id,module_id"
    ).execute()


def save_assessment_result(
    assessment_type,
    module_id,
    questions,
    answers,
    score,
    correct_count,
    passed
):

    existing_attempts = (
        supabase.table("quiz_attempts")
        .select("id")
        .eq("user_id", user_id)
        .eq("assessment_type", assessment_type)
        .execute()
    )

    attempt_number = len(existing_attempts.data or []) + 1

    payload = {
        "user_id": user_id,
        "assessment_type": assessment_type,
        "module_id": module_id,
        "questions": questions,
        "submitted_answers": answers,
        "score": score,
        "total_questions": len(questions),
        "correct_answers": correct_count,
        "passed": passed
    }

    supabase.table("quiz_attempts").insert(
        payload
    ).execute()

    if assessment_type == "topic_quiz":

        existing = (
            supabase.table("learning_progress")
            .select("*")
            .eq("user_id", user_id)
            .eq("module_id", module_id)
            .limit(1)
            .execute()
        )

        old = (
            existing.data[0]
            if existing.data
            else {}
        )

        best_score = max(
            float(old.get("quiz_best_score") or 0),
            score
        )

        progress_payload = {
            "user_id": user_id,
            "module_id": module_id,
            "module_name": COURSES[module_id]["title"],
            "module_title": COURSES[module_id]["title"],
            "lesson_completed": bool(
                old.get("lesson_completed", False)
            ),
            "quiz_best_score": best_score,
            "quiz_attempts": int(
                old.get("quiz_attempts") or 0
            ) + 1,
            "updated_at": pd.Timestamp.now(tz="UTC").isoformat()
        }

        supabase.table("learning_progress").upsert(
            progress_payload,
            on_conflict="user_id,module_id"
        ).execute()

    return attempt_number


def display_assessment_results(
    questions,
    answers,
    score,
    correct_count,
    pass_mark
):

    st.divider()

    st.subheader("Your Assessment Results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Your Score",
        f"{score:.1f}%"
    )

    col2.metric(
        "Correct Answers",
        f"{correct_count}/{len(questions)}"
    )

    col3.metric(
        "Passing Score",
        f"{pass_mark}%"
    )

    if score >= pass_mark:
        st.success("Congratulations! You passed this assessment.")
    else:
        st.warning(
            "You did not reach the passing score. "
            "Review the lesson and try again."
        )

    st.subheader("Answer Review")

    for index, question in enumerate(questions):

        selected = answers.get(str(index), "")
        correct = question["correct_answer"]

        with st.expander(
            f"Question {index + 1}: {question['question']}"
        ):

            st.write(
                f"Your answer: {selected or 'Not answered'}"
            )

            st.write(
                f"Correct answer: {correct}"
            )

            st.write(
                f"Explanation: {question['explanation']}"
            )


if page == "Learning Center":

    st.title("Financial Learning Center")
    st.caption(
        "Study financial concepts, take AI-generated quizzes "
        "and evaluate your investment knowledge."
    )

    # Load this student's learning progress.
    progress_response = (
        supabase.table("learning_progress")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )
    progress_rows = progress_response.data or []
    progress_by_module = {
        row["module_id"]: row for row in progress_rows
    }
    completed_courses = [
        course_id
        for course_id in COURSES
        if progress_by_module.get(course_id, {}).get(
            "lesson_completed", False
        )
    ]

    # LEARNING OVERVIEW
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Courses", len(COURSES))
    col2.metric("Courses Completed", len(completed_courses))
    progress_pct = (
        len(completed_courses) / len(COURSES) * 100
        if COURSES else 0
    )
    col3.metric("Learning Progress", f"{progress_pct:.0f}%")
    st.progress(progress_pct / 100 if COURSES else 0)
    st.divider()

    # COURSE SELECTION
    course_ids = list(COURSES.keys())
    course_labels = {
        course_id: COURSES[course_id]["title"]
        for course_id in course_ids
    }
    selected_course = st.selectbox(
        "Select a course",
        course_ids,
        format_func=lambda x: course_labels[x]
    )
    course = COURSES[selected_course]
    saved_progress = progress_by_module.get(selected_course, {})

    st.header(course["title"])
    st.write(course["description"])
    if saved_progress.get("lesson_completed", False):
        st.success("You have completed this course.")
    else:
        st.info(
            "Study the lessons below and mark the course "
            "as completed when you are ready."
        )

    # DISPLAY LESSONS
    st.subheader("Course Lessons")
    for lesson in course["lessons"]:
        with st.expander(lesson["heading"], expanded=True):
            st.markdown(lesson["content"])

    if not saved_progress.get("lesson_completed", False):
        if st.button(
            "Mark Course as Completed",
            type="primary",
            key=f"complete_{selected_course}"
        ):
            try:
                save_lesson_completion(selected_course, course["title"])
                st.success("Course completion saved.")
                st.rerun()
            except Exception as exc:
                st.error(f"Could not save course completion: {exc}")

    # AI TOPIC QUIZ
    st.divider()
    st.header("AI-Generated Topic Quiz")
    st.caption(
        "Gemini will generate five questions based only "
        "on the selected course material."
    )
    quiz_key = f"topic_quiz_{selected_course}"

    if saved_progress.get("lesson_completed", False):
        if st.button(
            "Generate My Quiz",
            type="primary",
            key=f"generate_{selected_course}"
        ):
            try:
                with st.spinner("Gemini is preparing your course quiz..."):
                    material = get_course_material([selected_course])
                    questions = generate_questions(material, 5, "Topic quiz")
                    st.session_state[quiz_key] = questions
                    st.session_state.pop(f"result_{quiz_key}", None)
            except Exception as exc:
                st.error(f"Question generation failed: {exc}")
    else:
        st.info("Complete the course before generating its quiz.")

    # DISPLAY TOPIC QUIZ
    questions = st.session_state.get(quiz_key)
    if questions:
        st.subheader("Answer the following questions")
        with st.form(f"form_{quiz_key}"):
            submitted_answers = {}
            for index, question in enumerate(questions):
                st.markdown(f"**Q{index + 1}. {question['question']}**")
                options = [
                    f"{letter}. {option}"
                    for letter, option in zip(
                        ["A", "B", "C", "D"], question["options"]
                    )
                ]
                selected = st.radio(
                    "Choose your answer",
                    options,
                    index=None,
                    key=f"{quiz_key}_answer_{index}"
                )
                if selected:
                    submitted_answers[str(index)] = selected.split(".")[0]
                st.divider()
            quiz_submitted = st.form_submit_button(
                "Submit Quiz", type="primary"
            )

        if quiz_submitted:
            if len(submitted_answers) != len(questions):
                st.error("Please answer all five questions before submitting.")
            else:
                correct_count = sum(
                    1 for index, question in enumerate(questions)
                    if submitted_answers[str(index)] == question["correct_answer"]
                )
                score = correct_count / len(questions) * 100
                passed = score >= 70
                try:
                    attempt = save_assessment_result(
                        "topic_quiz", selected_course, questions,
                        submitted_answers, score, correct_count, passed
                    )
                    st.session_state[f"result_{quiz_key}"] = {
                        "answers": submitted_answers,
                        "score": score,
                        "correct": correct_count,
                        "attempt": attempt
                    }
                except Exception as exc:
                    st.error(f"Could not save your quiz result: {exc}")

        result = st.session_state.get(f"result_{quiz_key}")
        if result:
            st.success(f"Attempt {result['attempt']} saved successfully.")
            display_assessment_results(
                questions, result["answers"], result["score"],
                result["correct"], 70
            )

    # FINAL COMPREHENSIVE EXAM
    st.divider()
    st.header("Final Comprehensive Examination")
    st.write("This examination covers all five financial learning courses.")
    st.caption(
        "The final exam contains 20 AI-generated questions. "
        "The passing requirement is 75%."
    )
    st.write(f"Courses completed: {len(completed_courses)} / {len(COURSES)}")

    if len(completed_courses) == len(COURSES):
        if st.button("Generate Final Examination", type="primary"):
            try:
                with st.spinner(
                    "Gemini is preparing your comprehensive examination..."
                ):
                    all_material = get_course_material(list(COURSES.keys()))
                    final_questions = generate_questions(
                        all_material, 20, "Final comprehensive examination"
                    )
                    st.session_state["final_exam_questions"] = final_questions
                    st.session_state.pop("final_exam_result", None)
            except Exception as exc:
                st.error(f"Could not generate final examination: {exc}")
    else:
        st.warning(
            "Complete all five courses before attempting "
            "the final comprehensive examination."
        )

    # FINAL EXAM DISPLAY
    final_questions = st.session_state.get("final_exam_questions")
    if final_questions:
        st.subheader("Final Examination")
        with st.form("final_exam_form"):
            final_answers = {}
            for index, question in enumerate(final_questions):
                st.markdown(f"**Q{index + 1}. {question['question']}**")
                options = [
                    f"{letter}. {option}"
                    for letter, option in zip(
                        ["A", "B", "C", "D"], question["options"]
                    )
                ]
                selected = st.radio(
                    "Choose your answer",
                    options,
                    index=None,
                    key=f"final_exam_answer_{index}"
                )
                if selected:
                    final_answers[str(index)] = selected.split(".")[0]
                st.divider()
            final_submitted = st.form_submit_button(
                "Submit Final Examination", type="primary"
            )

        if final_submitted:
            if len(final_answers) != len(final_questions):
                st.error("Please answer all questions before submitting.")
            else:
                correct_count = sum(
                    1 for index, question in enumerate(final_questions)
                    if final_answers[str(index)] == question["correct_answer"]
                )
                score = correct_count / len(final_questions) * 100
                passed = score >= 75
                try:
                    attempt = save_assessment_result(
                        "final_exam", None, final_questions,
                        final_answers, score, correct_count, passed
                    )
                    st.session_state["final_exam_result"] = {
                        "answers": final_answers,
                        "score": score,
                        "correct": correct_count,
                        "passed": passed,
                        "attempt": attempt
                    }
                except Exception as exc:
                    st.error(f"Could not save final exam result: {exc}")

        final_result = st.session_state.get("final_exam_result")
        if final_result:
            st.success(
                f"Final exam attempt {final_result['attempt']} saved."
            )
            display_assessment_results(
                final_questions, final_result["answers"],
                final_result["score"], final_result["correct"], 75
            )
            if final_result["passed"]:
                st.success(
                    "You have achieved the 75% final examination requirement."
                )
            else:
                st.warning(
                    "You have not yet met the 75% requirement. "
                    "Review the courses and try again."
                )


elif page == "Research Panel":

    st.title("Research Administration Panel")

    st.caption(
        "Research metrics for the currently logged-in student only."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Transactions Recorded",
        len(transaction_rows)
    )

    col2.metric(
        "Active Holdings",
        len(holdings)
    )

    col3.metric(
        "Virtual Portfolio",
        money(total_value)
    )

    if decision_rows:

        st.subheader("Investment Decision Analysis")

        reasons_df = pd.DataFrame(decision_rows)

        if "reason" in reasons_df.columns:

            reason_counts = (
                reasons_df["reason"]
                .fillna("Not specified")
                .value_counts()
                .rename_axis("Reason")
                .reset_index(name="Count")
            )

            fig = px.bar(
                reason_counts,
                x="Reason",
                y="Count",
                title="Reasons for Virtual Investment Decisions"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info(
            "Investment decision analysis will appear "
            "after decisions are recorded."
        )

    st.caption(
        "This panel currently displays only the "
        "signed-in student's own research data."
    )


# ============================================================
# 23. FOOTER
# ============================================================

st.divider()

st.caption(
    "InvestLearn | MBA FinTech Research Project | "
    "Virtual trading only | Simulated Indian market data"
)
