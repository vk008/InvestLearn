
import streamlit as st
from database import get_supabase


def register_student(name, student_id, email, password):
    """Register a new student using Supabase Auth."""

    try:
        supabase = get_supabase()

        response = supabase.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "full_name": name,
                    "student_id": student_id
                }
            }
        })

        return True, response

    except Exception as e:
        return False, str(e)


def login_student(email, password):
    """Authenticate an existing student."""

    try:
        supabase = get_supabase()

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        return True, response

    except Exception as e:
        return False, str(e)


def logout_student():
    """Sign out the current student."""

    try:
        supabase = get_supabase()
        supabase.auth.sign_out()
        return True

    except Exception:
        return False
