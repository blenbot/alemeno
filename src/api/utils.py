from .models import Customer, Loan
from datetime import datetime
from typing import List

def score_based_on_emis(ratio: float):
    if ratio>=0.9 and ratio<1:
        return 30
    elif ratio>=0.8 and ratio<0.9:
        return 20
    elif ratio>=0.7 and ratio<0.8:
        return 10
    elif ratio>=0.5 and ratio < 0.7:
        return 5
    else:
        return 0

def score_based_on_number_of_loans(number_of_loans):
    if number_of_loans>=5:
        return 30
    elif number_of_loans>=3:
        return 20
    elif number_of_loans>=1:
        return 10
    else:
        return 0
    
def score_based_on_loans_this_year(loan_years: List):
    current_year = datetime.now().year
    loans_this_year = 0
    for year in loan_years:
        if year==current_year:
            loans_this_year+=1
    if loans_this_year==0:
        return 20
    elif loans_this_year<2:
        return 10
    else:
        return 0

def score_based_on_volume(sum: int):
    if sum > 1600000:
        return 20
    elif sum > 600000 and sum <160000:
        return 10
    else:
        return 0
    
def check_eligibility(customer: Customer, interest_rate):
    loans = Loan.objects.filter(customer_id=customer)
    approved_limit = customer.approved_limit
    sum_of_loans = 0
    sum_of_tenures = 0
    sum_of_emis_paid_on_time = 0
    loan_years_for_customer=[]
    sum_of_emis = 0
    for loan in loans:
        sum_of_loans+= loan.loan_amount
        sum_of_tenures+= loan.tenure
        sum_of_emis_paid_on_time+= loan.emis_paid_on_time
        loan_years_for_customer.append(loan.date_of_approval.year)
        sum_of_emis+= loan.monthly_payment
    credit_score = 0
    if sum_of_loans < approved_limit:
        ratio_of_emis_on_time = (sum_of_emis_paid_on_time/sum_of_tenures) if sum_of_tenures!=0 else 0
        credit_score+=score_based_on_emis(ratio_of_emis_on_time)
        credit_score+=score_based_on_number_of_loans(len(loans))
        credit_score+=score_based_on_loans_this_year(loan_years_for_customer)
        credit_score+=score_based_on_volume(sum_of_loans)
    loan_approved = False
    monthly_salary = customer.monthly_salary
    corrected_interest_rate = interest_rate
    if credit_score > 50:
        loan_approved = True
    elif credit_score >30:
        if interest_rate < 12.0:
            corrected_interest_rate = 12.0
        loan_approved = True
    elif credit_score >10:
        if interest_rate < 16.0:
            corrected_interest_rate = 16.0
        loan_approved = True
    else:
        loan_approved = False
                
    if (sum_of_emis)>(0.5*monthly_salary):
        loan_approved = False
    return{'loan_approved': loan_approved, 'corrected_interest_rate': corrected_interest_rate}

def calculate_emi(loan_amount: int, rate: int, tenure: int):
    monthly_rate = (rate/12)/100
    if monthly_rate == 0:
        return round(loan_amount/tenure)
    num = (1+monthly_rate)**tenure
    den = num -1
    return round(loan_amount*monthly_rate*(num/den))