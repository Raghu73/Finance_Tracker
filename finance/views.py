from django.shortcuts import render,redirect,HttpResponse
from django.views import View
from finance.forms import Registerform,TransactionForm,GoalForm
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Transaction,Goal
from django.db.models import Sum
from.admin import  TransactionResource
from django.contrib import messages
# Create your views here.
class Registerview(View):
    def get(self,request,*args,**kwargs):
        form=Registerform()
        return render(request, 'finance/register.html',{'form':form})
    
    def post(self,request,*args,**kwargs):
        form=Registerform(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request,'Account created sucessfully!')
            return redirect('dashboard') 
        return render(request, 'finance/register.html',{'form':form})
    
    
class DashboardView( LoginRequiredMixin, View):
    def get(self,request,*args, **kwargs):
        transactions=Transaction.objects.filter(user=request.user)
        goals=Goal.objects.filter(user=request.user)
        #calculates total imcome and expenses
        total_income=Transaction.objects.filter(user=request.user,transaction_type='Income').aggregate(Sum('amount'))['amount__sum'] or 0
        total_expense=Transaction.objects.filter(user=request.user,transaction_type='Expense').aggregate(Sum('amount'))['amount__sum'] or 0

        net_savings=total_income - total_expense
        remaining_savings=net_savings

        goal_progress=[]
        for goal in goals:
            if remaining_savings >= goal.target_amount:
                goal_progress.append({'goal':goal, 'progress':100})
                remaining_savings -= goal.target_amount

            elif remaining_savings > 0:
                progress=(remaining_savings / goal.target_amount)*100
                goal_progress.append({'goal':goal,'progress':progress})
                remaining_savings=0
            else:
                goal_progress.append({'goal':goal,'progress':0})



        context ={
            'transaction':transactions,
            'total_income':total_income,
            'total_expense':total_expense,
            'net_savings':net_savings,
            'goal_progress':goal_progress,

        }

        
        return render(request,'finance/dashboard.html',context)
    
    

class TransactionCreateView(LoginRequiredMixin,View):
    def get(self,request,*args, **kwargs):
        form=TransactionForm()
        return render(request,'finance/transaction_form.html',{'form':form})

    
    def post(self,request,*args, **kwargs):
        form=TransactionForm(request.POST)
        if form.is_valid():
            transaction=form.save(commit=False)
            transaction.user=request.user
            transaction.save()
            messages.success(request,'Transaction added sucessfully!')
            return redirect('dashboard')
        
        return render (request,'finance/transaction_form.html',{'form':form})
    
class TransactionalListView(LoginRequiredMixin, View):
    def get(self,request,*args, **kwargs):
        transactions=Transaction.objects.filter(user=request.user)
        return render(request,'finance/transaction_list.html',{'transactions':transactions})


class GoalCreateview(LoginRequiredMixin,View):
    def get(self,request,*args, **kwargs):
        form=GoalForm()
        return render(request,'finance/goal_form.html',{'form':form})
    
    def post(self,request,*args, **kwargs):
        form=GoalForm(request.POST)
        if form.is_valid():
            goal= form.save(commit=False)
            goal.user=request.user
            goal.save()
            messages.success(request,'Goal created sucessfully!')
            return redirect('dashboard')
        return render(request,'finance/goal_form.html',{'form':form})
    
def export_transactions(request):
    user_transactions = Transaction.objects.filter(user=request.user)
    transaction_resourse=TransactionResource()
    dataset = transaction_resourse.export(queryset=user_transactions)

    excel_data = dataset.export('xlsx')

    #create an httpresponse with the correct mime type for an Excel file

    response = HttpResponse(excel_data,content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    #set the header for downloading the file
    response['Content-Disposition'] = 'attachment; filename=transactions_report.xlsx'
    return response
