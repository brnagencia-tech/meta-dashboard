from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils import timezone
from accounts.models import Client
import os
import uuid

User = get_user_model()


class LandingPage(models.Model):
    """Modelo para gerenciar Landing Pages dos clientes"""
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Ativa'),
        ('INACTIVE', 'Inativa'),
        ('DRAFT', 'Rascunho'),
    ]
    
    ACCESS_CHOICES = [
        ('PUBLIC', 'Público'),
        ('PRIVATE', 'Privado'),
        ('PASSWORD', 'Protegido por Senha'),
    ]
    
    client = models.ForeignKey(
        Client, 
        on_delete=models.CASCADE, 
        related_name='landing_pages',
        verbose_name='Cliente'
    )
    
    name = models.CharField(
        max_length=200, 
        verbose_name='Nome da Landing Page'
    )
    
    slug = models.SlugField(
        max_length=200, 
        unique=True,
        verbose_name='URL Slug',
        help_text='URL amigável para acessar a landing page'
    )
    
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default='DRAFT',
        verbose_name='Status'
    )
    
    access_type = models.CharField(
        max_length=10, 
        choices=ACCESS_CHOICES, 
        default='PUBLIC',
        verbose_name='Tipo de Acesso'
    )
    
    password = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name='Senha de Acesso',
        help_text='Necessário apenas se o tipo de acesso for "Protegido por Senha"'
    )
    
    # Arquivos da Landing Page
    html_file = models.FileField(
        upload_to='landing_pages/html/',
        verbose_name='Arquivo HTML',
        help_text='Arquivo HTML principal da landing page'
    )
    
    css_file = models.FileField(
        upload_to='landing_pages/css/',
        blank=True,
        null=True,
        verbose_name='Arquivo CSS',
        help_text='Arquivo CSS personalizado (opcional)'
    )
    
    js_file = models.FileField(
        upload_to='landing_pages/js/',
        blank=True,
        null=True,
        verbose_name='Arquivo JavaScript',
        help_text='Arquivo JavaScript personalizado (opcional)'
    )
    
    # Configurações de Pixel
    facebook_pixel_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='Facebook Pixel ID'
    )
    
    facebook_pixel_token = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Facebook Pixel Token'
    )
    
    google_analytics_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='Google Analytics ID'
    )
    
    custom_head_code = models.TextField(
        blank=True,
        null=True,
        verbose_name='Código HTML Personalizado (Head)',
        help_text='Código HTML que será inserido no <head> da página'
    )
    
    custom_body_code = models.TextField(
        blank=True,
        null=True,
        verbose_name='Código HTML Personalizado (Body)',
        help_text='Código HTML que será inserido no final do <body>'
    )
    
    # Métricas
    views_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Visualizações'
    )
    
    conversions_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Conversões'
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Criado por'
    )
    
    class Meta:
        verbose_name = 'Landing Page'
        verbose_name_plural = 'Landing Pages'
        ordering = ['-created_at']
        unique_together = ['client', 'slug']
    
    def __str__(self):
        return f"{self.name} ({self.client.name})"
    
    @property
    def conversion_rate(self):
        """Calcula a taxa de conversão"""
        if self.views_count > 0:
            return (self.conversions_count / self.views_count) * 100
        return 0
    
    def get_absolute_url(self):
        """Retorna a URL absoluta da landing page"""
        return f"/lp/{self.slug}/"
    
    def increment_views(self):
        """Incrementa o contador de visualizações"""
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    def increment_conversions(self):
        """Incrementa o contador de conversões"""
        self.conversions_count += 1
        self.save(update_fields=['conversions_count'])


class LandingPageLead(models.Model):
    """Modelo para capturar leads das landing pages"""
    
    landing_page = models.ForeignKey(
        LandingPage,
        on_delete=models.CASCADE,
        related_name='leads',
        verbose_name='Landing Page'
    )
    
    # Dados do Lead
    name = models.CharField(
        max_length=200,
        verbose_name='Nome'
    )
    
    email = models.EmailField(
        verbose_name='Email'
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Telefone'
    )
    
    message = models.TextField(
        blank=True,
        null=True,
        verbose_name='Mensagem'
    )
    
    # Dados de Rastreamento
    ip_address = models.GenericIPAddressField(
        verbose_name='Endereço IP'
    )
    
    user_agent = models.TextField(
        verbose_name='User Agent'
    )
    
    referrer = models.URLField(
        blank=True,
        null=True,
        verbose_name='Referrer'
    )
    
    utm_source = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='UTM Source'
    )
    
    utm_medium = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='UTM Medium'
    )
    
    utm_campaign = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='UTM Campaign'
    )
    
    utm_term = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='UTM Term'
    )
    
    utm_content = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='UTM Content'
    )
    
    # Dados do Facebook Pixel (se disponível)
    fbp = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Facebook Browser ID'
    )
    
    fbc = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Facebook Click ID'
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Capturado em'
    )
    
    class Meta:
        verbose_name = 'Lead'
        verbose_name_plural = 'Leads'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.email}) - {self.landing_page.name}"


class ClientBranding(models.Model):
    """Modelo para configurações de branding do cliente"""
    
    client = models.OneToOneField(
        Client,
        on_delete=models.CASCADE,
        related_name='branding',
        verbose_name='Cliente'
    )
    
    # Logo e Favicon
    logo = models.ImageField(
        upload_to='branding/logos/',
        blank=True,
        null=True,
        verbose_name='Logo',
        help_text='Logo principal (recomendado: 200x60px, PNG com fundo transparente)'
    )
    
    logo_dark = models.ImageField(
        upload_to='branding/logos/',
        blank=True,
        null=True,
        verbose_name='Logo (Versão Escura)',
        help_text='Logo para fundos escuros (opcional)'
    )
    
    favicon = models.ImageField(
        upload_to='branding/favicons/',
        blank=True,
        null=True,
        verbose_name='Favicon',
        help_text='Ícone do site (recomendado: 32x32px, PNG ou ICO)'
    )
    
    # Cores
    primary_color = models.CharField(
        max_length=7,
        default='#1877f2',
        validators=[RegexValidator(r'^#[0-9A-Fa-f]{6}$', 'Cor deve estar no formato #RRGGBB')],
        verbose_name='Cor Primária',
        help_text='Cor principal da interface (formato: #RRGGBB)'
    )
    
    secondary_color = models.CharField(
        max_length=7,
        default='#42a5f5',
        validators=[RegexValidator(r'^#[0-9A-Fa-f]{6}$', 'Cor deve estar no formato #RRGGBB')],
        verbose_name='Cor Secundária',
        help_text='Cor secundária da interface (formato: #RRGGBB)'
    )
    
    accent_color = models.CharField(
        max_length=7,
        default='#4caf50',
        validators=[RegexValidator(r'^#[0-9A-Fa-f]{6}$', 'Cor deve estar no formato #RRGGBB')],
        verbose_name='Cor de Destaque',
        help_text='Cor para elementos de destaque (formato: #RRGGBB)'
    )
    
    # Domínio Personalizado
    custom_domain = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Domínio Personalizado',
        help_text='Domínio personalizado para acessar o dashboard (ex: dashboard.minhaempresa.com)'
    )
    
    # Configurações de Email
    email_from_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Nome do Remetente (Email)',
        help_text='Nome que aparecerá como remetente nos emails'
    )
    
    email_from_address = models.EmailField(
        blank=True,
        null=True,
        verbose_name='Email do Remetente',
        help_text='Email que aparecerá como remetente'
    )
    
    # Meta Tags Personalizadas
    meta_title = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Título da Página (Meta Title)',
        help_text='Título que aparece na aba do navegador'
    )
    
    meta_description = models.TextField(
        max_length=300,
        blank=True,
        null=True,
        verbose_name='Descrição da Página (Meta Description)',
        help_text='Descrição que aparece nos resultados de busca'
    )
    
    # CSS Personalizado
    custom_css = models.TextField(
        blank=True,
        null=True,
        verbose_name='CSS Personalizado',
        help_text='CSS adicional para personalizar a interface'
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Atualizado em'
    )
    
    class Meta:
        verbose_name = 'Configuração de Branding'
        verbose_name_plural = 'Configurações de Branding'
    
    def __str__(self):
        return f"Branding - {self.client.name}"
    
    def get_logo_url(self):
        """Retorna a URL do logo ou None se não existir"""
        if self.logo:
            return self.logo.url
        return None
    
    def get_favicon_url(self):
        """Retorna a URL do favicon ou None se não existir"""
        if self.favicon:
            return self.favicon.url
        return None


class DomainMapping(models.Model):
    """Modelo para mapear domínios personalizados para clientes"""
    
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='domains',
        verbose_name='Cliente'
    )
    
    domain = models.CharField(
        max_length=200,
        unique=True,
        verbose_name='Domínio',
        help_text='Domínio completo (ex: dashboard.minhaempresa.com)'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Ativo'
    )
    
    ssl_enabled = models.BooleanField(
        default=False,
        verbose_name='SSL Habilitado'
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Criado em'
    )
    
    verified_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name='Verificado em'
    )
    
    class Meta:
        verbose_name = 'Mapeamento de Domínio'
        verbose_name_plural = 'Mapeamentos de Domínio'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.domain} → {self.client.name}"
    
    def verify_domain(self):
        """Marca o domínio como verificado"""
        self.verified_at = timezone.now()
        self.save(update_fields=['verified_at'])
    
    @property
    def is_verified(self):
        """Verifica se o domínio foi verificado"""
        return self.verified_at is not None
