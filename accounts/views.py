from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import CustomUser, Client, UserInvitation
import uuid
from datetime import timedelta


class CustomUserCreationForm(UserCreationForm):
    """Formulário personalizado para criação de usuários"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


def login_view(request):
    """View personalizada de login"""
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Usuário ou senha inválidos.')
    
    return render(request, 'accounts/login.html')


@login_required
def profile_view(request):
    """View para visualizar e editar perfil do usuário"""
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone = request.POST.get('phone', user.phone)
        user.save()
        
        messages.success(request, 'Perfil atualizado com sucesso!')
        return redirect('accounts:profile')
    
    return render(request, 'accounts/profile.html', {'user': request.user})


@login_required
def manage_users_view(request):
    """View para gerenciar usuários (apenas para Master e Proprietários)"""
    if not request.user.can_manage_users():
        messages.error(request, 'Você não tem permissão para acessar esta página.')
        return redirect('dashboard:home')
    
    # Filtrar usuários baseado no papel do usuário logado
    if request.user.is_master():
        users = CustomUser.objects.all().select_related('client')
        clients = Client.objects.filter(is_active=True)
    else:
        users = CustomUser.objects.filter(client=request.user.client).select_related('client')
        clients = [request.user.client] if request.user.client else []
    
    context = {
        'users': users,
        'clients': clients,
        'can_create_clients': request.user.is_master(),
    }
    
    return render(request, 'accounts/manage_users.html', context)


@login_required
@require_http_methods(["POST"])
def invite_user_view(request):
    """View para convidar novos usuários"""
    if not request.user.can_manage_users():
        return JsonResponse({'success': False, 'error': 'Sem permissão'})
    
    email = request.POST.get('email')
    role = request.POST.get('role', CustomUser.UserRole.GESTOR)
    
    # Validar se o papel é permitido
    if request.user.is_proprietario() and role not in [CustomUser.UserRole.GESTOR]:
        return JsonResponse({'success': False, 'error': 'Papel não permitido'})
    
    # Determinar o cliente
    if request.user.is_master():
        client_id = request.POST.get('client_id')
        client = get_object_or_404(Client, id=client_id, is_active=True)
    else:
        client = request.user.client
    
    if not client:
        return JsonResponse({'success': False, 'error': 'Cliente não encontrado'})
    
    # Verificar se já existe um convite pendente ou usuário com este email
    if UserInvitation.objects.filter(
        client=client, 
        email=email, 
        status=UserInvitation.InvitationStatus.PENDING
    ).exists():
        return JsonResponse({'success': False, 'error': 'Já existe um convite pendente para este email'})
    
    if CustomUser.objects.filter(email=email).exists():
        return JsonResponse({'success': False, 'error': 'Já existe um usuário com este email'})
    
    # Criar convite
    invitation = UserInvitation.objects.create(
        client=client,
        invited_by=request.user,
        email=email,
        role=role,
        token=str(uuid.uuid4()),
        expires_at=timezone.now() + timedelta(days=7)
    )
    
    # Enviar email (implementar conforme necessário)
    try:
        invitation_url = request.build_absolute_uri(
            reverse('accounts:accept_invitation', kwargs={'token': invitation.token})
        )
        
        # Aqui você implementaria o envio de email
        # send_mail(
        #     subject=f'Convite para {client.name}',
        #     message=f'Você foi convidado para acessar o dashboard. Clique no link: {invitation_url}',
        #     from_email=settings.DEFAULT_FROM_EMAIL,
        #     recipient_list=[email],
        # )
        
        return JsonResponse({
            'success': True, 
            'message': 'Convite enviado com sucesso!',
            'invitation_url': invitation_url  # Para desenvolvimento
        })
    except Exception as e:
        invitation.delete()
        return JsonResponse({'success': False, 'error': f'Erro ao enviar convite: {str(e)}'})


def accept_invitation_view(request, token):
    """View para aceitar convites de usuário"""
    invitation = get_object_or_404(UserInvitation, token=token)
    
    if not invitation.is_valid():
        messages.error(request, 'Este convite expirou ou já foi utilizado.')
        return redirect('accounts:login')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = invitation.role
            user.client = invitation.client
            user.email = invitation.email
            user.save()
            
            # Marcar convite como aceito
            invitation.status = UserInvitation.InvitationStatus.ACCEPTED
            invitation.accepted_at = timezone.now()
            invitation.save()
            
            # Fazer login automático
            login(request, user)
            messages.success(request, f'Bem-vindo ao {invitation.client.name}!')
            return redirect('dashboard:home')
    else:
        form = CustomUserCreationForm(initial={'email': invitation.email})
    
    context = {
        'form': form,
        'invitation': invitation,
    }
    
    return render(request, 'accounts/accept_invitation.html', context)


@login_required
@require_http_methods(["POST"])
def toggle_user_status_view(request, user_id):
    """View para ativar/desativar usuários"""
    if not request.user.can_manage_users():
        return JsonResponse({'success': False, 'error': 'Sem permissão'})
    
    user = get_object_or_404(CustomUser, id=user_id)
    
    # Verificar se o usuário pode gerenciar este usuário específico
    if request.user.is_proprietario() and user.client != request.user.client:
        return JsonResponse({'success': False, 'error': 'Sem permissão para este usuário'})
    
    # Não permitir desativar a si mesmo
    if user == request.user:
        return JsonResponse({'success': False, 'error': 'Você não pode desativar sua própria conta'})
    
    user.is_active = not user.is_active
    user.save()
    
    status = 'ativado' if user.is_active else 'desativado'
    return JsonResponse({
        'success': True, 
        'message': f'Usuário {status} com sucesso!',
        'is_active': user.is_active
    })
