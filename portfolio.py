
from database import get_supabase


def get_or_create_portfolio(user_id, initial_capital):
    """Fetch an existing portfolio or create a new one."""

    try:
        supabase = get_supabase()

        if initial_capital <= 0:
            return False, "Initial capital must be positive."

        existing = (
            supabase.table("portfolios")
            .select("*")
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )

        if existing.data:
            return True, existing.data[0]

        new_portfolio = {
            "user_id": user_id,
            "initial_capital": initial_capital,
            "available_cash": initial_capital
        }

        response = (
            supabase.table("portfolios")
            .insert(new_portfolio)
            .execute()
        )

        if response.data:
            return True, response.data[0]

        return False, "Portfolio creation failed."

    except Exception as e:
        return False, str(e)


def get_holdings(user_id):
    """Retrieve all stocks held by a student."""

    try:
        supabase = get_supabase()

        response = (
            supabase.table("holdings")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )

        return True, response.data

    except Exception as e:
        return False, str(e)


def get_transactions(user_id):
    """Retrieve student transaction history."""

    try:
        supabase = get_supabase()

        response = (
            supabase.table("transactions")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )

        return True, response.data

    except Exception as e:
        return False, str(e)
