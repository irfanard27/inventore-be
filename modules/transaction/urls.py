from django.urls import path
from modules.transaction.views import (
    list_transactions,
    create_transaction,
    update_transaction,
    complete_transaction,
    bulk_import_transactions
)

urlpatterns = [
    path('', list_transactions, name='transaction-list'),
    path('create/', create_transaction, name='transaction-create'),
    path('<int:transaction_id>/', update_transaction, name='transaction-update'),
    path('<int:transaction_id>/complete/', complete_transaction, name='transaction-complete'),
    path('bulk-import/', bulk_import_transactions, name='bulk-import'),
]
