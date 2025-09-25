from django.urls import path
from . import views

app_name = 'meta_integration'

urlpatterns = [
    # Lista de contas Meta
    path('', views.meta_accounts_list, name='accounts_list'),
    
    # Detalhes da conta
    path('account/<int:account_id>/', views.account_detail, name='account_detail'),
    
    # Ações AJAX para contas
    path('account/<int:account_id>/test-connection/', views.test_connection, name='test_connection'),
    path('account/<int:account_id>/sync-campaigns/', views.sync_campaigns, name='sync_campaigns'),
    path('account/<int:account_id>/full-sync/', views.full_sync, name='full_sync'),
    
    # Campanhas
    path('account/<int:account_id>/campaigns/', views.campaigns_list, name='campaigns_list'),
    path('account/<int:account_id>/campaign/<int:campaign_id>/', views.campaign_detail, name='campaign_detail'),
    
    # Logs de sincronização
    path('account/<int:account_id>/logs/', views.sync_logs, name='sync_logs'),
]
