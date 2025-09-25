from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CustomUser, Client, MetaAccount, UserInvitation


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'users_count', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('name', 'slug', 'is_active')
        }),
        ('Personalização White-Label', {
            'fields': ('logo', 'primary_color', 'secondary_color')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def users_count(self, obj):
        return obj.users.count()
    users_count.short_description = 'Usuários'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('users')


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'client', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'client', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informações Adicionais', {
            'fields': ('role', 'client', 'phone')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        elif hasattr(request.user, 'role') and request.user.is_master():
            return qs
        elif hasattr(request.user, 'client') and request.user.client:
            return qs.filter(client=request.user.client)
        return qs.none()
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "client":
            if not request.user.is_superuser and hasattr(request.user, 'client'):
                if request.user.client:
                    kwargs["queryset"] = Client.objects.filter(id=request.user.client.id)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(MetaAccount)
class MetaAccountAdmin(admin.ModelAdmin):
    list_display = ['account_name', 'ad_account_id', 'client', 'is_active', 'last_sync']
    list_filter = ['is_active', 'client', 'created_at']
    search_fields = ['account_name', 'ad_account_id', 'client__name']
    readonly_fields = ['created_at', 'updated_at', 'last_sync']
    
    fieldsets = (
        ('Informações da Conta', {
            'fields': ('client', 'account_name', 'ad_account_id', 'is_active')
        }),
        ('Token de Acesso', {
            'fields': ('access_token_encrypted',),
            'description': 'O token é automaticamente criptografado ao salvar.'
        }),
        ('Sincronização', {
            'fields': ('last_sync',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        elif hasattr(request.user, 'role') and request.user.is_master():
            return qs
        elif hasattr(request.user, 'client') and request.user.client:
            return qs.filter(client=request.user.client)
        return qs.none()
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "client":
            if not request.user.is_superuser and hasattr(request.user, 'client'):
                if request.user.client:
                    kwargs["queryset"] = Client.objects.filter(id=request.user.client.id)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(UserInvitation)
class UserInvitationAdmin(admin.ModelAdmin):
    list_display = ['email', 'client', 'role', 'status', 'invited_by', 'created_at', 'expires_at']
    list_filter = ['status', 'role', 'client', 'created_at']
    search_fields = ['email', 'client__name', 'invited_by__username']
    readonly_fields = ['token', 'created_at', 'accepted_at']
    
    fieldsets = (
        ('Informações do Convite', {
            'fields': ('client', 'email', 'role', 'invited_by')
        }),
        ('Status', {
            'fields': ('status', 'expires_at', 'accepted_at')
        }),
        ('Segurança', {
            'fields': ('token',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        elif hasattr(request.user, 'role') and request.user.is_master():
            return qs
        elif hasattr(request.user, 'client') and request.user.client:
            return qs.filter(client=request.user.client)
        return qs.none()
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "client":
            if not request.user.is_superuser and hasattr(request.user, 'client'):
                if request.user.client:
                    kwargs["queryset"] = Client.objects.filter(id=request.user.client.id)
        elif db_field.name == "invited_by":
            if not request.user.is_superuser:
                kwargs["queryset"] = CustomUser.objects.filter(id=request.user.id)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
