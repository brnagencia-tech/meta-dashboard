from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponse
from django.utils.safestring import mark_safe
import csv
from .models import LandingPage, LandingPageLead, ClientBranding, DomainMapping


@admin.register(LandingPage)
class LandingPageAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'client', 'slug', 'status', 'access_type', 
        'views_count', 'conversions_count', 'conversion_rate_display', 
        'created_at', 'actions_display'
    ]
    list_filter = ['status', 'access_type', 'client', 'created_at']
    search_fields = ['name', 'slug', 'client__name']
    readonly_fields = ['views_count', 'conversions_count', 'created_at', 'updated_at']
    actions = ['export_leads', 'activate_pages', 'deactivate_pages']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('client', 'name', 'slug', 'status', 'created_by')
        }),
        ('Controle de Acesso', {
            'fields': ('access_type', 'password')
        }),
        ('Arquivos', {
            'fields': ('html_file', 'css_file', 'js_file')
        }),
        ('Configurações de Pixel', {
            'fields': (
                'facebook_pixel_id', 'facebook_pixel_token', 
                'google_analytics_id'
            ),
            'classes': ('collapse',)
        }),
        ('Código Personalizado', {
            'fields': ('custom_head_code', 'custom_body_code'),
            'classes': ('collapse',)
        }),
        ('Métricas', {
            'fields': ('views_count', 'conversions_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def conversion_rate_display(self, obj):
        rate = obj.conversion_rate
        if rate > 0:
            color = 'green' if rate >= 5 else 'orange' if rate >= 2 else 'red'
            return format_html(
                '<span style="color: {}; font-weight: bold;">{:.2f}%</span>',
                color, rate
            )
        return '0%'
    conversion_rate_display.short_description = 'Taxa de Conversão'
    
    def actions_display(self, obj):
        view_url = obj.get_absolute_url()
        pixel_url = reverse('admin:landingpages_landingpage_change', args=[obj.pk])
        
        return format_html(
            '<a href="{}" target="_blank" class="button">Ver LP</a> '
            '<a href="{}#pixel" class="button">Pixel</a>',
            view_url, pixel_url
        )
    actions_display.short_description = 'Ações'
    
    def export_leads(self, request, queryset):
        """Exporta leads das landing pages selecionadas"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="leads_landing_pages.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Landing Page', 'Nome', 'Email', 'Telefone', 'Mensagem',
            'IP', 'UTM Source', 'UTM Medium', 'UTM Campaign', 
            'Data de Captura'
        ])
        
        for lp in queryset:
            for lead in lp.leads.all():
                writer.writerow([
                    lp.name, lead.name, lead.email, lead.phone or '',
                    lead.message or '', lead.ip_address,
                    lead.utm_source or '', lead.utm_medium or '',
                    lead.utm_campaign or '', lead.created_at.strftime('%d/%m/%Y %H:%M')
                ])
        
        return response
    export_leads.short_description = "Exportar leads das LPs selecionadas"
    
    def activate_pages(self, request, queryset):
        """Ativa as landing pages selecionadas"""
        count = queryset.update(status='ACTIVE')
        self.message_user(request, f'{count} landing pages ativadas.')
    activate_pages.short_description = "Ativar landing pages selecionadas"
    
    def deactivate_pages(self, request, queryset):
        """Desativa as landing pages selecionadas"""
        count = queryset.update(status='INACTIVE')
        self.message_user(request, f'{count} landing pages desativadas.')
    deactivate_pages.short_description = "Desativar landing pages selecionadas"
    
    def save_model(self, request, obj, form, change):
        if not change:  # Se é um novo objeto
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(LandingPageLead)
class LandingPageLeadAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'email', 'phone', 'landing_page_name', 
        'utm_source', 'utm_campaign', 'created_at'
    ]
    list_filter = [
        'landing_page__client', 'landing_page', 'utm_source', 
        'utm_medium', 'created_at'
    ]
    search_fields = ['name', 'email', 'phone', 'landing_page__name']
    readonly_fields = [
        'landing_page', 'ip_address', 'user_agent', 'referrer',
        'fbp', 'fbc', 'created_at'
    ]
    actions = ['export_selected_leads']
    
    fieldsets = (
        ('Dados do Lead', {
            'fields': ('landing_page', 'name', 'email', 'phone', 'message')
        }),
        ('Dados de Rastreamento', {
            'fields': (
                'ip_address', 'user_agent', 'referrer',
                'utm_source', 'utm_medium', 'utm_campaign',
                'utm_term', 'utm_content'
            ),
            'classes': ('collapse',)
        }),
        ('Facebook Pixel', {
            'fields': ('fbp', 'fbc'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def landing_page_name(self, obj):
        return obj.landing_page.name
    landing_page_name.short_description = 'Landing Page'
    
    def export_selected_leads(self, request, queryset):
        """Exporta os leads selecionados"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="leads_selecionados.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Nome', 'Email', 'Telefone', 'Mensagem', 'Landing Page',
            'Cliente', 'UTM Source', 'UTM Medium', 'UTM Campaign',
            'IP', 'Data de Captura'
        ])
        
        for lead in queryset:
            writer.writerow([
                lead.name, lead.email, lead.phone or '', lead.message or '',
                lead.landing_page.name, lead.landing_page.client.name,
                lead.utm_source or '', lead.utm_medium or '',
                lead.utm_campaign or '', lead.ip_address,
                lead.created_at.strftime('%d/%m/%Y %H:%M')
            ])
        
        return response
    export_selected_leads.short_description = "Exportar leads selecionados"


@admin.register(ClientBranding)
class ClientBrandingAdmin(admin.ModelAdmin):
    list_display = [
        'client', 'has_logo', 'primary_color', 'custom_domain', 
        'updated_at'
    ]
    list_filter = ['client', 'updated_at']
    search_fields = ['client__name', 'custom_domain']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Cliente', {
            'fields': ('client',)
        }),
        ('Identidade Visual', {
            'fields': ('logo', 'logo_dark', 'favicon')
        }),
        ('Cores', {
            'fields': ('primary_color', 'secondary_color', 'accent_color')
        }),
        ('Domínio e SEO', {
            'fields': (
                'custom_domain', 'meta_title', 'meta_description'
            )
        }),
        ('Configurações de Email', {
            'fields': ('email_from_name', 'email_from_address'),
            'classes': ('collapse',)
        }),
        ('Personalização Avançada', {
            'fields': ('custom_css',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_logo(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" style="max-height: 30px; max-width: 100px;" />',
                obj.logo.url
            )
        return '❌'
    has_logo.short_description = 'Logo'
    
    def primary_color(self, obj):
        return format_html(
            '<div style="width: 30px; height: 20px; background-color: {}; '
            'border: 1px solid #ccc; display: inline-block; margin-right: 5px;"></div>{}',
            obj.primary_color, obj.primary_color
        )
    primary_color.short_description = 'Cor Primária'


@admin.register(DomainMapping)
class DomainMappingAdmin(admin.ModelAdmin):
    list_display = [
        'domain', 'client', 'is_active', 'ssl_enabled', 
        'is_verified', 'created_at'
    ]
    list_filter = ['is_active', 'ssl_enabled', 'client', 'created_at']
    search_fields = ['domain', 'client__name']
    readonly_fields = ['verified_at', 'created_at']
    actions = ['verify_domains', 'activate_domains', 'deactivate_domains']
    
    fieldsets = (
        ('Configuração do Domínio', {
            'fields': ('client', 'domain', 'is_active', 'ssl_enabled')
        }),
        ('Status', {
            'fields': ('verified_at', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_verified(self, obj):
        if obj.is_verified:
            return format_html(
                '<span style="color: green;">✓ Verificado</span>'
            )
        return format_html(
            '<span style="color: red;">✗ Não verificado</span>'
        )
    is_verified.short_description = 'Status de Verificação'
    
    def verify_domains(self, request, queryset):
        """Marca os domínios como verificados"""
        for domain in queryset:
            domain.verify_domain()
        count = queryset.count()
        self.message_user(request, f'{count} domínios marcados como verificados.')
    verify_domains.short_description = "Marcar como verificados"
    
    def activate_domains(self, request, queryset):
        """Ativa os domínios selecionados"""
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} domínios ativados.')
    activate_domains.short_description = "Ativar domínios selecionados"
    
    def deactivate_domains(self, request, queryset):
        """Desativa os domínios selecionados"""
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} domínios desativados.')
    deactivate_domains.short_description = "Desativar domínios selecionados"


# Customização do Admin Site
admin.site.site_header = "Meta Dashboard - Administração"
admin.site.site_title = "Meta Dashboard Admin"
admin.site.index_title = "Painel de Administração"
