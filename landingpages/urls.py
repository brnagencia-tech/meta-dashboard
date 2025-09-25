from django.urls import path
from . import views

app_name = 'landingpages'

urlpatterns = [
    # Landing Pages Management
    path('', views.landing_pages_list, name='list'),
    path('<int:lp_id>/', views.landing_page_detail, name='detail'),
    path('<int:lp_id>/export-leads/', views.export_leads, name='export_leads'),
    
    # Branding Settings
    path('branding/', views.branding_settings, name='branding_settings'),
    
    # Public Landing Page URLs
    path('capture-lead/', views.capture_lead, name='capture_lead'),
]

# URLs públicas para servir landing pages
public_urlpatterns = [
    path('lp/<slug:slug>/', views.serve_landing_page, name='serve_landing_page'),
]
