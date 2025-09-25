from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def client_required(view_func):
    """
    Decorator que verifica se o usuário tem um cliente associado.
    Usado para garantir que apenas usuários com cliente possam acessar certas views.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'client') or not request.user.client:
            messages.error(request, 'Você precisa estar associado a um cliente para acessar esta página.')
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def master_required(view_func):
    """
    Decorator que verifica se o usuário é Master.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_master:
            raise PermissionDenied("Acesso restrito a usuários Master.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def proprietario_or_master_required(view_func):
    """
    Decorator que verifica se o usuário é Proprietário ou Master.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not (request.user.is_master or request.user.is_proprietario):
            raise PermissionDenied("Acesso restrito a Proprietários e Masters.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def can_manage_users_required(view_func):
    """
    Decorator que verifica se o usuário pode gerenciar outros usuários.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.can_manage_users:
            raise PermissionDenied("Você não tem permissão para gerenciar usuários.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view
