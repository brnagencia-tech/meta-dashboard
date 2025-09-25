# Dashboard Meta Ads - White Label

## Descrição

Aplicação web white-label multi-tenant para visualização e análise de dados de campanhas da Meta Ads. O sistema permite que um administrador master gerencie múltiplos clientes, e cada cliente pode visualizar seus dados e convidar gestores de tráfego para acessar seus dashboards.

## Estrutura do Projeto

```
meta_dashboard/
├── accounts/              # App para autenticação e gerenciamento de usuários
├── dashboard/             # App principal com dashboards e visualizações
├── meta_integration/      # App para integração com a API da Meta
├── dashboard_project/     # Configurações principais do Django
├── templates/             # Templates HTML
├── static/               # Arquivos CSS, JS e imagens
├── media/                # Uploads de usuários (logos, etc.)
├── manage.py             # Script de gerenciamento do Django
├── requirements.txt      # Dependências do projeto
└── .env                 # Variáveis de ambiente (não commitado)
```

## Níveis de Usuário

1. **Master**: Administrador geral do sistema
2. **Proprietário**: Cliente que possui campanhas na Meta
3. **Gestor de Tráfego**: Membro da equipe de um proprietário

## Instalação e Configuração

1. Clone o repositório
2. Instale as dependências: `pip install -r requirements.txt`
3. Configure as variáveis de ambiente no arquivo `.env`
4. Execute as migrações: `python manage.py migrate`
5. Crie um superusuário: `python manage.py createsuperuser`
6. Execute o servidor: `python manage.py runserver`

## Configuração da API da Meta

Para conectar com a API da Meta Ads, você precisará:

1. Criar um app no Facebook Developers
2. Obter o App ID e App Secret
3. Configurar as permissões necessárias para ads_read
4. Adicionar as credenciais no arquivo `.env`

## Funcionalidades

- [x] Estrutura base do projeto Django
- [ ] Sistema de autenticação multi-tenant
- [ ] Modelos de dados para clientes e campanhas
- [ ] Integração com API da Meta Ads
- [ ] Dashboards interativos
- [ ] Sistema white-label
- [ ] Painel de administração master

## Tecnologias Utilizadas

- **Backend**: Django (Python)
- **Banco de Dados**: SQLite (desenvolvimento) / PostgreSQL (produção)
- **Frontend**: HTML, CSS, JavaScript, Bootstrap
- **Gráficos**: Chart.js
- **API**: Meta Marketing API
