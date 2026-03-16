from django.core.management.base import BaseCommand

from ingestion.load_data import load_customer_data, load_loan_data, reset_sequences


class Command(BaseCommand):

    def handle(self, *args, **kwargs):

        load_customer_data("customer_data.xlsx")

        load_loan_data("loan_data.xlsx")

        reset_sequences()

        print("Data ingestion completed")