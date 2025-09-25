from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe
from django.conf import settings
import json
import os
from .models import LandingPage, LandingPageLead, ClientBranding
from accounts.decorators import client_required, proprietario_or_master_required


@login_required
@client_required
def landing_pages_list(request):
    """Lista as landing pages do cliente"""
    landing_pages = LandingPage.objects.filter(
        client=request.user.client
    ).order_by('-created_at')
    
    context = {
        'landing_pages': landing_pages,
        'page_title': 'Landing Pages'
    }
    return render(request, 'landingpages/list.html', context)


@login_required
@client_required
def landing_page_detail(request, lp_id):
    """Detalhes de uma landing page específica"""
    landing_page = get_object_or_404(
        LandingPage, 
        id=lp_id, 
        client=request.user.client
    )
    
    # Buscar leads dos últimos 30 dias
    recent_leads = landing_page.leads.all()[:50]
    
    context = {
        'landing_page': landing_page,
        'recent_leads': recent_leads,
        'page_title': f'Landing Page: {landing_page.name}'
    }
    return render(request, 'landingpages/detail.html', context)


def serve_landing_page(request, slug):
    """Serve uma landing page pelo slug"""
    try:
        landing_page = get_object_or_404(
            LandingPage, 
            slug=slug, 
            status='ACTIVE'
        )
    except Http404:
        return render(request, 'landingpages/not_found.html', status=404)
    
    # Verificar controle de acesso
    if landing_page.access_type == 'PRIVATE':
        return render(request, 'landingpages/access_denied.html', status=403)
    
    if landing_page.access_type == 'PASSWORD':
        if request.method == 'POST':
            password = request.POST.get('password')
            if password == landing_page.password:
                request.session[f'lp_access_{landing_page.id}'] = True
            else:
                messages.error(request, 'Senha incorreta.')
                return render(request, 'landingpages/password_required.html', {
                    'landing_page': landing_page
                })
        
        if not request.session.get(f'lp_access_{landing_page.id}'):
            return render(request, 'landingpages/password_required.html', {
                'landing_page': landing_page
            })
    
    # Incrementar contador de visualizações
    landing_page.increment_views()
    
    # Ler arquivo HTML
    try:
        with open(landing_page.html_file.path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except FileNotFoundError:
        return render(request, 'landingpages/file_not_found.html', status=404)
    
    # Injetar códigos de pixel e tracking
    html_content = inject_tracking_codes(html_content, landing_page, request)
    
    return HttpResponse(html_content, content_type='text/html')


def inject_tracking_codes(html_content, landing_page, request):
    """Injeta códigos de tracking no HTML da landing page"""
    
    # Código do Facebook Pixel
    if landing_page.facebook_pixel_id:
        fb_pixel_code = f"""
        <!-- Facebook Pixel Code -->
        <script>
        !function(f,b,e,v,n,t,s)
        {{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
        n.callMethod.apply(n,arguments):n.queue.push(arguments)}};
        if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
        n.queue=[];t=b.createElement(e);t.async=!0;
        t.src=v;s=b.getElementsByTagName(e)[0];
        s.parentNode.insertBefore(t,s)}}(window, document,'script',
        'https://connect.facebook.net/en_US/fbevents.js');
        fbq('init', '{landing_page.facebook_pixel_id}');
        fbq('track', 'PageView');
        </script>
        <noscript><img height="1" width="1" style="display:none"
        src="https://www.facebook.com/tr?id={landing_page.facebook_pixel_id}&ev=PageView&noscript=1"
        /></noscript>
        <!-- End Facebook Pixel Code -->
        """
        
        # Inserir no head
        if '</head>' in html_content:
            html_content = html_content.replace('</head>', fb_pixel_code + '</head>')
        else:
            html_content = fb_pixel_code + html_content
    
    # Código do Google Analytics
    if landing_page.google_analytics_id:
        ga_code = f"""
        <!-- Google Analytics -->
        <script async src="https://www.googletagmanager.com/gtag/js?id={landing_page.google_analytics_id}"></script>
        <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', '{landing_page.google_analytics_id}');
        </script>
        <!-- End Google Analytics -->
        """
        
        # Inserir no head
        if '</head>' in html_content:
            html_content = html_content.replace('</head>', ga_code + '</head>')
        else:
            html_content = ga_code + html_content
    
    # Código personalizado do head
    if landing_page.custom_head_code:
        if '</head>' in html_content:
            html_content = html_content.replace(
                '</head>', 
                landing_page.custom_head_code + '</head>'
            )
        else:
            html_content = landing_page.custom_head_code + html_content
    
    # Código personalizado do body
    if landing_page.custom_body_code:
        if '</body>' in html_content:
            html_content = html_content.replace(
                '</body>', 
                landing_page.custom_body_code + '</body>'
            )
        else:
            html_content = html_content + landing_page.custom_body_code
    
    # Injetar formulário de captura de leads (se não existir)
    lead_form_script = """
    <script>
    // Script para captura de leads
    document.addEventListener('DOMContentLoaded', function() {
        const forms = document.querySelectorAll('form[data-lead-capture="true"]');
        forms.forEach(function(form) {
            form.addEventListener('submit', function(e) {
                e.preventDefault();
                
                const formData = new FormData(form);
                formData.append('landing_page_slug', '""" + landing_page.slug + """');
                
                fetch('/lp/capture-lead/', {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-CSRFToken': getCookie('csrftoken')
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Disparar evento de conversão no Facebook Pixel
                        if (typeof fbq !== 'undefined') {
                            fbq('track', 'Lead');
                        }
                        
                        // Disparar evento no Google Analytics
                        if (typeof gtag !== 'undefined') {
                            gtag('event', 'conversion', {
                                'send_to': '""" + (landing_page.google_analytics_id or '') + """'
                            });
                        }
                        
                        // Mostrar mensagem de sucesso ou redirecionar
                        alert('Obrigado! Seus dados foram enviados com sucesso.');
                        form.reset();
                    } else {
                        alert('Erro ao enviar dados. Tente novamente.');
                    }
                })
                .catch(error => {
                    console.error('Erro:', error);
                    alert('Erro ao enviar dados. Tente novamente.');
                });
            });
        });
    });
    
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    </script>
    """
    
    # Inserir script antes do </body>
    if '</body>' in html_content:
        html_content = html_content.replace('</body>', lead_form_script + '</body>')
    else:
        html_content = html_content + lead_form_script
    
    return html_content


@csrf_exempt
@require_http_methods(["POST"])
def capture_lead(request):
    """Captura lead de uma landing page"""
    try:
        slug = request.POST.get('landing_page_slug')
        landing_page = get_object_or_404(LandingPage, slug=slug, status='ACTIVE')
        
        # Extrair dados do formulário
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        message = request.POST.get('message', '')
        
        if not name or not email:
            return JsonResponse({
                'success': False, 
                'error': 'Nome e email são obrigatórios'
            })
        
        # Extrair dados de rastreamento
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        referrer = request.META.get('HTTP_REFERER', '')
        
        # Extrair UTM parameters
        utm_source = request.POST.get('utm_source', '')
        utm_medium = request.POST.get('utm_medium', '')
        utm_campaign = request.POST.get('utm_campaign', '')
        utm_term = request.POST.get('utm_term', '')
        utm_content = request.POST.get('utm_content', '')
        
        # Extrair dados do Facebook Pixel
        fbp = request.POST.get('_fbp', '')
        fbc = request.POST.get('_fbc', '')
        
        # Criar lead
        lead = LandingPageLead.objects.create(
            landing_page=landing_page,
            name=name,
            email=email,
            phone=phone,
            message=message,
            ip_address=ip_address,
            user_agent=user_agent,
            referrer=referrer,
            utm_source=utm_source,
            utm_medium=utm_medium,
            utm_campaign=utm_campaign,
            utm_term=utm_term,
            utm_content=utm_content,
            fbp=fbp,
            fbc=fbc
        )
        
        # Incrementar contador de conversões
        landing_page.increment_conversions()
        
        return JsonResponse({'success': True, 'lead_id': lead.id})
        
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'error': str(e)
        })


@login_required
@proprietario_or_master_required
def branding_settings(request):
    """Configurações de branding do cliente"""
    branding, created = ClientBranding.objects.get_or_create(
        client=request.user.client
    )
    
    if request.method == 'POST':
        # Atualizar configurações de branding
        branding.primary_color = request.POST.get('primary_color', branding.primary_color)
        branding.secondary_color = request.POST.get('secondary_color', branding.secondary_color)
        branding.accent_color = request.POST.get('accent_color', branding.accent_color)
        branding.custom_domain = request.POST.get('custom_domain', branding.custom_domain)
        branding.meta_title = request.POST.get('meta_title', branding.meta_title)
        branding.meta_description = request.POST.get('meta_description', branding.meta_description)
        branding.email_from_name = request.POST.get('email_from_name', branding.email_from_name)
        branding.email_from_address = request.POST.get('email_from_address', branding.email_from_address)
        branding.custom_css = request.POST.get('custom_css', branding.custom_css)
        
        # Upload de arquivos
        if 'logo' in request.FILES:
            branding.logo = request.FILES['logo']
        
        if 'logo_dark' in request.FILES:
            branding.logo_dark = request.FILES['logo_dark']
        
        if 'favicon' in request.FILES:
            branding.favicon = request.FILES['favicon']
        
        branding.save()
        messages.success(request, 'Configurações de branding atualizadas com sucesso!')
        return redirect('landingpages:branding_settings')
    
    context = {
        'branding': branding,
        'page_title': 'Configurações de Branding'
    }
    return render(request, 'landingpages/branding_settings.html', context)


def get_client_ip(request):
    """Obtém o IP real do cliente"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@login_required
@client_required
def export_leads(request, lp_id):
    """Exporta leads de uma landing page específica"""
    landing_page = get_object_or_404(
        LandingPage, 
        id=lp_id, 
        client=request.user.client
    )
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="leads_{landing_page.slug}.csv"'
    
    import csv
    writer = csv.writer(response)
    writer.writerow([
        'Nome', 'Email', 'Telefone', 'Mensagem', 'IP',
        'UTM Source', 'UTM Medium', 'UTM Campaign', 'Data de Captura'
    ])
    
    for lead in landing_page.leads.all():
        writer.writerow([
            lead.name, lead.email, lead.phone or '', lead.message or '',
            lead.ip_address, lead.utm_source or '', lead.utm_medium or '',
            lead.utm_campaign or '', lead.created_at.strftime('%d/%m/%Y %H:%M')
        ])
    
    return response
