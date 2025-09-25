import os
import sys
import django
from django.conf import settings
from django.test.utils import get_runner

# Configurar Django para os testes
if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dashboard_project.settings')
    django.setup()

def pytest_configure(config):
    """Configuração do pytest para Django"""
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.admin',
                'django.contrib.auth',
                'django.contrib.contenttypes',
                'django.contrib.sessions',
                'django.contrib.messages',
                'django.contrib.staticfiles',
                'accounts',
                'dashboard',
                'meta_integration',
                'landingpages',
            ],
            MIDDLEWARE=[
                'django.middleware.security.SecurityMiddleware',
                'django.contrib.sessions.middleware.SessionMiddleware',
                'django.middleware.common.CommonMiddleware',
                'django.middleware.csrf.CsrfViewMiddleware',
                'django.contrib.auth.middleware.AuthenticationMiddleware',
                'django.contrib.messages.middleware.MessageMiddleware',
                'django.middleware.clickjacking.XFrameOptionsMiddleware',
            ],
            ROOT_URLCONF='dashboard_project.urls',
            SECRET_KEY='test-secret-key-for-testing-only',
            AUTH_USER_MODEL='accounts.CustomUser',
            USE_TZ=True,
            LANGUAGE_CODE='pt-br',
            TIME_ZONE='America/Sao_Paulo',
            MEDIA_URL='/media/',
            MEDIA_ROOT='/tmp/test_media/',
            STATIC_URL='/static/',
            TEMPLATES=[
                {
                    'BACKEND': 'django.template.backends.django.DjangoTemplates',
                    'DIRS': ['templates'],
                    'APP_DIRS': True,
                    'OPTIONS': {
                        'context_processors': [
                            'django.template.context_processors.debug',
                            'django.template.context_processors.request',
                            'django.contrib.auth.context_processors.auth',
                            'django.contrib.messages.context_processors.messages',
                        ],
                    },
                },
            ],
        )
    
    django.setup()
