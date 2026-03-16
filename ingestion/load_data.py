import pandas as pd
from datetime import date
from django.db import connection
from customers.models import Customer
from loans.models import Loan

def _get_value(row, possible_keys, default=None):
    """
    Safely fetch a value from a pandas Series, trying several possible keys.
    Falls back to `default` if none of the keys are present.
    """
    for key in possible_keys:
        if key in row.index:
            return row[key]
    return default


def load_customer_data(file_path):
    df = pd.read_excel(file_path)

    # Normalise column names: strip spaces, lowercase, replace spaces with underscores
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    for _, row in df.iterrows():
        try:
            customer_id = _get_value(row, ["customer_id", "id"])
            if customer_id is None:
                continue
            Customer.objects.update_or_create(
                id=customer_id,
                defaults={
                    "first_name": _get_value(row, ["first_name", "fname", "first"]) or "",
                    "last_name": _get_value(row, ["last_name", "lname", "last"], default=""),
                    "phone_number": str(_get_value(row, ["phone_number", "phone", "mobile"], default="")),
                    "monthly_income": int(_get_value(row, ["monthly_salary", "monthly_income", "income"], default=0)),
                    "approved_limit": int(_get_value(row, ["approved_limit", "credit_limit"], default=0)),
                    "current_debt": float(_get_value(row, ["current_debt", "debt"], default=0)),
                    "age": int(_get_value(row, ["age"], default=30)),
                },
            )
        except (ValueError, TypeError) as e:
            continue  # skip bad row

    print("Customer data loaded")


def load_loan_data(file_path):
    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    for _, row in df.iterrows():
        try:
            customer_id = _get_value(row, ["customer_id"])
            if customer_id is None:
                continue
            customer = Customer.objects.get(id=customer_id)
            loan_id = _get_value(row, ["loan_id", "id"])
            if loan_id is None:
                continue
            start = _get_value(row, ["start_date"]) or date.today()
            end = _get_value(row, ["end_date"]) or date.today()
            Loan.objects.update_or_create(
                id=loan_id,
                defaults={
                    "customer": customer,
                    "loan_amount": float(_get_value(row, ["loan_amount", "loan_amount_"], default=0)),
                    "interest_rate": float(_get_value(row, ["interest_rate"], default=0)),
                    "tenure": int(_get_value(row, ["tenure"], default=0)),
                    "monthly_installment": float(_get_value(row, ["monthly_repayment", "monthly_installment"], default=0)),
                    "emis_paid_on_time": int(_get_value(row, ["emis_paid_on_time", "emis_paid_on_time_".lower()], default=0)),
                    "start_date": start,
                    "end_date": end,
                },
            )
        except (Customer.DoesNotExist, ValueError, TypeError):
            continue  # skip bad row

    print("Loan data loaded")


def reset_sequences():
    """
    Reset PostgreSQL ID sequences so the next auto-generated id doesn't conflict
    with existing rows (e.g. after load_initial_data with explicit IDs).
    """
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT setval("
            "pg_get_serial_sequence('customers_customer', 'id'), "
            "(SELECT COALESCE(MAX(id), 0) FROM customers_customer)"
            ")"
        )
        cursor.execute(
            "SELECT setval("
            "pg_get_serial_sequence('loans_loan', 'id'), "
            "(SELECT COALESCE(MAX(id), 0) FROM loans_loan)"
            ")"
        )
    print("Sequences reset for customers_customer and loans_loan.")