import math
from .models import Loan
from customers.models import Customer
from datetime import datetime


def calculate_emi(P, annual_rate, tenure):

    r = annual_rate / (12 * 100)

    emi = (P * r * math.pow(1+r, tenure)) / (math.pow(1+r, tenure) - 1)

    return round(emi, 2)


def calculate_credit_score(customer):

    loans = Loan.objects.filter(customer=customer)

    total_loans = loans.count()

    loans_paid_on_time = sum([loan.emis_paid_on_time for loan in loans])

    current_year = datetime.now().year

    current_year_loans = loans.filter(start_date__year=current_year).count()

    total_volume = sum([loan.loan_amount for loan in loans])

    score = 100

    if total_loans > 5:
        score -= 20

    if loans_paid_on_time < total_loans:
        score -= 30

    if current_year_loans > 3:
        score -= 10

    if total_volume > customer.approved_limit:
        score -= 20

    if customer.current_debt > customer.approved_limit:
        score = 0

    return max(score,0)