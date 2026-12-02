

import streamlit as st
from supabase import create_client, Client


@st.cache_resource
def get_supabase() -> Client:
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]

        return create_client(url, key)

    except Exception as e:
        raise RuntimeError(
            f"Supabase initialization failed: {e}"
        )


def test_connection():
    try:
        supabase = get_supabase()

        response = (
            supabase.table("profiles")
            .select("id")
            .limit(1)
            .execute()
        )

        return True

    except Exception as e:
        st.error(f"Database error: {e}")
        return False
