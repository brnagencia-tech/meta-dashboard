from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from .models import (
    MetaApp, MetaAdAccount, Campaign, AdSet, Ad, 
    CampaignInsights, SyncLog
)
from .services import MetaAPIService


@admin.register(MetaApp)
class MetaAppAdmin(admin.ModelAdmin):
    list_display = ['name', 'client', 'app_id', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'client']
    search_fields = ['name', 'app_id', 'client__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('client', 'name', 'app_id', 'is_active')
        }),
        ('Segurança', {
            'fields': ('app_secret',),
            'description': 'O App Secret será criptografado automaticamente.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MetaAdAccount)
class MetaAdAccountAdmin(admin.ModelAdmin):
    list_display = [
        'account_name', 'client', 'account_id', 'currency', 
        'is_active', 'last_sync', 'sync_status'
    ]
    list_filter = ['is_active', 'currency', 'client', 'last_sync']
    search_fields = ['account_name', 'account_id', 'client__name']
    readonly_fields = ['last_sync', 'created_at', 'updated_at']
    actions = ['test_connection', 'sync_campaigns', 'full_sync']
    
    fieldsets = (
        ('Informações da Conta', {
            'fields': ('client', 'meta_app', 'account_id', 'account_name')
        }),
        ('Configurações', {
            'fields': ('currency', 'timezone', 'is_active')
        }),
        ('Autenticação', {
            'fields': ('access_token',),
            'description': 'O token de acesso será criptografado automaticamente.'
        }),
        ('Status', {
            'fields': ('last_sync', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def sync_status(self, obj):
        if not obj.last_sync:
            return format_html('<span style="color: orange;">Nunca sincronizado</span>')
        
        time_diff = timezone.now() - obj.last_sync
        if time_diff.days > 1:
            return format_html('<span style="color: red;">Desatualizado ({} dias)</span>', time_diff.days)
        elif time_diff.seconds > 3600:  # 1 hora
            hours = time_diff.seconds // 3600
            return format_html('<span style="color: orange;">Atualizado há {} horas</span>', hours)
        else:
            return format_html('<span style="color: green;">Atualizado recentemente</span>')
    
    sync_status.short_description = 'Status da Sincronização'
    
    def test_connection(self, request, queryset):
        """Testa conexão com as contas selecionadas"""
        results = []
        for account in queryset:
            try:
                service = MetaAPIService(account)
                result = service.test_connection()
                if result['success']:
                    results.append(f"✅ {account.account_name}: Conexão OK")
                else:
                    results.append(f"❌ {account.account_name}: {result['error']}")
            except Exception as e:
                results.append(f"❌ {account.account_name}: Erro - {str(e)}")
        
        self.message_user(request, "\n".join(results))
    
    test_connection.short_description = "Testar conexão com API Meta"
    
    def sync_campaigns(self, request, queryset):
        """Sincroniza campanhas das contas selecionadas"""
        results = []
        for account in queryset:
            try:
                service = MetaAPIService(account)
                sync_log = service.sync_campaigns()
                results.append(
                    f"✅ {account.account_name}: {sync_log.records_processed} campanhas processadas"
                )
            except Exception as e:
                results.append(f"❌ {account.account_name}: Erro - {str(e)}")
        
        self.message_user(request, "\n".join(results))
    
    sync_campaigns.short_description = "Sincronizar campanhas"
    
    def full_sync(self, request, queryset):
        """Executa sincronização completa das contas selecionadas"""
        results = []
        for account in queryset:
            try:
                service = MetaAPIService(account)
                sync_results = service.full_sync()
                
                campaigns_count = sync_results.get('campaigns', {}).records_processed or 0
                adsets_count = sync_results.get('adsets', {}).records_processed or 0
                insights_count = sync_results.get('insights', {}).records_processed or 0
                
                results.append(
                    f"✅ {account.account_name}: {campaigns_count} campanhas, "
                    f"{adsets_count} adsets, {insights_count} insights"
                )
            except Exception as e:
                results.append(f"❌ {account.account_name}: Erro - {str(e)}")
        
        self.message_user(request, "\n".join(results))
    
    full_sync.short_description = "Sincronização completa"


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'client_name', 'status', 'objective', 
        'spend_total', 'created_time', 'last_sync'
    ]
    list_filter = ['status', 'objective', 'ad_account__client', 'created_time']
    search_fields = ['name', 'campaign_id', 'ad_account__client__name']
    readonly_fields = ['campaign_id', 'created_time', 'updated_time', 'last_sync']
    date_hierarchy = 'created_time'
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('ad_account', 'campaign_id', 'name', 'objective', 'status')
        }),
        ('Orçamento', {
            'fields': ('daily_budget', 'lifetime_budget')
        }),
        ('Cronograma', {
            'fields': ('start_time', 'stop_time')
        }),
        ('Timestamps', {
            'fields': ('created_time', 'updated_time', 'last_sync'),
            'classes': ('collapse',)
        }),
    )
    
    def client_name(self, obj):
        return obj.ad_account.client.name
    client_name.short_description = 'Cliente'
    
    def spend_total(self, obj):
        total_spend = sum(
            insight.spend for insight in obj.insights.all()
        )
        return f"R$ {total_spend:,.2f}"
    spend_total.short_description = 'Gasto Total'


@admin.register(AdSet)
class AdSetAdmin(admin.ModelAdmin):
    list_display = ['name', 'campaign_name', 'status', 'daily_budget', 'created_time']
    list_filter = ['status', 'campaign__ad_account__client', 'created_time']
    search_fields = ['name', 'adset_id', 'campaign__name']
    readonly_fields = ['adset_id', 'created_time', 'updated_time', 'last_sync']
    
    def campaign_name(self, obj):
        return obj.campaign.name
    campaign_name.short_description = 'Campanha'


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ['name', 'adset_name', 'status', 'created_time']
    list_filter = ['status', 'adset__campaign__ad_account__client', 'created_time']
    search_fields = ['name', 'ad_id', 'adset__name']
    readonly_fields = ['ad_id', 'created_time', 'updated_time', 'last_sync']
    
    def adset_name(self, obj):
        return obj.adset.name
    adset_name.short_description = 'Conjunto de Anúncios'


@admin.register(CampaignInsights)
class CampaignInsightsAdmin(admin.ModelAdmin):
    list_display = [
        'campaign_name', 'date_range', 'impressions', 'clicks', 
        'spend', 'conversions', 'ctr_formatted', 'roas_formatted'
    ]
    list_filter = [
        'date_start', 'campaign__ad_account__client', 
        'campaign__status', 'campaign__objective'
    ]
    search_fields = ['campaign__name', 'campaign__ad_account__client__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date_start'
    
    fieldsets = (
        ('Período', {
            'fields': ('campaign', 'date_start', 'date_stop')
        }),
        ('Métricas Principais', {
            'fields': ('impressions', 'clicks', 'spend', 'reach', 'frequency')
        }),
        ('Conversões', {
            'fields': ('conversions', 'conversion_values', 'actions')
        }),
        ('Métricas Calculadas', {
            'fields': ('ctr', 'cpc', 'cpm', 'cpp', 'roas'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def campaign_name(self, obj):
        return obj.campaign.name
    campaign_name.short_description = 'Campanha'
    
    def date_range(self, obj):
        if obj.date_start == obj.date_stop:
            return obj.date_start.strftime('%d/%m/%Y')
        return f"{obj.date_start.strftime('%d/%m/%Y')} - {obj.date_stop.strftime('%d/%m/%Y')}"
    date_range.short_description = 'Período'
    
    def ctr_formatted(self, obj):
        return f"{obj.ctr:.2f}%"
    ctr_formatted.short_description = 'CTR'
    
    def roas_formatted(self, obj):
        return f"{obj.roas:.2f}x"
    roas_formatted.short_description = 'ROAS'


@admin.register(SyncLog)
class SyncLogAdmin(admin.ModelAdmin):
    list_display = [
        'ad_account', 'sync_type', 'status', 'records_processed',
        'duration_formatted', 'started_at'
    ]
    list_filter = ['sync_type', 'status', 'started_at', 'ad_account__client']
    search_fields = ['ad_account__account_name', 'ad_account__client__name']
    readonly_fields = [
        'started_at', 'completed_at', 'duration_seconds',
        'records_processed', 'records_created', 'records_updated'
    ]
    date_hierarchy = 'started_at'
    
    fieldsets = (
        ('Informações da Sincronização', {
            'fields': ('ad_account', 'sync_type', 'status')
        }),
        ('Estatísticas', {
            'fields': (
                'records_processed', 'records_created', 'records_updated'
            )
        }),
        ('Tempo', {
            'fields': ('started_at', 'completed_at', 'duration_seconds')
        }),
        ('Erro', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
    )
    
    def duration_formatted(self, obj):
        if obj.duration_seconds:
            minutes = obj.duration_seconds // 60
            seconds = obj.duration_seconds % 60
            return f"{minutes}m {seconds}s"
        return "-"
    duration_formatted.short_description = 'Duração'
