from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import FileExtensionValidator
from cryptography.fernet import Fernet
from django.conf import settings
import base64


class Client(models.Model):
    """
    Modelo que representa um cliente (tenant) no sistema multi-tenant.
    Cada cliente pode ter múltiplos usuários associados.
    """
    name = models.CharField(max_length=200, verbose_name="Nome do Cliente")
    slug = models.SlugField(unique=True, verbose_name="Slug")
    logo = models.ImageField(
        upload_to='client_logos/', 
        blank=True, 
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'svg'])],
        verbose_name="Logo"
    )
    primary_color = models.CharField(
        max_length=7, 
        default="#007bff", 
        help_text="Cor primária em formato hexadecimal (ex: #007bff)",
        verbose_name="Cor Primária"
    )
    secondary_color = models.CharField(
        max_length=7, 
        default="#6c757d", 
        help_text="Cor secundária em formato hexadecimal (ex: #6c757d)",
        verbose_name="Cor Secundária"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    
    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class CustomUser(AbstractUser):
    """
    Modelo de usuário personalizado que estende o User padrão do Django.
    Inclui informações sobre o papel do usuário e o cliente associado.
    """
    
    class UserRole(models.TextChoices):
        MASTER = 'MASTER', 'Master'
        PROPRIETARIO = 'PROPRIETARIO', 'Proprietário'
        GESTOR = 'GESTOR', 'Gestor de Tráfego'
    
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.GESTOR,
        verbose_name="Papel"
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='users',
        verbose_name="Cliente"
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name="Telefone")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    class Meta:
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_master(self):
        return self.role == self.UserRole.MASTER
    
    def is_proprietario(self):
        return self.role == self.UserRole.PROPRIETARIO
    
    def is_gestor(self):
        return self.role == self.UserRole.GESTOR
    
    def can_manage_users(self):
        """Verifica se o usuário pode gerenciar outros usuários"""
        return self.role in [self.UserRole.MASTER, self.UserRole.PROPRIETARIO]
    
    def get_accessible_clients(self):
        """Retorna os clientes que o usuário pode acessar"""
        if self.is_master():
            return Client.objects.filter(is_active=True)
        elif self.client:
            return Client.objects.filter(id=self.client.id, is_active=True)
        return Client.objects.none()


class MetaAccount(models.Model):
    """
    Modelo para armazenar as credenciais de acesso às contas de anúncios da Meta.
    Os tokens de acesso são criptografados antes de serem salvos no banco.
    """
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='meta_accounts',
        verbose_name="Cliente"
    )
    ad_account_id = models.CharField(
        max_length=50,
        verbose_name="ID da Conta de Anúncios"
    )
    account_name = models.CharField(
        max_length=200,
        verbose_name="Nome da Conta"
    )
    access_token_encrypted = models.TextField(
        verbose_name="Token de Acesso (Criptografado)"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    last_sync = models.DateTimeField(null=True, blank=True, verbose_name="Última Sincronização")
    
    class Meta:
        verbose_name = "Conta Meta"
        verbose_name_plural = "Contas Meta"
        unique_together = ['client', 'ad_account_id']
    
    def __str__(self):
        return f"{self.account_name} ({self.ad_account_id})"
    
    def set_access_token(self, token):
        """Criptografa e salva o token de acesso"""
        if settings.ENCRYPTION_KEY:
            key = settings.ENCRYPTION_KEY.encode()
            # Garante que a chave tenha 32 bytes
            key = base64.urlsafe_b64encode(key[:32].ljust(32, b'0'))
            fernet = Fernet(key)
            self.access_token_encrypted = fernet.encrypt(token.encode()).decode()
        else:
            # Em desenvolvimento, pode salvar sem criptografia (não recomendado para produção)
            self.access_token_encrypted = token
    
    def get_access_token(self):
        """Descriptografa e retorna o token de acesso"""
        if settings.ENCRYPTION_KEY:
            try:
                key = settings.ENCRYPTION_KEY.encode()
                key = base64.urlsafe_b64encode(key[:32].ljust(32, b'0'))
                fernet = Fernet(key)
                return fernet.decrypt(self.access_token_encrypted.encode()).decode()
            except Exception:
                return None
        else:
            return self.access_token_encrypted


class UserInvitation(models.Model):
    """
    Modelo para gerenciar convites de usuários.
    Permite que proprietários convidem gestores de tráfego.
    """
    
    class InvitationStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pendente'
        ACCEPTED = 'ACCEPTED', 'Aceito'
        EXPIRED = 'EXPIRED', 'Expirado'
        CANCELLED = 'CANCELLED', 'Cancelado'
    
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='invitations',
        verbose_name="Cliente"
    )
    invited_by = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
        verbose_name="Convidado por"
    )
    email = models.EmailField(verbose_name="Email do Convidado")
    role = models.CharField(
        max_length=20,
        choices=CustomUser.UserRole.choices,
        default=CustomUser.UserRole.GESTOR,
        verbose_name="Papel"
    )
    status = models.CharField(
        max_length=20,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
        verbose_name="Status"
    )
    token = models.CharField(max_length=100, unique=True, verbose_name="Token")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    expires_at = models.DateTimeField(verbose_name="Expira em")
    accepted_at = models.DateTimeField(null=True, blank=True, verbose_name="Aceito em")
    
    class Meta:
        verbose_name = "Convite de Usuário"
        verbose_name_plural = "Convites de Usuário"
        unique_together = ['client', 'email', 'status']
    
    def __str__(self):
        return f"Convite para {self.email} - {self.client.name}"
    
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return self.status == self.InvitationStatus.PENDING and not self.is_expired()
