# Meta Business SDK - Informações Coletadas

## Instalação Python

### Comando de Instalação
```bash
pip install facebook_business
```

### Exemplo de Código Básico
```python
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount

my_app_id = '{app-id}'
my_app_secret = '{appsecret}'
my_access_token = '{access-token}'
FacebookAdsApi.init(my_app_id, my_app_secret, my_access_token)
my_account = AdAccount('act_{adaccount-id}')
campaigns = my_account.get_campaigns()
print(campaigns)
```

## Requisitos Antes de Começar

1. **Meta Developer Account** registrado
2. **Meta App** com configurações básicas
3. **App Secret** da aplicação
4. **Ad Account ID** da conta de anúncios
5. **Page Access Token** ou **User Access Token**

## Estrutura de Objetos Principais

- **AdAccount**: Conta de anúncios
- **Campaign**: Campanhas
- **AdSet**: Conjuntos de anúncios  
- **Ad**: Anúncios individuais
- **Insights**: Métricas e dados de performance

## Próximos Passos para Implementação

1. Instalar facebook_business SDK
2. Configurar autenticação OAuth
3. Criar modelos para armazenar dados de campanhas
4. Implementar sincronização de dados
5. Criar sistema de cache para performance

## Links Importantes

- Documentação: https://developers.facebook.com/docs/business-sdk/getting-started/
- GitHub SDK: https://github.com/facebook/facebook-python-business-sdk
- Marketing API: https://developers.facebook.com/docs/marketing-api/


## Seção Python Completa da Documentação

### Instalação
```bash
pip install facebook_business
```

### Código de Exemplo Completo
```python
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount

my_app_id = '{app-id}'
my_app_secret = '{appsecret}'
my_access_token = '{access-token}'
FacebookAdsApi.init(my_app_id, my_app_secret, my_access_token)
my_account = AdAccount('act_{adaccount-id}')
campaigns = my_account.get_campaigns()
print(campaigns)
```

### Teste da Instalação
```bash
python test.py
```

### Observações Importantes
- O SDK é distribuído como um módulo pypi
- Pode ser necessário configurar virtualenv, pyenv ou conda
- Se houver erro de token expirado, solicitar novo Page Access Token
- O ID da conta deve ter o prefixo 'act_' antes do número da conta

### Estrutura de Imports Necessários
```python
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
```

### Inicialização da API
```python
FacebookAdsApi.init(app_id, app_secret, access_token)
```
