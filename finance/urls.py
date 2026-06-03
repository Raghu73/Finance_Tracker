from django.urls import path
from finance.views import Registerview,DashboardView,TransactionCreateView,TransactionalListView,GoalCreateview,export_transactions
urlpatterns = [
     path('register/',  Registerview.as_view() ,name='register' ),
     path('',DashboardView.as_view(),name='dashboard'),
     path('transaction/add/',TransactionCreateView.as_view(),name='transaction_add'),
     path('transaction/',TransactionalListView.as_view(),name='transaction_list'),
     path('goal/add/',GoalCreateview.as_view(),name='goal_add'),
    # path('generate-report/' ,export_transactions,name='export_transactions'),
     path('generate-report/', export_transactions, name='export_transactions'),
]
