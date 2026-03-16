from django.db import IntegrityError
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Customer
from ingestion.load_data import reset_sequences


@api_view(['POST'])
def register_customer(request):

    data = request.data
    required = ("first_name", "last_name", "age", "phone_number", "monthly_income")
    for key in required:
        if key not in data:
            return Response({"error": f"'{key}' is required"}, status=400)

    try:
        age = int(data["age"])
        monthly_income = float(data["monthly_income"])
    except (TypeError, ValueError):
        return Response({"error": "age must be an integer, monthly_income must be a number"}, status=400)

    if age <= 0 or age > 120:
        return Response({"error": "age must be between 1 and 120"}, status=400)
    if monthly_income < 0:
        return Response({"error": "monthly_income cannot be negative"}, status=400)

    approved_limit = int(round(36 * monthly_income, -5))

    try:
        customer = Customer.objects.create(
            first_name=data["first_name"],
            last_name=data["last_name"],
            age=age,
            phone_number=data["phone_number"],
            monthly_income=int(monthly_income),
            approved_limit=approved_limit,
            current_debt=0,
        )
    except IntegrityError:
        # Sequence out of sync (e.g. after load_initial_data). Reset and retry once.
        reset_sequences()
        customer = Customer.objects.create(
            first_name=data["first_name"],
            last_name=data["last_name"],
            age=age,
            phone_number=data["phone_number"],
            monthly_income=int(monthly_income),
            approved_limit=approved_limit,
            current_debt=0,
        )

    return Response({
        "customer_id": customer.id,
        "name": f"{customer.first_name} {customer.last_name}",
        "age": customer.age,
        "monthly_income": customer.monthly_income,
        "approved_limit": customer.approved_limit,
        "phone_number": customer.phone_number
    })