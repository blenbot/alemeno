from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Customer, Loan
from rest_framework import status
from .serializer import CustomerSerializer, EligibilitySerializer, ViewLoanSerializer, ViewCustomerLoansSerializer
from datetime import date
from .utils import check_eligibility, calculate_emi
from dateutil.relativedelta import relativedelta

class RegisterView(APIView):
    def post(self, request):
        data = request.data.copy()
        if 'monthly_income' in data:
            data['monthly_salary'] = data.pop('monthly_income')
        serializer = CustomerSerializer(data=data)
        if serializer.is_valid():
            last_customer = Customer.objects.order_by('-customer_id').first()
            if last_customer:
                new_customer_id = last_customer.customer_id + 1
            else:
                new_customer_id = 1
            monthly_salary = serializer.validated_data['monthly_salary']
            approved_limit = round((36 * monthly_salary) / 100000) * 100000
            customer = serializer.save(customer_id=new_customer_id, approved_limit=approved_limit)
            response_data = {
                'customer_id': customer.customer_id,
                'name': f'{customer.first_name} {customer.last_name}',
                'age': customer.age,
                'monthly_income': customer.monthly_salary,
                'approved_limit': customer.approved_limit,
                'phone_number': customer.phone_number,
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class EligibilityView(APIView):
    def post(self, request):
        data = request.data.copy()
        serializer = EligibilitySerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        customer_id = serializer.validated_data['customer_id']
        loan_amount = serializer.validated_data['loan_amount']
        interest_rate = serializer.validated_data['interest_rate']
        tenure = serializer.validated_data['tenure']
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error':'Customer Not Found'}, status=status.HTTP_404_NOT_FOUND)
        eligibility = check_eligibility(customer, interest_rate)
        loan_approved = eligibility['loan_approved']
        corrected_interest_rate = eligibility['corrected_interest_rate']
        monthly_payment = calculate_emi(loan_amount, corrected_interest_rate, tenure)
        response_data = {
            'customer_id': customer.customer_id,
            'approval': loan_approved,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_payments': monthly_payment
        }
        return Response(response_data, status.HTTP_200_OK)


class LoanView(APIView):
    def post(self, request):
        data = request.data.copy()
        serializer = EligibilitySerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        customer_id = serializer.validated_data['customer_id']
        loan_amount = serializer.validated_data['loan_amount']
        interest_rate = serializer.validated_data['interest_rate']
        tenure = serializer.validated_data['tenure']
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'Error: CUstomer Not Found'}, status = status.HTTP_404_NOT_FOUND)
        eligibility = check_eligibility(customer, interest_rate)
        loan_approved = eligibility['loan_approved']
        corrected_rate_interest = eligibility['corrected_interest_rate']
        monthly_payment = calculate_emi(loan_amount, corrected_rate_interest, tenure)
        if loan_approved == True:
            approval_date = date.today() 
            end_date = approval_date + relativedelta(months=tenure)
            loan_id_max = Loan.objects.order_by('-loan_id').first()
            if loan_id_max:
                loan_id_new = loan_id_max.loan_id + 1
            else:
                loan_id_new = 0000
            try:
                new_loan = Loan.objects.create(customer_id=customer, loan_id=loan_id_new, tenure=tenure, loan_amount=loan_amount, interest_rate=corrected_rate_interest, monthly_payment=monthly_payment, emis_paid_on_time = 0, date_of_approval=approval_date, end_date=end_date)
            except Exception as e:
                return Response(e, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            response_data={
                'loan_id': new_loan.loan_id,
                'customer_id': customer_id,
                'loan_approved': loan_approved,
                'message': "Your Loan is created",
                'monthly_installment': monthly_payment
            }
        else:
            response_data={
                'loan_id': 'NA',
                'customer_id': customer_id,
                'loan_approved': loan_approved,
                'message': "Your Loan is NOT created",
                'monthly_installment': monthly_payment
            }
        return Response(response_data, status=status.HTTP_200_OK)

class ViewLoanByIDView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return Response('error: loan does not exist', status = status.HTTP_404_NOT_FOUND)
        serializer = ViewLoanSerializer(loan)
        data = serializer.data
        return Response(data, status = status.HTTP_200_OK)


class ViewLoansByIDView(APIView):
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(customer_id = customer_id)
        except Customer.DoesNotExist:
            return Response('error: Customer Not Found', status = status.HTTP_404_NOT_FOUND)
        loans = Loan.objects.filter(customer_id=customer)
        serializer = ViewCustomerLoansSerializer(loans, many=True)
        data = serializer.data
        return Response(data, status = status.HTTP_200_OK)
        