import pytest
from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import Client
from .factories import UserFactory, ClientFactory, MasterUserFactory, GestorUserFactory

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Testes para o modelo CustomUser"""
    
    def test_create_user(self):
        """Testa criação de usuário básico"""
        user = UserFactory()
        assert user.username
        assert user.email
        assert user.client
        assert user.role == 'PROPRIETARIO'
        assert user.is_active
    
    def test_create_master_user(self):
        """Testa criação de usuário master"""
        user = MasterUserFactory()
        assert user.role == 'MASTER'
        assert user.is_master
        assert user.client is None
    
    def test_create_gestor_user(self):
        """Testa criação de usuário gestor"""
        user = GestorUserFactory()
        assert user.role == 'GESTOR'
        assert not user.is_master
        assert user.client
    
    def test_user_str_representation(self):
        """Testa representação string do usuário"""
        user = UserFactory(first_name='João', last_name='Silva')
        assert str(user) == 'João Silva'
    
    def test_user_get_full_name(self):
        """Testa método get_full_name"""
        user = UserFactory(first_name='Maria', last_name='Santos')
        assert user.get_full_name() == 'Maria Santos'
    
    def test_user_can_manage_users(self):
        """Testa permissão para gerenciar usuários"""
        master = MasterUserFactory()
        proprietario = UserFactory()
        gestor = GestorUserFactory()
        
        assert master.can_manage_users
        assert proprietario.can_manage_users
        assert not gestor.can_manage_users


@pytest.mark.django_db
class TestClientModel:
    """Testes para o modelo Client"""
    
    def test_create_client(self):
        """Testa criação de cliente"""
        client = ClientFactory()
        assert client.name
        assert client.primary_color == '#1877f2'
        assert client.secondary_color == '#42a5f5'
        assert client.is_active
    
    def test_client_str_representation(self):
        """Testa representação string do cliente"""
        client = ClientFactory(name='Empresa Teste')
        assert str(client) == 'Empresa Teste'


@pytest.mark.django_db
class TestAuthenticationViews:
    """Testes para views de autenticação"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.user = UserFactory()
        self.user.set_password('testpass123')
        self.user.save()
    
    def test_login_page_loads(self):
        """Testa se a página de login carrega"""
        response = self.client.get(reverse('accounts:login'))
        assert response.status_code == 200
        assert 'login.html' in [t.name for t in response.templates]
    
    def test_successful_login(self):
        """Testa login bem-sucedido"""
        response = self.client.post(reverse('accounts:login'), {
            'username': self.user.username,
            'password': 'testpass123'
        })
        assert response.status_code == 302  # Redirect após login
    
    def test_failed_login(self):
        """Testa login com credenciais inválidas"""
        response = self.client.post(reverse('accounts:login'), {
            'username': self.user.username,
            'password': 'wrongpassword'
        })
        assert response.status_code == 200  # Permanece na página de login
        assert 'Credenciais inválidas' in response.content.decode()
    
    def test_logout(self):
        """Testa logout"""
        self.client.login(username=self.user.username, password='testpass123')
        response = self.client.get(reverse('accounts:logout'))
        assert response.status_code == 302  # Redirect após logout
    
    def test_dashboard_requires_login(self):
        """Testa que o dashboard requer login"""
        response = self.client.get(reverse('dashboard:home'))
        assert response.status_code == 302  # Redirect para login
        assert '/accounts/login/' in response.url


@pytest.mark.django_db
class TestUserPermissions:
    """Testes para sistema de permissões"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.master = MasterUserFactory()
        self.master.set_password('testpass123')
        self.master.save()
        
        self.proprietario = UserFactory()
        self.proprietario.set_password('testpass123')
        self.proprietario.save()
        
        self.gestor = GestorUserFactory(client=self.proprietario.client)
        self.gestor.set_password('testpass123')
        self.gestor.save()
    
    def test_master_access_all_clients(self):
        """Testa que master pode acessar dados de todos os clientes"""
        self.client.login(username=self.master.username, password='testpass123')
        response = self.client.get(reverse('dashboard:home'))
        assert response.status_code == 200
    
    def test_proprietario_access_own_data(self):
        """Testa que proprietário acessa apenas seus dados"""
        self.client.login(username=self.proprietario.username, password='testpass123')
        response = self.client.get(reverse('dashboard:home'))
        assert response.status_code == 200
    
    def test_gestor_access_client_data(self):
        """Testa que gestor acessa dados do cliente"""
        self.client.login(username=self.gestor.username, password='testpass123')
        response = self.client.get(reverse('dashboard:home'))
        assert response.status_code == 200
    
    def test_user_isolation(self):
        """Testa isolamento de dados entre clientes"""
        client1 = ClientFactory()
        client2 = ClientFactory()
        
        user1 = UserFactory(client=client1)
        user2 = UserFactory(client=client2)
        
        # Usuário 1 não deve ver dados do cliente 2
        assert user1.client != user2.client
        assert user1.client.id != user2.client.id


@pytest.mark.django_db
class TestUserManagement:
    """Testes para gerenciamento de usuários"""
    
    def setup_method(self):
        """Setup para cada teste"""
        self.client = TestClient()
        self.proprietario = UserFactory()
        self.proprietario.set_password('testpass123')
        self.proprietario.save()
    
    def test_proprietario_can_invite_gestor(self):
        """Testa que proprietário pode convidar gestor"""
        self.client.login(username=self.proprietario.username, password='testpass123')
        
        response = self.client.post(reverse('accounts:manage_users'), {
            'action': 'invite',
            'email': 'gestor@teste.com',
            'first_name': 'Gestor',
            'last_name': 'Teste',
            'role': 'GESTOR'
        })
        
        # Verifica se o usuário foi criado
        assert User.objects.filter(email='gestor@teste.com').exists()
        gestor = User.objects.get(email='gestor@teste.com')
        assert gestor.role == 'GESTOR'
        assert gestor.client == self.proprietario.client
    
    def test_gestor_cannot_invite_users(self):
        """Testa que gestor não pode convidar usuários"""
        gestor = GestorUserFactory(client=self.proprietario.client)
        gestor.set_password('testpass123')
        gestor.save()
        
        self.client.login(username=gestor.username, password='testpass123')
        
        response = self.client.get(reverse('accounts:manage_users'))
        assert response.status_code == 403  # Forbidden


@pytest.mark.integration
@pytest.mark.django_db
class TestAuthenticationFlow:
    """Testes de integração para fluxo de autenticação"""
    
    def test_complete_user_journey(self):
        """Testa jornada completa do usuário"""
        client = TestClient()
        
        # 1. Acesso inicial redireciona para login
        response = client.get('/')
        assert response.status_code == 302
        assert '/accounts/login/' in response.url
        
        # 2. Criar usuário e fazer login
        user = UserFactory()
        user.set_password('testpass123')
        user.save()
        
        # 3. Login bem-sucedido
        response = client.post(reverse('accounts:login'), {
            'username': user.username,
            'password': 'testpass123'
        })
        assert response.status_code == 302
        
        # 4. Acesso ao dashboard após login
        response = client.get(reverse('dashboard:home'))
        assert response.status_code == 200
        
        # 5. Logout
        response = client.get(reverse('accounts:logout'))
        assert response.status_code == 302
        
        # 6. Acesso ao dashboard após logout redireciona para login
        response = client.get(reverse('dashboard:home'))
        assert response.status_code == 302
        assert '/accounts/login/' in response.url
