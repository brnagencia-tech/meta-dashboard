from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count, Avg
from meta_integration.models import MetaAdAccount, Campaign, CampaignInsights
from meta_integration.services import MetaAccountManager


@login_required
def home_view(request):
    """Dashboard principal com métricas consolidadas"""
    context = {
        'user': request.user,
        'client': request.user.client if hasattr(request.user, 'client') else None,
    }
    
    # Se o usuário tem cliente, buscar dados das campanhas Meta
    if hasattr(request.user, 'client') and request.user.client:
        # Período padrão: últimos 30 dias
        date_start = timezone.now() - timedelta(days=30)
        
        # Buscar contas Meta do cliente
        meta_accounts = MetaAdAccount.objects.filter(
            client=request.user.client,
            is_active=True
        )
        
        # Buscar campanhas das contas
        campaigns = Campaign.objects.filter(
            ad_account__in=meta_accounts
        )
        
        # Buscar insights do período
        insights = CampaignInsights.objects.filter(
            campaign__in=campaigns,
            date_start__gte=date_start.date()
        )
        
        # Calcular métricas consolidadas
        total_metrics = insights.aggregate(
            total_impressions=Sum('impressions'),
            total_clicks=Sum('clicks'),
            total_spend=Sum('spend'),
            total_conversions=Sum('conversions'),
            total_conversion_values=Sum('conversion_values'),
            avg_ctr=Avg('ctr'),
            avg_cpc=Avg('cpc'),
            avg_cpm=Avg('cpm'),
            avg_roas=Avg('roas')
        )
        
        # Garantir que valores None sejam 0
        for key, value in total_metrics.items():
            if value is None:
                total_metrics[key] = 0
        
        # Calcular métricas derivadas
        if total_metrics['total_impressions'] > 0:
            total_metrics['calculated_ctr'] = (total_metrics['total_clicks'] / total_metrics['total_impressions']) * 100
            total_metrics['calculated_cpm'] = (total_metrics['total_spend'] / total_metrics['total_impressions']) * 1000
        else:
            total_metrics['calculated_ctr'] = 0
            total_metrics['calculated_cpm'] = 0
        
        if total_metrics['total_clicks'] > 0:
            total_metrics['calculated_cpc'] = total_metrics['total_spend'] / total_metrics['total_clicks']
        else:
            total_metrics['calculated_cpc'] = 0
        
        if total_metrics['total_spend'] > 0 and total_metrics['total_conversion_values'] > 0:
            total_metrics['calculated_roas'] = total_metrics['total_conversion_values'] / total_metrics['total_spend']
        else:
            total_metrics['calculated_roas'] = 0
        
        # Dados para gráficos - últimos 7 dias
        chart_date_start = timezone.now() - timedelta(days=7)
        daily_insights = insights.filter(
            date_start__gte=chart_date_start.date()
        ).values('date_start').annotate(
            daily_spend=Sum('spend'),
            daily_impressions=Sum('impressions'),
            daily_clicks=Sum('clicks'),
            daily_conversions=Sum('conversions')
        ).order_by('date_start')
        
        # Preparar dados do gráfico
        chart_data = {
            'labels': [],
            'spend': [],
            'impressions': [],
            'clicks': [],
            'conversions': []
        }
        
        for insight in daily_insights:
            chart_data['labels'].append(insight['date_start'].strftime('%d/%m'))
            chart_data['spend'].append(float(insight['daily_spend'] or 0))
            chart_data['impressions'].append(insight['daily_impressions'] or 0)
            chart_data['clicks'].append(insight['daily_clicks'] or 0)
            chart_data['conversions'].append(insight['daily_conversions'] or 0)
        
        # Top 5 campanhas por gasto
        top_campaigns = []
        for campaign in campaigns[:5]:
            campaign_insights = insights.filter(campaign=campaign)
            campaign_spend = sum(i.spend for i in campaign_insights)
            campaign_conversions = sum(i.conversions for i in campaign_insights)
            
            if campaign_spend > 0:
                top_campaigns.append({
                    'name': campaign.name,
                    'spend': campaign_spend,
                    'conversions': campaign_conversions,
                    'status': campaign.status
                })
        
        # Ordenar por gasto
        top_campaigns.sort(key=lambda x: x['spend'], reverse=True)
        
        # Adicionar dados ao contexto
        context.update({
            'metrics': total_metrics,
            'chart_data': chart_data,
            'top_campaigns': top_campaigns[:5],
            'meta_accounts_count': meta_accounts.count(),
            'campaigns_count': campaigns.count(),
            'has_data': insights.exists(),
            'date_range': f"{date_start.strftime('%d/%m/%Y')} - {timezone.now().strftime('%d/%m/%Y')}"
        })
    
    return render(request, 'dashboard/home.html', context)
