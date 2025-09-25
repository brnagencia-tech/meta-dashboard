"""
Serviços para integração com a Meta Marketing API
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from django.utils import timezone
from django.conf import settings
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign as FBCampaign
from facebook_business.adobjects.adset import AdSet as FBAdSet
from facebook_business.adobjects.ad import Ad as FBAd
from facebook_business.exceptions import FacebookRequestError
from .models import (
    MetaApp, MetaAdAccount, Campaign, AdSet, Ad, 
    CampaignInsights, SyncLog
)

logger = logging.getLogger(__name__)


class MetaAPIService:
    """Serviço principal para interação com a Meta Marketing API"""
    
    def __init__(self, meta_ad_account: MetaAdAccount):
        self.meta_ad_account = meta_ad_account
        self.meta_app = meta_ad_account.meta_app
        self._api_initialized = False
        
    def _initialize_api(self):
        """Inicializa a API do Facebook com as credenciais da conta"""
        if not self._api_initialized:
            try:
                FacebookAdsApi.init(
                    app_id=self.meta_app.app_id,
                    app_secret=self.meta_app.get_app_secret(),
                    access_token=self.meta_ad_account.get_access_token()
                )
                self._api_initialized = True
                logger.info(f"API Meta inicializada para conta {self.meta_ad_account.account_id}")
            except Exception as e:
                logger.error(f"Erro ao inicializar API Meta: {str(e)}")
                raise
    
    def test_connection(self) -> Dict:
        """Testa a conexão com a API Meta"""
        try:
            self._initialize_api()
            account = AdAccount(self.meta_ad_account.formatted_account_id)
            account_info = account.api_get(fields=['name', 'currency', 'timezone_name'])
            
            return {
                'success': True,
                'account_info': {
                    'name': account_info.get('name'),
                    'currency': account_info.get('currency'),
                    'timezone': account_info.get('timezone_name'),
                }
            }
        except FacebookRequestError as e:
            logger.error(f"Erro na API Meta: {e}")
            return {
                'success': False,
                'error': f"Erro da API Meta: {e.api_error_message()}"
            }
        except Exception as e:
            logger.error(f"Erro geral: {e}")
            return {
                'success': False,
                'error': f"Erro de conexão: {str(e)}"
            }
    
    def sync_campaigns(self) -> SyncLog:
        """Sincroniza campanhas da conta Meta"""
        sync_log = SyncLog.objects.create(
            ad_account=self.meta_ad_account,
            sync_type='campaigns',
            status='SUCCESS',
            started_at=timezone.now()
        )
        
        try:
            self._initialize_api()
            account = AdAccount(self.meta_ad_account.formatted_account_id)
            
            # Buscar campanhas da API
            campaigns = account.get_campaigns(fields=[
                'id', 'name', 'objective', 'status', 'daily_budget', 
                'lifetime_budget', 'start_time', 'stop_time', 
                'created_time', 'updated_time'
            ])
            
            records_processed = 0
            records_created = 0
            records_updated = 0
            
            for fb_campaign in campaigns:
                records_processed += 1
                
                # Converter dados da API para o modelo Django
                campaign_data = {
                    'ad_account': self.meta_ad_account,
                    'name': fb_campaign.get('name', ''),
                    'objective': fb_campaign.get('objective', ''),
                    'status': fb_campaign.get('status', ''),
                    'daily_budget': fb_campaign.get('daily_budget'),
                    'lifetime_budget': fb_campaign.get('lifetime_budget'),
                    'start_time': self._parse_datetime(fb_campaign.get('start_time')),
                    'stop_time': self._parse_datetime(fb_campaign.get('stop_time')),
                    'created_time': self._parse_datetime(fb_campaign.get('created_time')),
                    'updated_time': self._parse_datetime(fb_campaign.get('updated_time')),
                }
                
                # Criar ou atualizar campanha
                campaign, created = Campaign.objects.update_or_create(
                    campaign_id=fb_campaign['id'],
                    defaults=campaign_data
                )
                
                if created:
                    records_created += 1
                else:
                    records_updated += 1
            
            # Atualizar log de sincronização
            sync_log.records_processed = records_processed
            sync_log.records_created = records_created
            sync_log.records_updated = records_updated
            sync_log.complete_sync('SUCCESS')
            
            # Atualizar timestamp da última sincronização
            self.meta_ad_account.last_sync = timezone.now()
            self.meta_ad_account.save()
            
            logger.info(f"Sincronização de campanhas concluída: {records_processed} processadas")
            
        except Exception as e:
            logger.error(f"Erro na sincronização de campanhas: {str(e)}")
            sync_log.complete_sync('ERROR', str(e))
        
        return sync_log
    
    def sync_adsets(self, campaign_ids: Optional[List[str]] = None) -> SyncLog:
        """Sincroniza conjuntos de anúncios"""
        sync_log = SyncLog.objects.create(
            ad_account=self.meta_ad_account,
            sync_type='adsets',
            status='SUCCESS',
            started_at=timezone.now()
        )
        
        try:
            self._initialize_api()
            
            # Determinar campanhas para sincronizar
            if campaign_ids:
                campaigns = Campaign.objects.filter(
                    ad_account=self.meta_ad_account,
                    campaign_id__in=campaign_ids
                )
            else:
                campaigns = Campaign.objects.filter(ad_account=self.meta_ad_account)
            
            records_processed = 0
            records_created = 0
            records_updated = 0
            
            for campaign in campaigns:
                fb_campaign = FBCampaign(campaign.campaign_id)
                
                adsets = fb_campaign.get_ad_sets(fields=[
                    'id', 'name', 'status', 'daily_budget', 'lifetime_budget',
                    'bid_amount', 'targeting', 'start_time', 'end_time',
                    'created_time', 'updated_time'
                ])
                
                for fb_adset in adsets:
                    records_processed += 1
                    
                    adset_data = {
                        'campaign': campaign,
                        'name': fb_adset.get('name', ''),
                        'status': fb_adset.get('status', ''),
                        'daily_budget': fb_adset.get('daily_budget'),
                        'lifetime_budget': fb_adset.get('lifetime_budget'),
                        'bid_amount': fb_adset.get('bid_amount'),
                        'targeting': fb_adset.get('targeting', {}),
                        'start_time': self._parse_datetime(fb_adset.get('start_time')),
                        'end_time': self._parse_datetime(fb_adset.get('end_time')),
                        'created_time': self._parse_datetime(fb_adset.get('created_time')),
                        'updated_time': self._parse_datetime(fb_adset.get('updated_time')),
                    }
                    
                    adset, created = AdSet.objects.update_or_create(
                        adset_id=fb_adset['id'],
                        defaults=adset_data
                    )
                    
                    if created:
                        records_created += 1
                    else:
                        records_updated += 1
            
            sync_log.records_processed = records_processed
            sync_log.records_created = records_created
            sync_log.records_updated = records_updated
            sync_log.complete_sync('SUCCESS')
            
            logger.info(f"Sincronização de adsets concluída: {records_processed} processados")
            
        except Exception as e:
            logger.error(f"Erro na sincronização de adsets: {str(e)}")
            sync_log.complete_sync('ERROR', str(e))
        
        return sync_log
    
    def sync_insights(self, date_start: datetime = None, date_end: datetime = None) -> SyncLog:
        """Sincroniza insights/métricas das campanhas"""
        if not date_start:
            date_start = timezone.now() - timedelta(days=30)
        if not date_end:
            date_end = timezone.now()
        
        sync_log = SyncLog.objects.create(
            ad_account=self.meta_ad_account,
            sync_type='insights',
            status='SUCCESS',
            started_at=timezone.now()
        )
        
        try:
            self._initialize_api()
            
            campaigns = Campaign.objects.filter(ad_account=self.meta_ad_account)
            records_processed = 0
            records_created = 0
            records_updated = 0
            
            for campaign in campaigns:
                fb_campaign = FBCampaign(campaign.campaign_id)
                
                # Buscar insights da campanha
                insights = fb_campaign.get_insights(
                    fields=[
                        'impressions', 'clicks', 'spend', 'reach', 'frequency',
                        'actions', 'conversions', 'conversion_values', 'ctr',
                        'cpc', 'cpm', 'cpp'
                    ],
                    params={
                        'time_range': {
                            'since': date_start.strftime('%Y-%m-%d'),
                            'until': date_end.strftime('%Y-%m-%d')
                        },
                        'level': 'campaign'
                    }
                )
                
                for insight in insights:
                    records_processed += 1
                    
                    # Processar ações (conversões)
                    actions_data = {}
                    conversions = 0
                    conversion_values = 0
                    
                    if 'actions' in insight:
                        for action in insight['actions']:
                            action_type = action.get('action_type')
                            value = float(action.get('value', 0))
                            actions_data[action_type] = value
                            
                            # Somar conversões relevantes
                            if action_type in ['purchase', 'lead', 'complete_registration']:
                                conversions += value
                    
                    if 'conversion_values' in insight:
                        for conv_value in insight['conversion_values']:
                            conversion_values += float(conv_value.get('value', 0))
                    
                    insight_data = {
                        'campaign': campaign,
                        'date_start': date_start.date(),
                        'date_stop': date_end.date(),
                        'impressions': int(insight.get('impressions', 0)),
                        'clicks': int(insight.get('clicks', 0)),
                        'spend': float(insight.get('spend', 0)),
                        'reach': int(insight.get('reach', 0)),
                        'frequency': float(insight.get('frequency', 0)),
                        'actions': actions_data,
                        'conversions': conversions,
                        'conversion_values': conversion_values,
                        'ctr': float(insight.get('ctr', 0)),
                        'cpc': float(insight.get('cpc', 0)),
                        'cpm': float(insight.get('cpm', 0)),
                        'cpp': float(insight.get('cpp', 0)),
                    }
                    
                    campaign_insight, created = CampaignInsights.objects.update_or_create(
                        campaign=campaign,
                        date_start=date_start.date(),
                        date_stop=date_end.date(),
                        defaults=insight_data
                    )
                    
                    if created:
                        records_created += 1
                    else:
                        records_updated += 1
            
            sync_log.records_processed = records_processed
            sync_log.records_created = records_created
            sync_log.records_updated = records_updated
            sync_log.complete_sync('SUCCESS')
            
            logger.info(f"Sincronização de insights concluída: {records_processed} processados")
            
        except Exception as e:
            logger.error(f"Erro na sincronização de insights: {str(e)}")
            sync_log.complete_sync('ERROR', str(e))
        
        return sync_log
    
    def full_sync(self) -> Dict[str, SyncLog]:
        """Executa sincronização completa (campanhas, adsets e insights)"""
        logger.info(f"Iniciando sincronização completa para conta {self.meta_ad_account.account_id}")
        
        results = {}
        
        # 1. Sincronizar campanhas
        results['campaigns'] = self.sync_campaigns()
        
        # 2. Sincronizar adsets (se campanhas foram sincronizadas com sucesso)
        if results['campaigns'].status == 'SUCCESS':
            results['adsets'] = self.sync_adsets()
        
        # 3. Sincronizar insights dos últimos 30 dias
        results['insights'] = self.sync_insights()
        
        logger.info("Sincronização completa finalizada")
        return results
    
    def _parse_datetime(self, datetime_str: str) -> Optional[datetime]:
        """Converte string de datetime da API Meta para objeto datetime"""
        if not datetime_str:
            return None
        
        try:
            # Formato típico da API Meta: "2023-01-01T00:00:00+0000"
            return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            try:
                # Formato alternativo
                return datetime.strptime(datetime_str, '%Y-%m-%dT%H:%M:%S%z')
            except ValueError:
                logger.warning(f"Não foi possível converter datetime: {datetime_str}")
                return None


class MetaAccountManager:
    """Gerenciador para múltiplas contas Meta de um cliente"""
    
    def __init__(self, client):
        self.client = client
    
    def get_active_accounts(self) -> List[MetaAdAccount]:
        """Retorna todas as contas Meta ativas do cliente"""
        return MetaAdAccount.objects.filter(
            client=self.client,
            is_active=True
        )
    
    def sync_all_accounts(self) -> Dict[str, Dict]:
        """Sincroniza todas as contas ativas do cliente"""
        results = {}
        
        for account in self.get_active_accounts():
            try:
                service = MetaAPIService(account)
                results[account.account_id] = service.full_sync()
                logger.info(f"Conta {account.account_id} sincronizada com sucesso")
            except Exception as e:
                logger.error(f"Erro ao sincronizar conta {account.account_id}: {str(e)}")
                results[account.account_id] = {'error': str(e)}
        
        return results
    
    def get_consolidated_metrics(self, date_start: datetime = None, date_end: datetime = None) -> Dict:
        """Retorna métricas consolidadas de todas as contas do cliente"""
        if not date_start:
            date_start = timezone.now() - timedelta(days=30)
        if not date_end:
            date_end = timezone.now()
        
        accounts = self.get_active_accounts()
        campaigns = Campaign.objects.filter(ad_account__in=accounts)
        
        insights = CampaignInsights.objects.filter(
            campaign__in=campaigns,
            date_start__gte=date_start.date(),
            date_stop__lte=date_end.date()
        )
        
        # Agregar métricas
        total_metrics = {
            'impressions': sum(i.impressions for i in insights),
            'clicks': sum(i.clicks for i in insights),
            'spend': sum(i.spend for i in insights),
            'reach': sum(i.reach for i in insights),
            'conversions': sum(i.conversions for i in insights),
            'conversion_values': sum(i.conversion_values for i in insights),
            'campaigns_count': campaigns.count(),
            'accounts_count': accounts.count(),
        }
        
        # Calcular métricas derivadas
        if total_metrics['impressions'] > 0:
            total_metrics['ctr'] = (total_metrics['clicks'] / total_metrics['impressions']) * 100
            total_metrics['cpm'] = (total_metrics['spend'] / total_metrics['impressions']) * 1000
        
        if total_metrics['clicks'] > 0:
            total_metrics['cpc'] = total_metrics['spend'] / total_metrics['clicks']
        
        if total_metrics['conversions'] > 0:
            total_metrics['cpp'] = total_metrics['spend'] / total_metrics['conversions']
        
        if total_metrics['spend'] > 0 and total_metrics['conversion_values'] > 0:
            total_metrics['roas'] = total_metrics['conversion_values'] / total_metrics['spend']
        
        return total_metrics
