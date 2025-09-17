from django.core.management.base import BaseCommand
from api.models import Customer, Loan
import pandas

class Command(BaseCommand):
    help = 'Takes data from the excel file and puts them into the db'
    def handle(self, *args, **options):
        verbosity=options['verbosity']
        self.stdout.write(f"Verbosity level: {verbosity}")
        customer_df = pandas.read_excel("data/customer_data.xlsx")
        loan_df = pandas.read_excel("data/loan_data.xlsx")
        for index, row in customer_df.iterrows():
            Customer.objects.update_or_create(
                customer_id = row['Customer ID'],
                defaults={
                    'first_name': row['First Name'],
                    'last_name': row['Last Name'],
                    'age': row['Age'],
                    'phone_number': row['Phone Number'],
                    'monthly_salary': row['Monthly Salary'],
                    'approved_limit':row['Approved Limit'],
                }
            )
        self.stdout.write("Done with customer data")
        for index, row in loan_df.iterrows():
            customer = row['Customer ID']
            customer_object = Customer.objects.get(customer_id=customer)
            Loan.objects.update_or_create(
                loan_id = row['Loan ID'],
                defaults={
                    'customer_id': customer_object,
                    'loan_amount': row['Loan Amount'],
                    'tenure': row['Tenure'],
                    'interest_rate': row['Interest Rate'],
                    'monthly_payment': row['Monthly payment'],
                    'emis_paid_on_time': row['EMIs paid on Time'],
                    'date_of_approval': row['Date of Approval'],
                    'end_date': row['End Date'],
                }
            )
        self.stdout.write("Done with Loan data")