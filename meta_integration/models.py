from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from accounts.models import Client
import json
from cryptography.fernet import Fernet
from django.conf import settings


class MetaApp(models.Model):
    """Aplicação Meta configurada para um cliente"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='meta_apps')
    name = models.CharField(max_length=200, help_text="Nome da aplicação Meta")
    app_id = models.CharField(max_length=100, help_text="ID da aplicação Meta")
    app_secret = models.TextField(help_text="App Secret (criptografado)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Aplicação Meta"
        verbose_name_plural = "Aplicações Meta"
        unique_together = ['client', 'app_id']

    def __str__(self):
        return f"{self.client.name} - {self.name}"

    def set_app_secret(self, secret):
        """Criptografa e armazena o app secret"""
        if hasattr(settings, 'ENCRYPTION_KEY'):
            f = Fernet(settings.ENCRYPTION_KEY.encode())
            self.app_secret = f.encrypt(secret.encode()).decode()
        else:
            self.app_secret = secret

    def get_app_secret(self):
        """Descriptografa e retorna o app secret"""
        if hasattr(settings, 'ENCRYPTION_KEY'):
            try:
                f = Fernet(settings.ENCRYPTION_KEY.encode())
                return f.decrypt(self.app_secret.encode()).decode()
            except:
                return self.app_secret
        return self.app_secret


class MetaAdAccount(models.Model):
    """Conta de anúncios Meta associada a um cliente"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='meta_ad_accounts')
    meta_app = models.ForeignKey(MetaApp, on_delete=models.CASCADE, related_name='ad_accounts')
    account_id = models.CharField(max_length=100, help_text="ID da conta de anúncios (sem prefixo act_)")
    account_name = models.CharField(max_length=200, blank=True)
    access_token = models.TextField(help_text="Token de acesso (criptografado)")
    currency = models.CharField(max_length=10, default='BRL')
    timezone = models.CharField(max_length=50, default='America/Sao_Paulo')
    is_active = models.BooleanField(default=True)
    last_sync = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Conta de Anúncios Meta"
        verbose_name_plural = "Contas de Anúncios Meta"
        unique_together = ['client', 'account_id']

    def __str__(self):
        return f"{self.client.name} - {self.account_name or self.account_id}"

    @property
    def formatted_account_id(self):
        """Retorna o ID da conta com prefixo act_"""
        return f"act_{self.account_id}"

    def set_access_token(self, token):
        """Criptografa e armazena o token de acesso"""
        if hasattr(settings, 'ENCRYPTION_KEY'):
            f = Fernet(settings.ENCRYPTION_KEY.encode())
            self.access_token = f.encrypt(token.encode()).decode()
        else:
            self.access_token = token

    def get_access_token(self):
        """Descriptografa e retorna o token de acesso"""
        if hasattr(settings, 'ENCRYPTION_KEY'):
            try:
                f = Fernet(settings.ENCRYPTION_KEY.encode())
                return f.decrypt(self.access_token.encode()).decode()
            except:
                return self.access_token
        return self.access_token


class Campaign(models.Model):
    """Campanha Meta Ads"""
    CAMPAIGN_STATUS_CHOICES = [
        ('ACTIVE', 'Ativa'),
        ('PAUSED', 'Pausada'),
        ('DELETED', 'Excluída'),
        ('ARCHIVED', 'Arquivada'),
    ]

    CAMPAIGN_OBJECTIVE_CHOICES = [
        ('OUTCOME_AWARENESS', 'Reconhecimento'),
        ('OUTCOME_TRAFFIC', 'Tráfego'),
        ('OUTCOME_ENGAGEMENT', 'Engajamento'),
        ('OUTCOME_LEADS', 'Leads'),
        ('OUTCOME_APP_PROMOTION', 'Promoção de App'),
        ('OUTCOME_SALES', 'Vendas'),
    ]

    ad_account = models.ForeignKey(MetaAdAccount, on_delete=models.CASCADE, related_name='campaigns')
    campaign_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    objective = models.CharField(max_length=50, choices=CAMPAIGN_OBJECTIVE_CHOICES, blank=True)
    status = models.CharField(max_length=20, choices=CAMPAIGN_STATUS_CHOICES)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    lifetime_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    start_time = models.DateTimeField(null=True, blank=True)
    stop_time = models.DateTimeField(null=True, blank=True)
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    last_sync = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Campanha"
        verbose_name_plural = "Campanhas"
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.name} ({self.ad_account.client.name})"


class AdSet(models.Model):
    """Conjunto de anúncios Meta Ads"""
    ADSET_STATUS_CHOICES = [
        ('ACTIVE', 'Ativo'),
        ('PAUSED', 'Pausado'),
        ('DELETED', 'Excluído'),
        ('ARCHIVED', 'Arquivado'),
    ]

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='adsets')
    adset_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=ADSET_STATUS_CHOICES)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    lifetime_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    targeting = models.JSONField(default=dict, blank=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    last_sync = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Conjunto de Anúncios"
        verbose_name_plural = "Conjuntos de Anúncios"
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.name} ({self.campaign.name})"


class Ad(models.Model):
    """Anúncio Meta Ads"""
    AD_STATUS_CHOICES = [
        ('ACTIVE', 'Ativo'),
        ('PAUSED', 'Pausado'),
        ('DELETED', 'Excluído'),
        ('ARCHIVED', 'Arquivado'),
    ]

    adset = models.ForeignKey(AdSet, on_delete=models.CASCADE, related_name='ads')
    ad_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=AD_STATUS_CHOICES)
    creative = models.JSONField(default=dict, blank=True)
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    last_sync = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Anúncio"
        verbose_name_plural = "Anúncios"
        ordering = ['-created_time']

    def __str__(self):
        return f"{self.name} ({self.adset.name})"


class CampaignInsights(models.Model):
    """Métricas de performance de campanhas"""
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='insights')
    date_start = models.DateField()
    date_stop = models.DateField()
    
    # Métricas principais
    impressions = models.BigIntegerField(default=0)
    clicks = models.BigIntegerField(default=0)
    spend = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reach = models.BigIntegerField(default=0)
    frequency = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Métricas de conversão
    actions = models.JSONField(default=dict, blank=True)  # Armazena diferentes tipos de ações
    conversions = models.BigIntegerField(default=0)
    conversion_values = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Métricas calculadas
    ctr = models.DecimalField(max_digits=5, decimal_places=4, default=0)  # Click-through rate
    cpc = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Cost per click
    cpm = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Cost per mille
    cpp = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Cost per purchase
    roas = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Return on ad spend
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Insights de Campanha"
        verbose_name_plural = "Insights de Campanhas"
        unique_together = ['campaign', 'date_start', 'date_stop']
        ordering = ['-date_start']

    def __str__(self):
        return f"{self.campaign.name} - {self.date_start} a {self.date_stop}"

    def calculate_metrics(self):
        """Calcula métricas derivadas"""
        if self.impressions > 0:
            self.ctr = (self.clicks / self.impressions) * 100
            self.cpm = (self.spend / self.impressions) * 1000
        
        if self.clicks > 0:
            self.cpc = self.spend / self.clicks
        
        if self.conversions > 0:
            self.cpp = self.spend / self.conversions
        
        if self.spend > 0 and self.conversion_values > 0:
            self.roas = self.conversion_values / self.spend

    def save(self, *args, **kwargs):
        self.calculate_metrics()
        super().save(*args, **kwargs)


class SyncLog(models.Model):
    """Log de sincronizações com a API Meta"""
    SYNC_STATUS_CHOICES = [
        ('SUCCESS', 'Sucesso'),
        ('ERROR', 'Erro'),
        ('PARTIAL', 'Parcial'),
    ]

    ad_account = models.ForeignKey(MetaAdAccount, on_delete=models.CASCADE, related_name='sync_logs')
    sync_type = models.CharField(max_length=50)  # campaigns, adsets, ads, insights
    status = models.CharField(max_length=20, choices=SYNC_STATUS_CHOICES)
    records_processed = models.IntegerField(default=0)
    records_created = models.IntegerField(default=0)
    records_updated = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "Log de Sincronização"
        verbose_name_plural = "Logs de Sincronização"
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.ad_account} - {self.sync_type} - {self.status}"

    def complete_sync(self, status='SUCCESS', error_message=''):
        """Marca a sincronização como completa"""
        self.completed_at = timezone.now()
        self.status = status
        self.error_message = error_message
        if self.started_at:
            self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
