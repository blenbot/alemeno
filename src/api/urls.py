from django.urls import path
from .views import RegisterView, EligibilityView, LoanView, ViewLoanByIDView, ViewLoansByIDView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('check-eligibility/', EligibilityView.as_view(), name='check-eligibility'),
    path('create-loan/', LoanView.as_view(), name='create-loan'),
    path('view-loan/<int:loan_id>/', ViewLoanByIDView.as_view(), name='view-loan-loan-id'),
    path('view-loans/<int:customer_id>/', ViewLoansByIDView.as_view(), name='view-loans-by-customer-id')
]
