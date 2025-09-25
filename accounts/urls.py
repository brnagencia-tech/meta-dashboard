from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'accounts'

urlpatterns = [
    # Autenticação
    path('login/', views.login_view, name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # Perfil do usuário
    path('profile/', views.profile_view, name='profile'),
    
    # Gerenciamento de usuários
    path('manage-users/', views.manage_users_view, name='manage_users'),
    path('invite-user/', views.invite_user_view, name='invite_user'),
    path('toggle-user-status/<int:user_id>/', views.toggle_user_status_view, name='toggle_user_status'),
    
    # Convites
    path('accept-invitation/<str:token>/', views.accept_invitation_view, name='accept_invitation'),
]
