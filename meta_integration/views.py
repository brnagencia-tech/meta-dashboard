from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
import json
from .models import MetaAdAccount, Campaign, CampaignInsights, SyncLog
from .services import MetaAPIService, MetaAccountManager
from accounts.decorators import client_required


@login_required
@client_required
def meta_accounts_list(request):
    """Lista as contas Meta do cliente"""
    accounts = MetaAdAccount.objects.filter(
        client=request.user.client,
        is_active=True
    )
    
    context = {
        'accounts': accounts,
        'page_title': 'Contas Meta Ads'
    }
    return render(request, 'meta_integration/accounts_list.html', context)


@login_required
@client_required
def account_detail(request, account_id):
    """Detalhes de uma conta Meta específica"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    # Buscar campanhas da conta
    campaigns = Campaign.objects.filter(ad_account=account)[:10]
    
    # Buscar logs de sincronização recentes
    sync_logs = SyncLog.objects.filter(ad_account=account)[:5]
    
    # Métricas consolidadas dos últimos 30 dias
    date_start = timezone.now() - timedelta(days=30)
    insights = CampaignInsights.objects.filter(
        campaign__ad_account=account,
        date_start__gte=date_start.date()
    )
    
    total_metrics = {
        'impressions': sum(i.impressions for i in insights),
        'clicks': sum(i.clicks for i in insights),
        'spend': sum(i.spend for i in insights),
        'conversions': sum(i.conversions for i in insights),
    }
    
    context = {
        'account': account,
        'campaigns': campaigns,
        'sync_logs': sync_logs,
        'metrics': total_metrics,
        'page_title': f'Conta {account.account_name or account.account_id}'
    }
    return render(request, 'meta_integration/account_detail.html', context)


@login_required
@client_required
@require_http_methods(["POST"])
def test_connection(request, account_id):
    """Testa conexão com a API Meta via AJAX"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    try:
        service = MetaAPIService(account)
        result = service.test_connection()
        
        if result['success']:
            messages.success(request, f"Conexão com {account.account_name} estabelecida com sucesso!")
            return JsonResponse({
                'success': True,
                'message': 'Conexão estabelecida com sucesso',
                'account_info': result['account_info']
            })
        else:
            messages.error(request, f"Erro na conexão: {result['error']}")
            return JsonResponse({
                'success': False,
                'error': result['error']
            })
    
    except Exception as e:
        messages.error(request, f"Erro inesperado: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required
@client_required
@require_http_methods(["POST"])
def sync_campaigns(request, account_id):
    """Sincroniza campanhas de uma conta Meta via AJAX"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    try:
        service = MetaAPIService(account)
        sync_log = service.sync_campaigns()
        
        if sync_log.status == 'SUCCESS':
            messages.success(
                request, 
                f"Sincronização concluída: {sync_log.records_processed} campanhas processadas"
            )
            return JsonResponse({
                'success': True,
                'message': f'{sync_log.records_processed} campanhas sincronizadas',
                'records_processed': sync_log.records_processed,
                'records_created': sync_log.records_created,
                'records_updated': sync_log.records_updated
            })
        else:
            messages.error(request, f"Erro na sincronização: {sync_log.error_message}")
            return JsonResponse({
                'success': False,
                'error': sync_log.error_message
            })
    
    except Exception as e:
        messages.error(request, f"Erro inesperado: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required
@client_required
@require_http_methods(["POST"])
def full_sync(request, account_id):
    """Executa sincronização completa de uma conta Meta via AJAX"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    try:
        service = MetaAPIService(account)
        sync_results = service.full_sync()
        
        # Verificar se todas as sincronizações foram bem-sucedidas
        all_success = all(
            log.status == 'SUCCESS' 
            for log in sync_results.values() 
            if hasattr(log, 'status')
        )
        
        if all_success:
            campaigns_count = sync_results.get('campaigns', {}).records_processed or 0
            adsets_count = sync_results.get('adsets', {}).records_processed or 0
            insights_count = sync_results.get('insights', {}).records_processed or 0
            
            messages.success(
                request, 
                f"Sincronização completa: {campaigns_count} campanhas, "
                f"{adsets_count} adsets, {insights_count} insights"
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Sincronização completa realizada com sucesso',
                'results': {
                    'campaigns': campaigns_count,
                    'adsets': adsets_count,
                    'insights': insights_count
                }
            })
        else:
            error_messages = []
            for sync_type, log in sync_results.items():
                if hasattr(log, 'status') and log.status == 'ERROR':
                    error_messages.append(f"{sync_type}: {log.error_message}")
            
            error_text = "; ".join(error_messages)
            messages.error(request, f"Erros na sincronização: {error_text}")
            
            return JsonResponse({
                'success': False,
                'error': error_text
            })
    
    except Exception as e:
        messages.error(request, f"Erro inesperado: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required
@client_required
def campaigns_list(request, account_id):
    """Lista campanhas de uma conta Meta"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    campaigns = Campaign.objects.filter(ad_account=account).order_by('-created_time')
    
    # Adicionar métricas resumidas para cada campanha
    for campaign in campaigns:
        recent_insights = campaign.insights.filter(
            date_start__gte=(timezone.now() - timedelta(days=30)).date()
        )
        
        campaign.total_spend = sum(i.spend for i in recent_insights)
        campaign.total_impressions = sum(i.impressions for i in recent_insights)
        campaign.total_clicks = sum(i.clicks for i in recent_insights)
        campaign.total_conversions = sum(i.conversions for i in recent_insights)
    
    context = {
        'account': account,
        'campaigns': campaigns,
        'page_title': f'Campanhas - {account.account_name or account.account_id}'
    }
    return render(request, 'meta_integration/campaigns_list.html', context)


@login_required
@client_required
def campaign_detail(request, account_id, campaign_id):
    """Detalhes de uma campanha específica"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    campaign = get_object_or_404(
        Campaign, 
        id=campaign_id, 
        ad_account=account
    )
    
    # Insights dos últimos 30 dias
    date_start = timezone.now() - timedelta(days=30)
    insights = campaign.insights.filter(
        date_start__gte=date_start.date()
    ).order_by('-date_start')
    
    # Métricas consolidadas
    total_metrics = {
        'impressions': sum(i.impressions for i in insights),
        'clicks': sum(i.clicks for i in insights),
        'spend': sum(i.spend for i in insights),
        'conversions': sum(i.conversions for i in insights),
        'conversion_values': sum(i.conversion_values for i in insights),
    }
    
    # Calcular métricas derivadas
    if total_metrics['impressions'] > 0:
        total_metrics['ctr'] = (total_metrics['clicks'] / total_metrics['impressions']) * 100
        total_metrics['cpm'] = (total_metrics['spend'] / total_metrics['impressions']) * 1000
    
    if total_metrics['clicks'] > 0:
        total_metrics['cpc'] = total_metrics['spend'] / total_metrics['clicks']
    
    if total_metrics['spend'] > 0 and total_metrics['conversion_values'] > 0:
        total_metrics['roas'] = total_metrics['conversion_values'] / total_metrics['spend']
    
    # Dados para gráficos (últimos 7 dias)
    chart_data = []
    for insight in insights[:7]:
        chart_data.append({
            'date': insight.date_start.strftime('%d/%m'),
            'spend': float(insight.spend),
            'impressions': insight.impressions,
            'clicks': insight.clicks,
            'conversions': insight.conversions
        })
    
    context = {
        'account': account,
        'campaign': campaign,
        'insights': insights[:10],  # Mostrar apenas os 10 mais recentes
        'metrics': total_metrics,
        'chart_data': json.dumps(chart_data),
        'page_title': f'Campanha {campaign.name}'
    }
    return render(request, 'meta_integration/campaign_detail.html', context)


@login_required
@client_required
def sync_logs(request, account_id):
    """Lista logs de sincronização de uma conta"""
    account = get_object_or_404(
        MetaAdAccount, 
        id=account_id, 
        client=request.user.client
    )
    
    logs = SyncLog.objects.filter(ad_account=account).order_by('-started_at')
    
    context = {
        'account': account,
        'logs': logs,
        'page_title': f'Logs de Sincronização - {account.account_name or account.account_id}'
    }
    return render(request, 'meta_integration/sync_logs.html', context)
