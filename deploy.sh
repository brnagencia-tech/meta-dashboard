#!/bin/bash

# Meta Dashboard - Script de Deploy para Produção
# Autor: Manus AI
# Versão: 1.0

set -e  # Parar execução em caso de erro

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para log colorido
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warning() {
    echo -e "${YELLOW}[WARNING] $1${NC}"
}

error() {
    echo -e "${RED}[ERROR] $1${NC}"
    exit 1
}

info() {
    echo -e "${BLUE}[INFO] $1${NC}"
}

# Verificar se está rodando como root
if [[ $EUID -eq 0 ]]; then
   error "Este script não deve ser executado como root"
fi

# Configurações
PROJECT_NAME="meta_dashboard"
PROJECT_DIR="/var/www/$PROJECT_NAME"
BACKUP_DIR="/var/backups/$PROJECT_NAME"
VENV_DIR="$PROJECT_DIR/venv"
NGINX_SITE="/etc/nginx/sites-available/$PROJECT_NAME"
SYSTEMD_SERVICE="/etc/systemd/system/$PROJECT_NAME.service"

log "Iniciando deploy do Meta Dashboard..."

# Função para criar backup
create_backup() {
    log "Criando backup do sistema atual..."
    
    # Criar diretório de backup se não existir
    sudo mkdir -p $BACKUP_DIR
    
    # Backup do banco de dados
    if [ -f "$PROJECT_DIR/db.sqlite3" ]; then
        sudo cp "$PROJECT_DIR/db.sqlite3" "$BACKUP_DIR/db_backup_$(date +%Y%m%d_%H%M%S).sqlite3"
        log "Backup do banco de dados criado"
    fi
    
    # Backup dos arquivos de mídia
    if [ -d "$PROJECT_DIR/media" ]; then
        sudo tar -czf "$BACKUP_DIR/media_backup_$(date +%Y%m%d_%H%M%S).tar.gz" -C "$PROJECT_DIR" media/
        log "Backup dos arquivos de mídia criado"
    fi
    
    # Backup das configurações
    if [ -f "$PROJECT_DIR/.env" ]; then
        sudo cp "$PROJECT_DIR/.env" "$BACKUP_DIR/env_backup_$(date +%Y%m%d_%H%M%S)"
        log "Backup das configurações criado"
    fi
}

# Função para instalar dependências do sistema
install_system_dependencies() {
    log "Instalando dependências do sistema..."
    
    sudo apt update
    sudo apt install -y \
        python3.11 \
        python3.11-venv \
        python3.11-dev \
        python3-pip \
        postgresql \
        postgresql-contrib \
        nginx \
        redis-server \
        git \
        curl \
        supervisor \
        certbot \
        python3-certbot-nginx
    
    log "Dependências do sistema instaladas"
}

# Função para configurar PostgreSQL
setup_postgresql() {
    log "Configurando PostgreSQL..."
    
    # Verificar se o usuário já existe
    if sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='$PROJECT_NAME'" | grep -q 1; then
        info "Usuário PostgreSQL já existe"
    else
        # Criar usuário e banco de dados
        sudo -u postgres createuser --createdb --pwprompt $PROJECT_NAME
        sudo -u postgres createdb -O $PROJECT_NAME $PROJECT_NAME
        log "Usuário e banco PostgreSQL criados"
    fi
}

# Função para configurar o projeto
setup_project() {
    log "Configurando projeto Django..."
    
    # Criar diretório do projeto
    sudo mkdir -p $PROJECT_DIR
    sudo chown $USER:$USER $PROJECT_DIR
    
    # Copiar arquivos do projeto
    cp -r . $PROJECT_DIR/
    cd $PROJECT_DIR
    
    # Criar ambiente virtual
    python3.11 -m venv $VENV_DIR
    source $VENV_DIR/bin/activate
    
    # Instalar dependências Python
    pip install --upgrade pip
    pip install -r requirements.txt
    pip install gunicorn psycopg2-binary
    
    log "Projeto Django configurado"
}

# Função para configurar variáveis de ambiente
setup_environment() {
    log "Configurando variáveis de ambiente..."
    
    if [ ! -f "$PROJECT_DIR/.env" ]; then
        cat > "$PROJECT_DIR/.env" << EOF
# Configurações de Produção
DEBUG=False
SECRET_KEY=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# Banco de Dados
DATABASE_URL=postgresql://$PROJECT_NAME:password@localhost:5432/$PROJECT_NAME

# Criptografia
ENCRYPTION_KEY=$(python3 -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')

# Email (configurar com seus dados)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Meta API (configurar com suas credenciais)
META_APP_ID=your-meta-app-id
META_APP_SECRET=your-meta-app-secret

# Redis
REDIS_URL=redis://localhost:6379/0

# Arquivos estáticos
STATIC_ROOT=$PROJECT_DIR/staticfiles/
MEDIA_ROOT=$PROJECT_DIR/media/
EOF
        
        warning "Arquivo .env criado com valores padrão. EDITE AS CONFIGURAÇÕES antes de continuar!"
        warning "Especialmente: DATABASE_URL, EMAIL_*, META_APP_*"
        read -p "Pressione Enter após editar o arquivo .env..."
    fi
    
    log "Variáveis de ambiente configuradas"
}

# Função para executar migrações
run_migrations() {
    log "Executando migrações do banco de dados..."
    
    cd $PROJECT_DIR
    source $VENV_DIR/bin/activate
    
    python manage.py collectstatic --noinput
    python manage.py migrate
    
    # Criar superusuário se não existir
    python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superusuário criado: admin/admin123')
else:
    print('Superusuário já existe')
EOF
    
    log "Migrações executadas"
}

# Função para configurar Nginx
setup_nginx() {
    log "Configurando Nginx..."
    
    sudo tee $NGINX_SITE > /dev/null << EOF
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirecionar para HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # Certificados SSL (configurar com certbot)
    # ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    # ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Configurações SSL
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    
    # Logs
    access_log /var/log/nginx/${PROJECT_NAME}_access.log;
    error_log /var/log/nginx/${PROJECT_NAME}_error.log;
    
    # Arquivos estáticos
    location /static/ {
        alias $PROJECT_DIR/staticfiles/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location /media/ {
        alias $PROJECT_DIR/media/;
        expires 1y;
        add_header Cache-Control "public";
    }
    
    # Proxy para Django
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Segurança
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
}
EOF
    
    # Ativar site
    sudo ln -sf $NGINX_SITE /etc/nginx/sites-enabled/
    sudo rm -f /etc/nginx/sites-enabled/default
    
    # Testar configuração
    sudo nginx -t
    
    log "Nginx configurado"
}

# Função para configurar Gunicorn como serviço
setup_gunicorn_service() {
    log "Configurando serviço Gunicorn..."
    
    sudo tee $SYSTEMD_SERVICE > /dev/null << EOF
[Unit]
Description=Meta Dashboard Gunicorn daemon
Requires=postgresql.service
After=network.target postgresql.service

[Service]
Type=notify
User=$USER
Group=www-data
RuntimeDirectory=$PROJECT_NAME
WorkingDirectory=$PROJECT_DIR
Environment=PATH=$VENV_DIR/bin
EnvironmentFile=$PROJECT_DIR/.env
ExecStart=$VENV_DIR/bin/gunicorn \\
    --bind 127.0.0.1:8000 \\
    --workers 4 \\
    --worker-class gevent \\
    --worker-connections 1000 \\
    --max-requests 1000 \\
    --max-requests-jitter 100 \\
    --timeout 30 \\
    --keep-alive 2 \\
    --log-level info \\
    --log-file /var/log/$PROJECT_NAME/gunicorn.log \\
    --access-logfile /var/log/$PROJECT_NAME/access.log \\
    dashboard_project.wsgi:application
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF
    
    # Criar diretório de logs
    sudo mkdir -p /var/log/$PROJECT_NAME
    sudo chown $USER:www-data /var/log/$PROJECT_NAME
    
    # Recarregar systemd e ativar serviço
    sudo systemctl daemon-reload
    sudo systemctl enable $PROJECT_NAME
    
    log "Serviço Gunicorn configurado"
}

# Função para configurar SSL com Let's Encrypt
setup_ssl() {
    log "Configurando SSL com Let's Encrypt..."
    
    read -p "Digite seu domínio (ex: yourdomain.com): " DOMAIN
    read -p "Digite seu email para o certificado SSL: " EMAIL
    
    if [ ! -z "$DOMAIN" ] && [ ! -z "$EMAIL" ]; then
        # Atualizar configuração do Nginx com o domínio correto
        sudo sed -i "s/yourdomain.com/$DOMAIN/g" $NGINX_SITE
        sudo systemctl reload nginx
        
        # Obter certificado SSL
        sudo certbot --nginx -d $DOMAIN -d www.$DOMAIN --email $EMAIL --agree-tos --no-eff-email
        
        log "SSL configurado para $DOMAIN"
    else
        warning "SSL não configurado. Configure manualmente depois."
    fi
}

# Função para configurar monitoramento
setup_monitoring() {
    log "Configurando monitoramento básico..."
    
    # Script de monitoramento
    sudo tee /usr/local/bin/monitor_$PROJECT_NAME.sh > /dev/null << 'EOF'
#!/bin/bash

PROJECT_NAME="meta_dashboard"
LOG_FILE="/var/log/$PROJECT_NAME/monitor.log"

# Verificar se o serviço está rodando
if ! systemctl is-active --quiet $PROJECT_NAME; then
    echo "$(date): Serviço $PROJECT_NAME não está rodando. Tentando reiniciar..." >> $LOG_FILE
    systemctl restart $PROJECT_NAME
fi

# Verificar se o Nginx está rodando
if ! systemctl is-active --quiet nginx; then
    echo "$(date): Nginx não está rodando. Tentando reiniciar..." >> $LOG_FILE
    systemctl restart nginx
fi

# Verificar espaço em disco
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 90 ]; then
    echo "$(date): Espaço em disco baixo: ${DISK_USAGE}%" >> $LOG_FILE
fi
EOF
    
    sudo chmod +x /usr/local/bin/monitor_$PROJECT_NAME.sh
    
    # Adicionar ao crontab
    (crontab -l 2>/dev/null; echo "*/5 * * * * /usr/local/bin/monitor_$PROJECT_NAME.sh") | crontab -
    
    log "Monitoramento configurado"
}

# Função para iniciar serviços
start_services() {
    log "Iniciando serviços..."
    
    sudo systemctl start postgresql
    sudo systemctl start redis-server
    sudo systemctl start $PROJECT_NAME
    sudo systemctl start nginx
    
    # Verificar status
    sleep 5
    
    if systemctl is-active --quiet $PROJECT_NAME; then
        log "✅ Serviço Django iniciado com sucesso"
    else
        error "❌ Falha ao iniciar serviço Django"
    fi
    
    if systemctl is-active --quiet nginx; then
        log "✅ Nginx iniciado com sucesso"
    else
        error "❌ Falha ao iniciar Nginx"
    fi
}

# Função para executar testes pós-deploy
run_post_deploy_tests() {
    log "Executando testes pós-deploy..."
    
    # Testar se a aplicação responde
    if curl -f -s http://localhost > /dev/null; then
        log "✅ Aplicação respondendo na porta 80"
    else
        warning "⚠️  Aplicação não responde na porta 80"
    fi
    
    # Testar admin
    if curl -f -s http://localhost/admin/ > /dev/null; then
        log "✅ Admin Django acessível"
    else
        warning "⚠️  Admin Django não acessível"
    fi
    
    log "Testes pós-deploy concluídos"
}

# Função para mostrar informações finais
show_final_info() {
    log "Deploy concluído com sucesso! 🎉"
    
    echo ""
    echo "=================================================="
    echo "           META DASHBOARD - DEPLOY INFO"
    echo "=================================================="
    echo ""
    echo "📁 Diretório do projeto: $PROJECT_DIR"
    echo "🗄️  Backups salvos em: $BACKUP_DIR"
    echo "📋 Logs do sistema: /var/log/$PROJECT_NAME/"
    echo ""
    echo "🔧 COMANDOS ÚTEIS:"
    echo "   Reiniciar aplicação: sudo systemctl restart $PROJECT_NAME"
    echo "   Ver logs: sudo journalctl -u $PROJECT_NAME -f"
    echo "   Nginx logs: sudo tail -f /var/log/nginx/${PROJECT_NAME}_*.log"
    echo ""
    echo "🌐 ACESSO:"
    echo "   Site: http://localhost (ou seu domínio)"
    echo "   Admin: http://localhost/admin/"
    echo "   Usuário: admin"
    echo "   Senha: admin123"
    echo ""
    echo "⚠️  PRÓXIMOS PASSOS:"
    echo "   1. Editar $PROJECT_DIR/.env com suas configurações"
    echo "   2. Configurar domínio no Nginx"
    echo "   3. Configurar SSL com certbot"
    echo "   4. Alterar senha do admin"
    echo "   5. Configurar backup automático"
    echo ""
    echo "=================================================="
}

# Menu principal
main() {
    echo "=================================================="
    echo "        META DASHBOARD - SCRIPT DE DEPLOY"
    echo "=================================================="
    echo ""
    echo "Este script irá instalar e configurar o Meta Dashboard"
    echo "em ambiente de produção."
    echo ""
    read -p "Deseja continuar? (y/N): " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Deploy cancelado."
        exit 0
    fi
    
    # Executar funções de deploy
    create_backup
    install_system_dependencies
    setup_postgresql
    setup_project
    setup_environment
    run_migrations
    setup_nginx
    setup_gunicorn_service
    setup_monitoring
    start_services
    run_post_deploy_tests
    
    # Perguntar sobre SSL
    echo ""
    read -p "Deseja configurar SSL agora? (y/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        setup_ssl
    fi
    
    show_final_info
}

# Verificar argumentos da linha de comando
case "${1:-}" in
    "backup")
        create_backup
        ;;
    "restart")
        sudo systemctl restart $PROJECT_NAME nginx
        log "Serviços reiniciados"
        ;;
    "logs")
        sudo journalctl -u $PROJECT_NAME -f
        ;;
    "status")
        systemctl status $PROJECT_NAME nginx postgresql redis-server
        ;;
    "update")
        log "Atualizando aplicação..."
        cd $PROJECT_DIR
        git pull
        source $VENV_DIR/bin/activate
        pip install -r requirements.txt
        python manage.py collectstatic --noinput
        python manage.py migrate
        sudo systemctl restart $PROJECT_NAME
        log "Aplicação atualizada"
        ;;
    *)
        main
        ;;
esac
