from api.models import Customer, Loan
from rest_framework import serializers

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model=Customer
        fields = [
            'customer_id', 'first_name', 'last_name', 'age', 
            'phone_number', 'monthly_salary', 'approved_limit'
        ]
        read_only_fields = ['customer_id', 'approved_limit']

class EligibilitySerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.IntegerField()
    interest_rate = serializers.FloatField()
    tenure = serializers.IntegerField()


class ViewCustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['customer_id', 'first_name', 'last_name', 'phone_number', 'age']

class ViewLoanSerializer(serializers.ModelSerializer):
    customer_id = ViewCustomerSerializer(read_only=True)
    class Meta:
        model = Loan
        fields = ['customer_id', 'loan_id', 'loan_amount', 'interest_rate', 'monthly_payment', 'tenure']

class ViewCustomerLoansSerializer(serializers.ModelSerializer):
    repayments_left = serializers.SerializerMethodField()
    class Meta:
        model = Loan
        fields = ['loan_id', 'loan_amount', 'interest_rate', 'monthly_payment', 'repayments_left']


    def get_repayments_left(self, obj):
        return obj.tenure-obj.emis_paid_on_time