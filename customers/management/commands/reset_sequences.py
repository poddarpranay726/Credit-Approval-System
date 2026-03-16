"""
Reset PostgreSQL ID sequences so /register/ and new loans don't hit duplicate key errors
after loading data with explicit IDs (e.g. load_initial_data).
Run once if you get: duplicate key value violates unique constraint "customers_customer_pkey"
"""
from django.core.management.base import BaseCommand

from ingestion.load_data import reset_sequences


class Command(BaseCommand):

    help = "Reset id sequences for customers and loans (fixes duplicate key after Excel load)."

    def handle(self, *args, **options):
        reset_sequences()
