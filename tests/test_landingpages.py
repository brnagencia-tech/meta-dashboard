import pytest
from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from landingpages.models import LandingPage, LandingPageLead, ClientBranding
from .factories import (
    UserFactory, LandingPageFactory, LandingPageLeadFactory, 
    ClientBrandingFactory
)

User = get_user_model()


@pytest.mark.django_db
class TestLandingPageModel:
    """Testes para o modelo LandingPage"""
    
    def test_create_landing_page(self):
        """Testa criação de landing page"""
        lp = LandingPageFactory()
        assert lp.client
        assert lp.name
        assert lp.slug
        assert lp.status == 'ACTIVE'
        assert lp.access_type == 'PUBLIC'
    
    def test_landing_page_str_representation(self):
        """Testa representação string da landing page"""
        lp = LandingPageFactory(name='LP Teste')
        expected = f"LP Teste ({lp.client.name})"
        assert str(lp) == expected
    
    def test_conversion_rate_calculation(self):
        """Testa cálculo da taxa de conversão"""
        lp = LandingPageFactory(views_count=1000, conversions_count=50)
        assert lp.conversion_rate == 5.0
        
        # Teste com zero visualizações
        lp_zero = LandingPageFactory(views_count=0, conversions_count=0)
        assert lp_zero.conversion_rate == 0
    
    def test_increment_views(self):
        """Testa incremento de visualizações"""
        lp = LandingPageFactory(views_count=10)
        initial_count = lp.views_count
        
        lp.increment_views()
        assert lp.views_count == initial_count + 1
    
    def test_increment_conversions(self):
        """Testa incremento de conversões"""
        lp = LandingPageFactory(conversions_count=5)
        initial_count = lp.conversions_count
        
        lp.increment_conversions()
        assert lp.conversions_count == initial_count + 1
    
    def test_get_absolute_url(self):
        """Testa URL absoluta da landing page"""
        lp = LandingPageFactory(slug='minha-lp')
        assert lp.get_absolute_url() == '/lp/minha-lp/'


@pytest.mark.django_db
class TestLandingPageLeadModel:
    """Testes para o modelo LandingPageLead"""
    
    def test_create_lead(self):
        """Testa criação de lead"""
        lead = LandingPageLeadFactory()
        assert lead.landing_page
        assert lead.name
        assert lead.email
        assert lead.ip_address
        assert lead.created_at
    
    def test_lead_str_representation(self):
        """Testa representação string do lead"""
        lead = LandingPageLeadFactory(
            name='João Silva',
            email='joao@teste.com'
        )
        expected = f"João Silva (joao@teste.com) - {lead.landing_page.name}"
        assert str(lead) == expected


@pytest.mark.django_db
class TestClientBrandingModel:
    """Testes para o modelo ClientBranding"""
    
    def test_create_branding(self):
        """Testa criação de branding"""
        branding = ClientBrandingFactory()
        assert branding.client
        assert branding.primary_color == '#1877f2'
        assert branding.secondary_color == '#42a5f5'
        assert branding.accent_color == '#4caf50'
    
    def test_branding_str_representation(self):
        """Testa representação string do branding"""
        branding = ClientBrandingFactory()
        expected = f"Branding - {branding.client.name}"
        assert str(branding) == expected
    
    def test_get_logo_url(self):
        """Testa obtenção da URL do logo"""
        branding = ClientBrandingFactory()
        
        # Sem logo
        assert branding.get_logo_url() is None
        
        # Com logo (mock)
        branding.logo = SimpleUploadedFile(
            "logo.png", 
            b"fake image content", 
            content_type="image/png"
        )
        branding.save()
        
        assert branding.get_logo_url() is not None
        assert 'logo.png' in branding.get_logo_url()


@pytest.mark.django_db
class TestLandingPageViews:
    """Testes para views de landing pages"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory()
        self.user.set_password('testpass123')
        self.user.save()
        
        # Criar arquivo HTML de teste
        self.html_content = """
        <!DOCTYPE html>
        <html>
        <head><title>Test LP</title></head>
        <body>
            <h1>Test Landing Page</h1>
            <form data-lead-capture="true">
                <input type="text" name="name" required>
                <input type="email" name="email" required>
                <button type="submit">Enviar</button>
            </form>
        </body>
        </html>
        """
        
        self.html_file = SimpleUploadedFile(
            "test.html",
            self.html_content.encode('utf-8'),
            content_type="text/html"
        )
    
    def test_landing_pages_list_view(self):
        """Testa view de lista de landing pages"""
        self.client.login(username=self.user.username, password='testpass123')
        
        # Criar landing page para o cliente
        lp = LandingPageFactory(client=self.user.client)
        
        response = self.client.get(reverse('landingpages:list'))
        assert response.status_code == 200
        assert lp.name in response.content.decode()
    
    def test_landing_page_detail_view(self):
        """Testa view de detalhes da landing page"""
        self.client.login(username=self.user.username, password='testpass123')
        
        lp = LandingPageFactory(client=self.user.client)
        
        response = self.client.get(
            reverse('landingpages:detail', kwargs={'lp_id': lp.id})
        )
        assert response.status_code == 200
        assert lp.name in response.content.decode()
    
    def test_serve_landing_page_public(self):
        """Testa servir landing page pública"""
        lp = LandingPageFactory(
            status='ACTIVE',
            access_type='PUBLIC',
            slug='test-lp'
        )
        
        # Mock do arquivo HTML
        with pytest.mock.patch('builtins.open', pytest.mock.mock_open(read_data=self.html_content)):
            response = self.client.get(f'/lp/{lp.slug}/')
            assert response.status_code == 200
            assert 'Test Landing Page' in response.content.decode()
    
    def test_serve_landing_page_password_protected(self):
        """Testa landing page protegida por senha"""
        lp = LandingPageFactory(
            status='ACTIVE',
            access_type='PASSWORD',
            password='senha123',
            slug='protected-lp'
        )
        
        # Acesso sem senha - deve mostrar formulário
        response = self.client.get(f'/lp/{lp.slug}/')
        assert response.status_code == 200
        assert 'password' in response.content.decode().lower()
        
        # Acesso com senha incorreta
        response = self.client.post(f'/lp/{lp.slug}/', {
            'password': 'senha_errada'
        })
        assert response.status_code == 200
        assert 'Senha incorreta' in response.content.decode()
        
        # Acesso com senha correta
        response = self.client.post(f'/lp/{lp.slug}/', {
            'password': 'senha123'
        })
        # Deve definir sessão e permitir acesso
        assert f'lp_access_{lp.id}' in self.client.session
    
    def test_serve_landing_page_private(self):
        """Testa landing page privada"""
        lp = LandingPageFactory(
            status='ACTIVE',
            access_type='PRIVATE',
            slug='private-lp'
        )
        
        response = self.client.get(f'/lp/{lp.slug}/')
        assert response.status_code == 403  # Forbidden
    
    def test_serve_landing_page_inactive(self):
        """Testa landing page inativa"""
        lp = LandingPageFactory(
            status='INACTIVE',
            slug='inactive-lp'
        )
        
        response = self.client.get(f'/lp/{lp.slug}/')
        assert response.status_code == 404
    
    def test_capture_lead(self):
        """Testa captura de lead"""
        lp = LandingPageFactory(
            status='ACTIVE',
            slug='capture-test'
        )
        
        lead_data = {
            'landing_page_slug': lp.slug,
            'name': 'João Silva',
            'email': 'joao@teste.com',
            'phone': '11999999999',
            'message': 'Teste de captura'
        }
        
        response = self.client.post(
            reverse('landingpages:capture_lead'),
            lead_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        
        # Verificar se o lead foi criado
        lead = LandingPageLead.objects.get(email='joao@teste.com')
        assert lead.name == 'João Silva'
        assert lead.landing_page == lp
        
        # Verificar se o contador de conversões foi incrementado
        lp.refresh_from_db()
        assert lp.conversions_count == 1
    
    def test_capture_lead_missing_data(self):
        """Testa captura de lead com dados faltando"""
        lp = LandingPageFactory(status='ACTIVE', slug='test-lp')
        
        # Dados incompletos (sem email)
        lead_data = {
            'landing_page_slug': lp.slug,
            'name': 'João Silva'
        }
        
        response = self.client.post(
            reverse('landingpages:capture_lead'),
            lead_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is False
        assert 'obrigatórios' in data['error']
    
    def test_export_leads(self):
        """Testa exportação de leads"""
        self.client.login(username=self.user.username, password='testpass123')
        
        lp = LandingPageFactory(client=self.user.client)
        
        # Criar alguns leads
        for i in range(3):
            LandingPageLeadFactory(
                landing_page=lp,
                email=f'lead{i}@teste.com'
            )
        
        response = self.client.get(
            reverse('landingpages:export_leads', kwargs={'lp_id': lp.id})
        )
        
        assert response.status_code == 200
        assert response['Content-Type'] == 'text/csv'
        assert 'attachment' in response['Content-Disposition']
        
        # Verificar conteúdo CSV
        content = response.content.decode('utf-8')
        assert 'Nome,Email' in content
        assert 'lead0@teste.com' in content


@pytest.mark.django_db
class TestBrandingViews:
    """Testes para views de branding"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory(role='PROPRIETARIO')
        self.user.set_password('testpass123')
        self.user.save()
    
    def test_branding_settings_get(self):
        """Testa acesso às configurações de branding"""
        self.client.login(username=self.user.username, password='testpass123')
        
        response = self.client.get(reverse('landingpages:branding_settings'))
        assert response.status_code == 200
        assert 'branding' in response.context
    
    def test_branding_settings_post(self):
        """Testa atualização das configurações de branding"""
        self.client.login(username=self.user.username, password='testpass123')
        
        branding_data = {
            'primary_color': '#ff0000',
            'secondary_color': '#00ff00',
            'accent_color': '#0000ff',
            'meta_title': 'Meu Dashboard',
            'meta_description': 'Dashboard personalizado'
        }
        
        response = self.client.post(
            reverse('landingpages:branding_settings'),
            branding_data
        )
        
        assert response.status_code == 302  # Redirect após sucesso
        
        # Verificar se as configurações foram salvas
        branding = ClientBranding.objects.get(client=self.user.client)
        assert branding.primary_color == '#ff0000'
        assert branding.meta_title == 'Meu Dashboard'
    
    def test_branding_settings_gestor_forbidden(self):
        """Testa que gestor não pode acessar configurações de branding"""
        gestor = UserFactory(role='GESTOR', client=self.user.client)
        gestor.set_password('testpass123')
        gestor.save()
        
        self.client.login(username=gestor.username, password='testpass123')
        
        response = self.client.get(reverse('landingpages:branding_settings'))
        assert response.status_code == 403  # Forbidden


@pytest.mark.django_db
class TestPixelInjection:
    """Testes para injeção de pixels"""
    
    def test_facebook_pixel_injection(self):
        """Testa injeção do Facebook Pixel"""
        from landingpages.views import inject_tracking_codes
        
        lp = LandingPageFactory(facebook_pixel_id='123456789')
        
        html_content = """
        <html>
        <head><title>Test</title></head>
        <body><h1>Test</h1></body>
        </html>
        """
        
        result = inject_tracking_codes(html_content, lp, None)
        
        assert 'fbq(' in result
        assert '123456789' in result
        assert 'facebook.net/en_US/fbevents.js' in result
    
    def test_google_analytics_injection(self):
        """Testa injeção do Google Analytics"""
        from landingpages.views import inject_tracking_codes
        
        lp = LandingPageFactory(google_analytics_id='GA-123456789')
        
        html_content = """
        <html>
        <head><title>Test</title></head>
        <body><h1>Test</h1></body>
        </html>
        """
        
        result = inject_tracking_codes(html_content, lp, None)
        
        assert 'gtag(' in result
        assert 'GA-123456789' in result
        assert 'googletagmanager.com/gtag/js' in result
    
    def test_custom_code_injection(self):
        """Testa injeção de código personalizado"""
        from landingpages.views import inject_tracking_codes
        
        lp = LandingPageFactory(
            custom_head_code='<meta name="custom" content="test">',
            custom_body_code='<script>console.log("test");</script>'
        )
        
        html_content = """
        <html>
        <head><title>Test</title></head>
        <body><h1>Test</h1></body>
        </html>
        """
        
        result = inject_tracking_codes(html_content, lp, None)
        
        assert '<meta name="custom" content="test">' in result
        assert '<script>console.log("test");</script>' in result


@pytest.mark.integration
@pytest.mark.django_db
class TestLandingPageFlow:
    """Testes de integração para fluxo completo de landing pages"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory()
        self.user.set_password('testpass123')
        self.user.save()
    
    def test_complete_landing_page_flow(self):
        """Testa fluxo completo de landing page"""
        self.client.login(username=self.user.username, password='testpass123')
        
        # 1. Criar landing page
        lp = LandingPageFactory(
            client=self.user.client,
            status='ACTIVE',
            access_type='PUBLIC',
            slug='test-flow'
        )
        
        # 2. Acessar lista de landing pages
        response = self.client.get(reverse('landingpages:list'))
        assert response.status_code == 200
        assert lp.name in response.content.decode()
        
        # 3. Ver detalhes da landing page
        response = self.client.get(
            reverse('landingpages:detail', kwargs={'lp_id': lp.id})
        )
        assert response.status_code == 200
        
        # 4. Capturar lead
        lead_data = {
            'landing_page_slug': lp.slug,
            'name': 'Teste Flow',
            'email': 'flow@teste.com'
        }
        
        response = self.client.post(
            reverse('landingpages:capture_lead'),
            lead_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        
        # 5. Exportar leads
        response = self.client.get(
            reverse('landingpages:export_leads', kwargs={'lp_id': lp.id})
        )
        
        assert response.status_code == 200
        assert 'flow@teste.com' in response.content.decode()
