# Meta Dashboard - Documentação Técnica Completa

**Autor:** Manus AI  
**Versão:** 1.0  
**Data:** Setembro 2025

## Visão Geral

O Meta Dashboard é uma aplicação web white-label desenvolvida em Python/Django que oferece um sistema completo de gerenciamento de campanhas Meta Ads com arquitetura multi-tenant. O sistema permite que múltiplos clientes tenham suas próprias instâncias personalizadas com identidade visual única, controle de acesso granular e integração nativa com a API da Meta.

## Arquitetura do Sistema

### Stack Tecnológica

| Componente | Tecnologia | Versão |
|------------|------------|---------|
| **Backend** | Django | 5.2.6 |
| **Linguagem** | Python | 3.11+ |
| **Banco de Dados** | SQLite (dev) / PostgreSQL (prod) | - |
| **Frontend** | Bootstrap + Chart.js | 5.3.0 / 4.4.0 |
| **API Integration** | Facebook Business SDK | Latest |
| **Criptografia** | Cryptography | Latest |
| **Testes** | Pytest + Factory Boy | Latest |

### Estrutura de Aplicações Django

```
meta_dashboard/
├── accounts/              # Sistema de autenticação e usuários
├── dashboard/             # Interface principal e métricas
├── meta_integration/      # Integração com API Meta Ads
├── landingpages/          # Gerenciamento de landing pages
├── dashboard_project/     # Configurações do projeto
├── templates/             # Templates HTML globais
├── static/               # Arquivos estáticos (CSS, JS, imagens)
├── media/                # Uploads de usuários
└── tests/                # Testes automatizados
```

## Sistema de Autenticação Multi-Tenant

### Modelo de Usuários Personalizado

O sistema utiliza um modelo de usuário personalizado (`CustomUser`) que estende o `AbstractUser` do Django, oferecendo três níveis hierárquicos de acesso:

#### Níveis de Usuário

| Nível | Descrição | Permissões |
|-------|-----------|------------|
| **Master** | Administrador do sistema | Acesso total a todos os clientes e configurações |
| **Proprietário** | Dono da conta cliente | Gerencia usuários e configurações do próprio cliente |
| **Gestor de Tráfego** | Operador de campanhas | Acesso limitado aos dados do cliente |

### Isolamento de Dados

O sistema implementa isolamento completo de dados através do modelo `Client`, garantindo que cada cliente acesse apenas suas próprias informações. Todas as consultas ao banco de dados são automaticamente filtradas pelo cliente associado ao usuário logado.

## Integração com Meta Marketing API

### Arquitetura de Integração

O sistema se conecta à Meta Marketing API através do Facebook Business SDK, oferecendo sincronização automática de dados de campanhas, conjuntos de anúncios e métricas de performance.

#### Modelos de Dados Meta

```python
# Estrutura hierárquica dos dados Meta
MetaApp (Aplicação)
└── MetaAdAccount (Conta de Anúncios)
    └── Campaign (Campanha)
        └── AdSet (Conjunto de Anúncios)
            └── AdInsight (Métricas)
```

### Funcionalidades de Sincronização

| Funcionalidade | Descrição | Frequência |
|----------------|-----------|------------|
| **Teste de Conexão** | Valida credenciais e conectividade | On-demand |
| **Sync Campanhas** | Importa campanhas e conjuntos de anúncios | Manual/Agendada |
| **Sync Insights** | Coleta métricas de performance | Diária |
| **Sync Completa** | Sincronização total de todos os dados | Semanal |

### Métricas Calculadas Automaticamente

O sistema calcula automaticamente os principais KPIs de marketing digital:

- **CTR (Click-Through Rate):** `(clicks / impressions) × 100`
- **CPC (Cost Per Click):** `spend / clicks`
- **CPM (Cost Per Mille):** `(spend / impressions) × 1000`
- **Taxa de Conversão:** `(conversions / clicks) × 100`
- **ROAS (Return on Ad Spend):** `revenue / spend`

## Sistema White-Label Avançado

### Personalização Visual

O sistema oferece personalização completa da identidade visual através do modelo `ClientBranding`:

#### Elementos Personalizáveis

| Elemento | Tipo | Descrição |
|----------|------|-----------|
| **Logo Principal** | Imagem | Logo exibido na sidebar e cabeçalhos |
| **Logo Escuro** | Imagem | Versão para fundos escuros |
| **Favicon** | Imagem | Ícone do navegador |
| **Cor Primária** | Hex Color | Cor principal da interface |
| **Cor Secundária** | Hex Color | Cor de apoio |
| **Cor de Destaque** | Hex Color | Cor para elementos importantes |

### Domínios Personalizados

O sistema suporta domínios personalizados através do modelo `DomainMapping`, permitindo que clientes acessem o dashboard através de seus próprios domínios (ex: `dashboard.minhaempresa.com`).

## Gerenciamento de Landing Pages

### Funcionalidades Principais

O sistema inclui um módulo completo de gerenciamento de landing pages com as seguintes características:

#### Upload e Gerenciamento de Arquivos

- **Upload de HTML, CSS e JavaScript** diretamente para o servidor
- **Controle de acesso** com três níveis: público, privado e protegido por senha
- **Versionamento** automático de arquivos
- **Preview** em tempo real das páginas

#### Sistema de Pixels Avançado

O sistema injeta automaticamente códigos de rastreamento seguindo as melhores práticas:

##### Facebook Pixel
```javascript
// Código injetado automaticamente
fbq('init', 'PIXEL_ID');
fbq('track', 'PageView');
// Eventos de conversão automáticos
fbq('track', 'Lead');
```

##### Google Analytics
```javascript
// Configuração automática GA4
gtag('config', 'GA_MEASUREMENT_ID');
gtag('event', 'conversion', {
    'send_to': 'GA_MEASUREMENT_ID'
});
```

### Captura Inteligente de Leads

O sistema detecta automaticamente formulários com o atributo `data-lead-capture="true"` e configura captura AJAX com os seguintes dados:

#### Dados Capturados

| Categoria | Campos |
|-----------|--------|
| **Dados Pessoais** | Nome, Email, Telefone, Mensagem |
| **Rastreamento** | IP, User Agent, Referrer |
| **UTM Parameters** | Source, Medium, Campaign, Term, Content |
| **Facebook Pixel** | Browser ID (fbp), Click ID (fbc) |

### Exportação de Dados

O sistema oferece exportação completa em formato CSV com todos os dados dos leads, incluindo informações de rastreamento e métricas de conversão.

## Interface de Usuário Moderna

### Design System

O dashboard utiliza um design system moderno baseado em:

- **Bootstrap 5.3.0** para componentes responsivos
- **Font Awesome 6.4.0** para iconografia
- **Chart.js 4.4.0** para visualizações de dados
- **CSS Custom Properties** para personalização dinâmica

### Componentes Principais

#### Sidebar Responsiva
- **Navegação hierárquica** com indicadores visuais
- **Colapso/expansão** com estado persistente
- **Adaptação mobile** com overlay
- **Branding personalizado** por cliente

#### Dashboard Interativo
- **Cards de métricas** com animações suaves
- **Gráficos em tempo real** usando Chart.js
- **Estados de loading** com feedback visual
- **Notificações toast** para ações do usuário

## Segurança e Proteção de Dados

### Criptografia de Dados Sensíveis

O sistema utiliza a biblioteca `cryptography` do Python para criptografar dados sensíveis:

```python
# Exemplo de criptografia de tokens
from cryptography.fernet import Fernet

def encrypt_token(token):
    f = Fernet(settings.ENCRYPTION_KEY.encode())
    return f.encrypt(token.encode()).decode()
```

### Controle de Acesso

- **Decorators personalizados** para verificação de permissões
- **Middleware de autenticação** com sessões seguras
- **Proteção CSRF** em todas as operações
- **Validação de entrada** com sanitização de dados

### Isolamento Multi-Tenant

Todas as consultas ao banco de dados são automaticamente filtradas pelo cliente:

```python
# Exemplo de isolamento automático
def get_campaigns(user):
    return Campaign.objects.filter(
        ad_account__client=user.client
    )
```

## Configuração para Produção

### Variáveis de Ambiente

```bash
# Configurações essenciais para produção
DEBUG=False
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://user:pass@host:port/db
ENCRYPTION_KEY=your-encryption-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Configurações Meta API
META_APP_ID=your-meta-app-id
META_APP_SECRET=your-meta-app-secret

# Configurações de Email
EMAIL_HOST=smtp.yourdomain.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=noreply@yourdomain.com
EMAIL_HOST_PASSWORD=your-email-password
```

### Otimizações de Performance

#### Banco de Dados
- **Índices otimizados** em campos de consulta frequente
- **Connection pooling** para múltiplas conexões
- **Query optimization** com select_related e prefetch_related

#### Cache
- **Redis** para cache de sessões e dados temporários
- **Cache de templates** para melhor performance
- **Cache de consultas** para dados Meta API

#### Arquivos Estáticos
- **CDN** para servir arquivos CSS, JS e imagens
- **Compressão Gzip** para reduzir tamanho de transferência
- **Versionamento** automático de arquivos estáticos

### Configuração de Servidor

#### Nginx (Proxy Reverso)
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /path/to/static/files/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location /media/ {
        alias /path/to/media/files/;
        expires 1y;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Gunicorn (WSGI Server)
```bash
# Comando para produção
gunicorn dashboard_project.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --worker-class gevent \
    --worker-connections 1000 \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    --timeout 30 \
    --keep-alive 2
```

## Monitoramento e Logs

### Sistema de Logs

O sistema implementa logging estruturado para diferentes níveis:

```python
# Configuração de logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/django.log',
            'formatter': 'verbose',
        },
        'meta_api': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': 'logs/meta_api.log',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
        'meta_integration': {
            'handlers': ['meta_api'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
```

### Métricas de Sistema

- **Performance de queries** com Django Debug Toolbar
- **Monitoramento de API** com rate limiting
- **Alertas automáticos** para erros críticos
- **Dashboard de métricas** com Grafana/Prometheus

## Backup e Recuperação

### Estratégia de Backup

#### Banco de Dados
```bash
# Backup automático diário
pg_dump -h localhost -U username -d database_name \
    --no-owner --no-privileges --clean --if-exists \
    -f backup_$(date +%Y%m%d_%H%M%S).sql
```

#### Arquivos de Mídia
```bash
# Sincronização com S3
aws s3 sync /path/to/media/ s3://your-bucket/media/ \
    --delete --exclude "*.tmp"
```

### Plano de Recuperação

1. **Restauração de Banco:** Processo automatizado com rollback
2. **Recuperação de Arquivos:** Sincronização reversa do S3
3. **Teste de Integridade:** Validação automática pós-recuperação
4. **Notificação:** Alertas para equipe técnica

## Testes Automatizados

### Cobertura de Testes

O sistema inclui testes abrangentes para todas as funcionalidades:

#### Tipos de Teste

| Tipo | Descrição | Cobertura |
|------|-----------|-----------|
| **Unit Tests** | Testes de modelos e funções | 90%+ |
| **Integration Tests** | Testes de fluxos completos | 85%+ |
| **API Tests** | Testes de integração Meta API | 80%+ |
| **UI Tests** | Testes de interface (Selenium) | 70%+ |

### Execução de Testes

```bash
# Executar todos os testes
python -m pytest tests/ -v --cov=.

# Testes específicos
python -m pytest tests/test_accounts.py -v
python -m pytest tests/test_meta_integration.py -v
python -m pytest tests/test_landingpages.py -v

# Testes com relatório de cobertura
python -m pytest --cov=. --cov-report=html
```

## API Documentation

### Endpoints Principais

#### Autenticação
```
POST /accounts/login/          # Login de usuário
GET  /accounts/logout/         # Logout de usuário
POST /accounts/register/       # Registro de novo usuário
```

#### Dashboard
```
GET  /dashboard/               # Dashboard principal
GET  /dashboard/metrics/       # Métricas em JSON
```

#### Meta Integration
```
GET  /meta/accounts/           # Lista contas Meta
POST /meta/test-connection/    # Testa conexão
POST /meta/sync-campaigns/     # Sincroniza campanhas
POST /meta/sync-insights/      # Sincroniza métricas
```

#### Landing Pages
```
GET  /landing-pages/           # Lista landing pages
GET  /landing-pages/<id>/      # Detalhes da LP
POST /lp/capture-lead/         # Captura lead
GET  /lp/<slug>/               # Serve landing page
```

### Formato de Resposta API

```json
{
    "success": true,
    "data": {
        "campaigns_synced": 15,
        "insights_synced": 450,
        "last_sync": "2025-09-24T18:30:00Z"
    },
    "message": "Sincronização concluída com sucesso",
    "errors": []
}
```

## Troubleshooting

### Problemas Comuns

#### Erro de Conexão Meta API
```python
# Verificar credenciais
def debug_meta_connection(account):
    try:
        service = MetaAdsService(account)
        result = service.test_connection()
        logger.info(f"Connection test: {result}")
    except Exception as e:
        logger.error(f"Meta API Error: {str(e)}")
```

#### Performance de Queries
```python
# Otimizar consultas com select_related
campaigns = Campaign.objects.select_related(
    'ad_account', 'ad_account__client'
).prefetch_related('adsets', 'insights')
```

#### Problemas de Memória
```bash
# Monitorar uso de memória
ps aux | grep python
htop -p $(pgrep -f "python.*manage.py")
```

### Logs de Debug

```bash
# Visualizar logs em tempo real
tail -f logs/django.log
tail -f logs/meta_api.log

# Filtrar erros específicos
grep "ERROR" logs/django.log | tail -20
grep "Meta API" logs/meta_api.log | tail -10
```

## Roadmap e Melhorias Futuras

### Funcionalidades Planejadas

1. **Analytics Avançado**
   - Dashboard de BI com insights automáticos
   - Sugestões de otimização por IA
   - Relatórios personalizados

2. **Automação de Campanhas**
   - Regras automáticas de otimização
   - A/B testing automatizado
   - Bid management inteligente

3. **Integrações Adicionais**
   - Google Ads API
   - TikTok Ads API
   - LinkedIn Ads API

4. **Mobile App**
   - App nativo iOS/Android
   - Notificações push
   - Dashboard mobile otimizado

### Melhorias Técnicas

1. **Microserviços**
   - Separação em serviços independentes
   - API Gateway com Kong/Nginx
   - Containerização com Docker

2. **Real-time Updates**
   - WebSockets para atualizações em tempo real
   - Redis Pub/Sub para notificações
   - Server-Sent Events para métricas

3. **Machine Learning**
   - Predição de performance de campanhas
   - Detecção de anomalias
   - Otimização automática de budgets

## Conclusão

O Meta Dashboard representa uma solução completa e escalável para gerenciamento de campanhas Meta Ads com arquitetura white-label. O sistema foi desenvolvido seguindo as melhores práticas de desenvolvimento web, oferecendo segurança, performance e experiência de usuário excepcionais.

A arquitetura multi-tenant garante isolamento completo de dados entre clientes, enquanto o sistema de personalização permite que cada cliente tenha sua própria identidade visual. A integração nativa com a Meta Marketing API oferece sincronização automática de dados e cálculo de métricas em tempo real.

O sistema está preparado para produção com configurações otimizadas de segurança, performance e monitoramento, oferecendo uma base sólida para crescimento e expansão futuras.

---

**Documentação gerada por:** Manus AI  
**Última atualização:** Setembro 2025  
**Versão do sistema:** 1.0
