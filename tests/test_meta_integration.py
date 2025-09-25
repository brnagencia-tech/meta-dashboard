import pytest
from unittest.mock import Mock, patch
from django.test import TestCase, Client as TestClient
from django.urls import reverse
from decimal import Decimal
from meta_integration.models import MetaAccount, Campaign, AdSet, AdInsight
from meta_integration.services import MetaAdsService
from .factories import (
    UserFactory, MetaAccountFactory, CampaignFactory, 
    AdSetFactory, AdInsightFactory
)


@pytest.mark.django_db
class TestMetaAccountModel:
    """Testes para o modelo MetaAccount"""
    
    def test_create_meta_account(self):
        """Testa criação de conta Meta"""
        account = MetaAccountFactory()
        assert account.client
        assert account.account_id
        assert account.name
        assert account.currency == 'BRL'
        assert account.is_active
    
    def test_meta_account_str_representation(self):
        """Testa representação string da conta Meta"""
        account = MetaAccountFactory(name='Conta Teste')
        expected = f"Conta Teste ({account.account_id})"
        assert str(account) == expected
    
    def test_encrypt_decrypt_tokens(self):
        """Testa criptografia de tokens"""
        account = MetaAccountFactory()
        original_token = 'test_token_123'
        
        # Definir token (deve ser criptografado)
        account.access_token = original_token
        account.save()
        
        # Verificar que foi criptografado no banco
        account.refresh_from_db()
        assert account._access_token != original_token
        
        # Verificar que descriptografa corretamente
        assert account.access_token == original_token
    
    def test_account_status_methods(self):
        """Testa métodos de status da conta"""
        account = MetaAccountFactory(is_active=True)
        
        # Testar ativação/desativação
        account.deactivate()
        assert not account.is_active
        
        account.activate()
        assert account.is_active


@pytest.mark.django_db
class TestCampaignModel:
    """Testes para o modelo Campaign"""
    
    def test_create_campaign(self):
        """Testa criação de campanha"""
        campaign = CampaignFactory()
        assert campaign.meta_account
        assert campaign.campaign_id
        assert campaign.name
        assert campaign.objective == 'CONVERSIONS'
        assert campaign.status == 'ACTIVE'
    
    def test_campaign_str_representation(self):
        """Testa representação string da campanha"""
        campaign = CampaignFactory(name='Campanha Teste')
        expected = f"Campanha Teste ({campaign.campaign_id})"
        assert str(campaign) == expected
    
    def test_campaign_budget_formatting(self):
        """Testa formatação de orçamento"""
        campaign = CampaignFactory(daily_budget=5000)  # R$ 50,00
        assert campaign.daily_budget == 5000


@pytest.mark.django_db
class TestAdInsightModel:
    """Testes para o modelo AdInsight"""
    
    def test_create_ad_insight(self):
        """Testa criação de insight de anúncio"""
        insight = AdInsightFactory()
        assert insight.meta_account
        assert insight.campaign
        assert insight.date
        assert insight.impressions > 0
        assert insight.spend > 0
    
    def test_calculated_metrics(self):
        """Testa métricas calculadas"""
        insight = AdInsightFactory(
            impressions=10000,
            clicks=100,
            spend=Decimal('50.00'),
            conversions=5
        )
        
        # CTR = (clicks / impressions) * 100
        assert insight.ctr == 1.0
        
        # CPC = spend / clicks
        assert insight.cpc == Decimal('0.50')
        
        # CPM = (spend / impressions) * 1000
        assert insight.cpm == Decimal('5.00')
        
        # Conversion Rate = (conversions / clicks) * 100
        assert insight.conversion_rate == 5.0
    
    def test_zero_division_handling(self):
        """Testa tratamento de divisão por zero"""
        insight = AdInsightFactory(
            impressions=0,
            clicks=0,
            spend=Decimal('0.00'),
            conversions=0
        )
        
        assert insight.ctr == 0
        assert insight.cpc == 0
        assert insight.cpm == 0
        assert insight.conversion_rate == 0


@pytest.mark.django_db
class TestMetaAdsService:
    """Testes para o serviço MetaAdsService"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.account = MetaAccountFactory()
        self.service = MetaAdsService(self.account)
    
    @patch('meta_integration.services.FacebookAdsApi')
    def test_service_initialization(self, mock_api):
        """Testa inicialização do serviço"""
        service = MetaAdsService(self.account)
        assert service.account == self.account
        mock_api.init.assert_called_once()
    
    @patch('meta_integration.services.AdAccount')
    def test_test_connection_success(self, mock_ad_account):
        """Testa conexão bem-sucedida"""
        # Mock da resposta da API
        mock_account = Mock()
        mock_account.get.return_value = {
            'id': self.account.account_id,
            'name': 'Test Account'
        }
        mock_ad_account.return_value = mock_account
        
        result = self.service.test_connection()
        assert result['success'] is True
        assert 'Test Account' in result['message']
    
    @patch('meta_integration.services.AdAccount')
    def test_test_connection_failure(self, mock_ad_account):
        """Testa falha na conexão"""
        # Mock de erro da API
        mock_ad_account.side_effect = Exception('API Error')
        
        result = self.service.test_connection()
        assert result['success'] is False
        assert 'API Error' in result['error']
    
    @patch('meta_integration.services.AdAccount')
    def test_sync_campaigns(self, mock_ad_account):
        """Testa sincronização de campanhas"""
        # Mock da resposta da API
        mock_campaigns = [
            {
                'id': '123456789',
                'name': 'Test Campaign',
                'objective': 'CONVERSIONS',
                'status': 'ACTIVE',
                'daily_budget': '5000'
            }
        ]
        
        mock_account = Mock()
        mock_account.get_campaigns.return_value = mock_campaigns
        mock_ad_account.return_value = mock_account
        
        result = self.service.sync_campaigns()
        
        assert result['success'] is True
        assert result['campaigns_synced'] == 1
        
        # Verificar se a campanha foi criada no banco
        campaign = Campaign.objects.get(campaign_id='123456789')
        assert campaign.name == 'Test Campaign'
        assert campaign.meta_account == self.account
    
    @patch('meta_integration.services.AdAccount')
    def test_sync_insights(self, mock_ad_account):
        """Testa sincronização de insights"""
        # Criar campanha existente
        campaign = CampaignFactory(meta_account=self.account)
        
        # Mock da resposta da API
        mock_insights = [
            {
                'campaign_id': campaign.campaign_id,
                'date_start': '2023-01-01',
                'impressions': '10000',
                'clicks': '100',
                'spend': '50.00',
                'conversions': '5'
            }
        ]
        
        mock_account = Mock()
        mock_account.get_insights.return_value = mock_insights
        mock_ad_account.return_value = mock_account
        
        result = self.service.sync_insights()
        
        assert result['success'] is True
        assert result['insights_synced'] == 1
        
        # Verificar se o insight foi criado no banco
        insight = AdInsight.objects.get(
            campaign=campaign,
            date='2023-01-01'
        )
        assert insight.impressions == 10000
        assert insight.clicks == 100


@pytest.mark.django_db
class TestMetaIntegrationViews:
    """Testes para views da integração Meta"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory()
        self.user.set_password('testpass123')
        self.user.save()
        
        self.meta_account = MetaAccountFactory(client=self.user.client)
    
    def test_accounts_list_view(self):
        """Testa view de lista de contas"""
        self.client.login(username=self.user.username, password='testpass123')
        
        response = self.client.get(reverse('meta_integration:accounts_list'))
        assert response.status_code == 200
        assert self.meta_account.name in response.content.decode()
    
    def test_test_connection_ajax(self):
        """Testa teste de conexão via AJAX"""
        self.client.login(username=self.user.username, password='testpass123')
        
        with patch('meta_integration.views.MetaAdsService') as mock_service:
            mock_service.return_value.test_connection.return_value = {
                'success': True,
                'message': 'Conexão bem-sucedida'
            }
            
            response = self.client.post(
                reverse('meta_integration:test_connection'),
                {'account_id': self.meta_account.id},
                HTTP_X_REQUESTED_WITH='XMLHttpRequest'
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data['success'] is True
    
    def test_sync_campaigns_ajax(self):
        """Testa sincronização de campanhas via AJAX"""
        self.client.login(username=self.user.username, password='testpass123')
        
        with patch('meta_integration.views.MetaAdsService') as mock_service:
            mock_service.return_value.sync_campaigns.return_value = {
                'success': True,
                'campaigns_synced': 5
            }
            
            response = self.client.post(
                reverse('meta_integration:sync_campaigns'),
                {'account_id': self.meta_account.id},
                HTTP_X_REQUESTED_WITH='XMLHttpRequest'
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data['success'] is True
            assert data['campaigns_synced'] == 5
    
    def test_unauthorized_access(self):
        """Testa acesso não autorizado"""
        # Usuário de outro cliente
        other_user = UserFactory()
        other_user.set_password('testpass123')
        other_user.save()
        
        self.client.login(username=other_user.username, password='testpass123')
        
        response = self.client.post(
            reverse('meta_integration:test_connection'),
            {'account_id': self.meta_account.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        
        assert response.status_code == 404  # Conta não encontrada para este cliente


@pytest.mark.integration
@pytest.mark.django_db
class TestMetaIntegrationFlow:
    """Testes de integração para fluxo completo da Meta"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory()
        self.user.set_password('testpass123')
        self.user.save()
    
    def test_complete_meta_integration_flow(self):
        """Testa fluxo completo de integração Meta"""
        self.client.login(username=self.user.username, password='testpass123')
        
        # 1. Criar conta Meta
        meta_account = MetaAccountFactory(client=self.user.client)
        
        # 2. Acessar lista de contas
        response = self.client.get(reverse('meta_integration:accounts_list'))
        assert response.status_code == 200
        assert meta_account.name in response.content.decode()
        
        # 3. Testar conexão (mock)
        with patch('meta_integration.views.MetaAdsService') as mock_service:
            mock_service.return_value.test_connection.return_value = {
                'success': True,
                'message': 'Conexão bem-sucedida'
            }
            
            response = self.client.post(
                reverse('meta_integration:test_connection'),
                {'account_id': meta_account.id},
                HTTP_X_REQUESTED_WITH='XMLHttpRequest'
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data['success'] is True
        
        # 4. Sincronizar campanhas (mock)
        with patch('meta_integration.views.MetaAdsService') as mock_service:
            mock_service.return_value.sync_campaigns.return_value = {
                'success': True,
                'campaigns_synced': 3
            }
            
            response = self.client.post(
                reverse('meta_integration:sync_campaigns'),
                {'account_id': meta_account.id},
                HTTP_X_REQUESTED_WITH='XMLHttpRequest'
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data['campaigns_synced'] == 3


@pytest.mark.api
@pytest.mark.django_db
class TestMetaAPIIntegration:
    """Testes para integração com API da Meta (requer configuração)"""
    
    @pytest.mark.skip(reason="Requer credenciais reais da Meta API")
    def test_real_api_connection(self):
        """Testa conexão real com a API da Meta"""
        # Este teste seria executado apenas com credenciais reais
        # em ambiente de desenvolvimento/staging
        pass
    
    def test_api_error_handling(self):
        """Testa tratamento de erros da API"""
        account = MetaAccountFactory()
        service = MetaAdsService(account)
        
        with patch('meta_integration.services.FacebookAdsApi') as mock_api:
            mock_api.init.side_effect = Exception("API Error")
            
            result = service.test_connection()
            assert result['success'] is False
            assert 'API Error' in result['error']
