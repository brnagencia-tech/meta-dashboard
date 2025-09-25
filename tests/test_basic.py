import pytest
from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import Client

User = get_user_model()


@pytest.mark.django_db
class TestBasicFunctionality:
    """Testes básicos para verificar funcionalidade principal"""
    
    def test_create_client(self):
        """Testa criação de cliente"""
        client = Client.objects.create(
            name='Teste Cliente',
            primary_color='#1877f2',
            secondary_color='#42a5f5'
        )
        assert client.name == 'Teste Cliente'
        assert client.is_active is True
    
    def test_create_user(self):
        """Testa criação de usuário"""
        client = Client.objects.create(name='Teste Cliente')
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            client=client,
            role='PROPRIETARIO'
        )
        assert user.username == 'testuser'
        assert user.client == client
        assert user.role == 'PROPRIETARIO'
    
    def test_create_master_user(self):
        """Testa criação de usuário master"""
        user = User.objects.create_user(
            username='master',
            email='master@example.com',
            password='masterpass123',
            role='MASTER',
            is_master=True
        )
        assert user.role == 'MASTER'
        assert user.is_master is True
        assert user.client is None


@pytest.mark.django_db
class TestAuthentication:
    """Testes básicos de autenticação"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.test_client = Client.objects.create(name='Teste Cliente')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            client=self.test_client,
            role='PROPRIETARIO'
        )
    
    def test_login_page_loads(self):
        """Testa se a página de login carrega"""
        response = self.client.get('/accounts/login/')
        assert response.status_code == 200
    
    def test_successful_login(self):
        """Testa login bem-sucedido"""
        response = self.client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        # Deve redirecionar após login bem-sucedido
        assert response.status_code == 302
    
    def test_failed_login(self):
        """Testa login com credenciais inválidas"""
        response = self.client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        # Deve permanecer na página de login
        assert response.status_code == 200
    
    def test_dashboard_requires_login(self):
        """Testa que o dashboard requer login"""
        response = self.client.get('/dashboard/')
        # Deve redirecionar para login
        assert response.status_code == 302
        assert '/accounts/login/' in response.url
    
    def test_dashboard_access_after_login(self):
        """Testa acesso ao dashboard após login"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/dashboard/')
        assert response.status_code == 200


@pytest.mark.django_db
class TestUserPermissions:
    """Testes básicos de permissões"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        
        # Criar cliente
        self.test_client = Client.objects.create(name='Teste Cliente')
        
        # Criar usuários
        self.master = User.objects.create_user(
            username='master',
            email='master@example.com',
            password='masterpass123',
            role='MASTER',
            is_master=True
        )
        
        self.proprietario = User.objects.create_user(
            username='proprietario',
            email='proprietario@example.com',
            password='proppass123',
            client=self.test_client,
            role='PROPRIETARIO'
        )
        
        self.gestor = User.objects.create_user(
            username='gestor',
            email='gestor@example.com',
            password='gestorpass123',
            client=self.test_client,
            role='GESTOR'
        )
    
    def test_master_permissions(self):
        """Testa permissões do usuário master"""
        assert self.master.is_master is True
        assert self.master.can_manage_users is True
        assert self.master.client is None
    
    def test_proprietario_permissions(self):
        """Testa permissões do proprietário"""
        assert self.proprietario.is_master is False
        assert self.proprietario.can_manage_users is True
        assert self.proprietario.client == self.test_client
    
    def test_gestor_permissions(self):
        """Testa permissões do gestor"""
        assert self.gestor.is_master is False
        assert self.gestor.can_manage_users is False
        assert self.gestor.client == self.test_client
    
    def test_user_isolation(self):
        """Testa isolamento entre clientes"""
        client2 = Client.objects.create(name='Cliente 2')
        user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='pass123',
            client=client2,
            role='PROPRIETARIO'
        )
        
        # Usuários de clientes diferentes devem estar isolados
        assert self.proprietario.client != user2.client


@pytest.mark.django_db
class TestModels:
    """Testes básicos dos modelos"""
    
    def test_client_str_representation(self):
        """Testa representação string do cliente"""
        client = Client.objects.create(name='Empresa Teste')
        assert str(client) == 'Empresa Teste'
    
    def test_user_str_representation(self):
        """Testa representação string do usuário"""
        client = Client.objects.create(name='Teste Cliente')
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            first_name='João',
            last_name='Silva',
            client=client
        )
        assert str(user) == 'João Silva'
    
    def test_user_get_full_name(self):
        """Testa método get_full_name"""
        client = Client.objects.create(name='Teste Cliente')
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            first_name='Maria',
            last_name='Santos',
            client=client
        )
        assert user.get_full_name() == 'Maria Santos'


@pytest.mark.integration
@pytest.mark.django_db
class TestCompleteFlow:
    """Teste de integração do fluxo completo"""
    
    def test_user_journey(self):
        """Testa jornada completa do usuário"""
        client = TestClient()
        
        # 1. Criar cliente e usuário
        test_client = Client.objects.create(name='Teste Cliente')
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            client=test_client,
            role='PROPRIETARIO'
        )
        
        # 2. Acesso inicial redireciona para login
        response = client.get('/')
        assert response.status_code == 302
        assert '/accounts/login/' in response.url
        
        # 3. Login bem-sucedido
        response = client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        assert response.status_code == 302
        
        # 4. Acesso ao dashboard após login
        response = client.get('/dashboard/')
        assert response.status_code == 200
        
        # 5. Logout
        response = client.get('/accounts/logout/')
        assert response.status_code == 302
        
        # 6. Acesso ao dashboard após logout redireciona para login
        response = client.get('/dashboard/')
        assert response.status_code == 302
        assert '/accounts/login/' in response.url
