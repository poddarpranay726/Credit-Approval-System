import calendar
from datetime import date
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Loan
from customers.models import Customer
from .services import calculate_emi, calculate_credit_score
from django.shortcuts import get_object_or_404

def _add_months(d, months):
    """Add months to a date (stdlib only)."""
    year = d.year + (d.month - 1 + months) // 12
    month = (d.month - 1 + months) % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


@api_view(['POST'])
def check_eligibility(request):

    data = request.data
    for key in ("customer_id", "loan_amount", "interest_rate", "tenure"):
        if key not in data:
            return Response({"error": f"'{key}' is required"}, status=400)

    customer = get_object_or_404(Customer, id=data["customer_id"])

    try:
        loan_amount = float(data["loan_amount"])
        interest_rate = float(data["interest_rate"])
        tenure = int(data["tenure"])
    except (TypeError, ValueError):
        return Response({"error": "loan_amount, interest_rate and tenure must be valid numbers"}, status=400)

    if loan_amount <= 0 or tenure <= 0:
        return Response({"error": "loan_amount and tenure must be positive"}, status=400)
    if interest_rate < 0:
        return Response({"error": "interest_rate cannot be negative"}, status=400)

    credit_score = calculate_credit_score(customer)

    approval = False
    corrected_rate = interest_rate

    if credit_score > 50:
        approval = True

    elif 50 > credit_score > 30:
        corrected_rate = max(interest_rate, 12)
        approval = True

    elif 30 > credit_score > 10:
        corrected_rate = max(interest_rate, 16)
        approval = True

    else:
        approval = False

    emi = calculate_emi(loan_amount, corrected_rate, tenure)

    return Response({
        "customer_id": customer.id,
        "approval": approval,
        "interest_rate": interest_rate,
        "corrected_interest_rate": corrected_rate,
        "tenure": tenure,
        "monthly_installment": emi
    })


@api_view(['POST'])
def create_loan(request):

    data = request.data
    for key in ("customer_id", "loan_amount", "interest_rate", "tenure"):
        if key not in data:
            return Response({"error": f"'{key}' is required"}, status=400)

    customer = get_object_or_404(Customer, id=data["customer_id"])

    try:
        loan_amount = float(data["loan_amount"])
        interest_rate = float(data["interest_rate"])
        tenure = int(data["tenure"])
    except (TypeError, ValueError):
        return Response({"error": "loan_amount, interest_rate and tenure must be valid numbers"}, status=400)

    if loan_amount <= 0 or tenure <= 0:
        return Response({"error": "loan_amount and tenure must be positive"}, status=400)
    if interest_rate < 0:
        return Response({"error": "interest_rate cannot be negative"}, status=400)

    credit_score = calculate_credit_score(customer)

    approval = False
    corrected_rate = interest_rate

    if credit_score > 50:
        approval = True

    elif 50 > credit_score > 30:
        corrected_rate = max(interest_rate, 12)
        approval = True

    elif 30 > credit_score > 10:
        corrected_rate = max(interest_rate, 16)
        approval = True

    if not approval:
        return Response({
            "loan_id": None,
            "customer_id": customer.id,
            "loan_approved": False,
            "message": "Loan not approved",
            "monthly_installment": None
        })

    emi = calculate_emi(loan_amount, corrected_rate, tenure)

    start_date = date.today()
    end_date = _add_months(start_date, tenure)

    loan = Loan.objects.create(
        customer=customer,
        loan_amount=loan_amount,
        interest_rate=corrected_rate,
        tenure=tenure,
        monthly_installment=emi,
        start_date=start_date,
        end_date=end_date,
    )

    customer.current_debt += loan_amount
    customer.save()

    return Response({
        "loan_id": loan.id,
        "customer_id": customer.id,
        "loan_approved": True,
        "message": "Loan approved",
        "monthly_installment": emi
    })

@api_view(['GET'])
def view_loan(request, loan_id):

    loan = get_object_or_404(Loan, id=loan_id)

    customer = loan.customer

    return Response({
        "loan_id": loan.id,
        "customer": {
            "id": customer.id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "phone_number": customer.phone_number,
            "age": customer.age
        },
        "loan_amount": loan.loan_amount,
        "interest_rate": loan.interest_rate,
        "monthly_installment": loan.monthly_installment,
        "tenure": loan.tenure
    })

@api_view(['GET'])
def view_loans_by_customer(request, customer_id):

    loans = Loan.objects.filter(customer_id=customer_id)

    result = []

    for loan in loans:

        repayments_left = loan.tenure - loan.emis_paid_on_time

        result.append({
            "loan_id": loan.id,
            "loan_amount": loan.loan_amount,
            "interest_rate": loan.interest_rate,
            "monthly_installment": loan.monthly_installment,
            "repayments_left": repayments_left
        })

    return Response(result)