# Meta Dashboard - Manual do Usuário

**Versão:** 1.0  
**Data:** Setembro 2025

## Introdução

Bem-vindo ao Meta Dashboard, sua plataforma completa para gerenciamento de campanhas Meta Ads. Este manual irá guiá-lo através de todas as funcionalidades do sistema, desde o primeiro acesso até o uso avançado de todas as ferramentas disponíveis.

## Primeiros Passos

### Acessando o Sistema

1. **Acesse a URL fornecida** pelo administrador do sistema
2. **Digite suas credenciais** de login (usuário e senha)
3. **Clique em "Entrar"** para acessar o dashboard

### Tipos de Usuário

O sistema possui três níveis de acesso:

| Tipo | Descrição | Permissões |
|------|-----------|------------|
| **Master** | Administrador geral | Acesso total ao sistema |
| **Proprietário** | Dono da conta | Gerencia usuários e configurações |
| **Gestor de Tráfego** | Operador | Visualiza e opera campanhas |

## Dashboard Principal

### Visão Geral

Ao fazer login, você verá o dashboard principal com:

- **Métricas consolidadas** dos últimos 30 dias
- **Gráfico de performance** dos últimos 7 dias
- **Top 5 campanhas** por gasto
- **Resumo de contas Meta** conectadas

### Métricas Principais

#### Cards de Métricas
- **Impressões:** Número total de visualizações dos anúncios
- **Cliques:** Número de cliques nos anúncios
- **Gasto Total:** Valor investido em campanhas
- **Conversões:** Ações desejadas realizadas pelos usuários

#### KPIs Calculados Automaticamente
- **CTR (Taxa de Cliques):** Percentual de pessoas que clicaram
- **CPC (Custo por Clique):** Valor médio pago por cada clique
- **CPM (Custo por Mil Impressões):** Custo para alcançar 1.000 pessoas
- **ROAS (Retorno sobre Investimento):** Receita gerada por real investido

## Gerenciamento de Contas Meta

### Acessando Contas Meta

1. **Clique em "Contas Meta"** na sidebar
2. **Visualize todas as contas** conectadas ao seu cliente
3. **Veja o status** de cada conta (ativa, sincronizando, erro)

### Testando Conexão

Para verificar se uma conta está funcionando:

1. **Clique no botão "Testar Conexão"** na conta desejada
2. **Aguarde o resultado** (sucesso ou erro)
3. **Verifique a mensagem** de status retornada

### Sincronizando Dados

#### Sincronização Individual
1. **Clique em "Sincronizar"** na conta específica
2. **Escolha o tipo:**
   - **Campanhas:** Importa campanhas e conjuntos de anúncios
   - **Insights:** Importa métricas de performance
   - **Completa:** Importa tudo (campanhas + insights)

#### Sincronização em Lote
1. **Clique em "Sincronizar Todas"** no topo da página
2. **Aguarde a conclusão** de todas as contas
3. **Verifique o relatório** de sincronização

### Interpretando Status das Contas

| Status | Significado | Ação Recomendada |
|--------|-------------|------------------|
| **🟢 Ativa** | Funcionando normalmente | Nenhuma ação necessária |
| **🟡 Sincronizando** | Importando dados | Aguardar conclusão |
| **🔴 Erro** | Problema de conexão | Testar conexão e verificar credenciais |
| **⚪ Inativa** | Conta desabilitada | Contatar administrador |

## Gerenciamento de Landing Pages

### Acessando Landing Pages

1. **Clique em "Landing Pages"** na sidebar
2. **Visualize todas as páginas** do seu cliente
3. **Veja métricas** de cada página (visualizações, conversões, taxa)

### Criando Nova Landing Page

**Nota:** Esta funcionalidade está disponível apenas no painel administrativo. Contate o administrador para criar novas landing pages.

### Visualizando Detalhes

1. **Clique no nome** da landing page desejada
2. **Veja informações detalhadas:**
   - Configurações de acesso
   - Métricas de performance
   - Lista de leads capturados
   - Configurações de pixel

### Exportando Leads

Para exportar os leads de uma landing page:

1. **Acesse os detalhes** da landing page
2. **Clique em "Exportar Leads"**
3. **Baixe o arquivo CSV** com todos os dados

#### Dados Incluídos na Exportação
- **Informações pessoais:** Nome, email, telefone, mensagem
- **Dados de rastreamento:** IP, origem do tráfego (UTM)
- **Informações de conversão:** Data e hora da captura
- **Dados do Facebook Pixel:** IDs de rastreamento

## Configurações de Branding (Proprietários)

### Acessando Configurações

**Disponível apenas para Proprietários:**

1. **Clique em "Configurações"** na sidebar
2. **Selecione "Branding"**
3. **Visualize as configurações** atuais

### Personalizando Identidade Visual

#### Upload de Logo
1. **Clique em "Escolher arquivo"** no campo Logo
2. **Selecione uma imagem** (PNG recomendado, 200x60px)
3. **Clique em "Salvar"** para aplicar

#### Configurando Cores
1. **Clique no seletor de cor** para cada campo:
   - **Cor Primária:** Cor principal da interface
   - **Cor Secundária:** Cor de apoio
   - **Cor de Destaque:** Cor para elementos importantes
2. **Visualize a prévia** em tempo real
3. **Clique em "Salvar"** para aplicar

#### Configurações de SEO
- **Título da Página:** Aparece na aba do navegador
- **Descrição:** Aparece nos resultados de busca
- **Favicon:** Ícone do site (32x32px recomendado)

### Domínio Personalizado

Para configurar um domínio personalizado (ex: dashboard.suaempresa.com):

1. **Digite o domínio** no campo correspondente
2. **Clique em "Salvar"**
3. **Contate o suporte técnico** para configuração DNS

## Gerenciamento de Usuários (Proprietários)

### Visualizando Usuários

1. **Clique em "Usuários"** na sidebar
2. **Veja todos os usuários** do seu cliente
3. **Visualize roles** e status de cada usuário

### Convidando Gestor de Tráfego

1. **Clique em "Convidar Usuário"**
2. **Preencha os dados:**
   - Nome completo
   - Email
   - Role (Gestor de Tráfego)
3. **Clique em "Enviar Convite"**
4. **O usuário receberá** um email com instruções

### Gerenciando Permissões

#### Roles Disponíveis
- **Gestor de Tráfego:** Acesso apenas aos dados de campanhas
- **Proprietário:** Acesso completo às configurações do cliente

#### Alterando Permissões
1. **Clique no usuário** desejado
2. **Selecione o novo role**
3. **Clique em "Salvar"**

## Interpretando Métricas e Relatórios

### Métricas de Campanhas

#### Impressões
- **O que é:** Quantas vezes seu anúncio foi exibido
- **Como interpretar:** Maior número = maior alcance
- **Meta típica:** Varia conforme objetivo da campanha

#### CTR (Click-Through Rate)
- **O que é:** Percentual de pessoas que clicaram no anúncio
- **Fórmula:** (Cliques ÷ Impressões) × 100
- **Benchmarks:**
  - **Excelente:** > 2%
  - **Bom:** 1-2%
  - **Precisa melhorar:** < 1%

#### CPC (Cost Per Click)
- **O que é:** Quanto você paga por cada clique
- **Como otimizar:** Melhorar relevância do anúncio
- **Varia por:** Setor, público-alvo, concorrência

#### ROAS (Return on Ad Spend)
- **O que é:** Quanto de receita cada real investido gera
- **Fórmula:** Receita ÷ Gasto em Anúncios
- **Interpretação:**
  - **ROAS 4:1:** Cada R$ 1 investido gera R$ 4 de receita
  - **Meta mínima:** Geralmente 3:1 ou superior

### Gráficos de Performance

#### Gráfico de Linha (Últimos 7 dias)
- **Eixo X:** Dias da semana
- **Eixo Y:** Valores das métricas
- **Linhas coloridas:** Diferentes métricas (impressões, cliques, gasto)

#### Como Interpretar Tendências
- **Linha ascendente:** Crescimento da métrica
- **Linha descendente:** Queda da métrica
- **Linha estável:** Performance consistente
- **Picos e vales:** Variações por dia da semana

## Solução de Problemas Comuns

### Problemas de Login

#### "Credenciais inválidas"
1. **Verifique** se digitou usuário e senha corretamente
2. **Certifique-se** de que Caps Lock está desligado
3. **Contate o administrador** se o problema persistir

#### "Conta desativada"
1. **Contate o proprietário** da conta
2. **Ou contate o administrador** do sistema

### Problemas com Contas Meta

#### "Erro de conexão"
**Possíveis causas:**
- Token de acesso expirado
- Permissões insuficientes
- Conta Meta suspensa

**Soluções:**
1. **Clique em "Testar Conexão"** para diagnóstico
2. **Contate o administrador** para renovar credenciais
3. **Verifique no Business Manager** se a conta está ativa

#### "Sincronização falhou"
1. **Tente novamente** após alguns minutos
2. **Verifique** se há campanhas ativas na conta
3. **Contate o suporte** se o erro persistir

### Problemas com Landing Pages

#### "Página não encontrada"
1. **Verifique** se a URL está correta
2. **Confirme** se a página está ativa
3. **Contate o administrador** para verificar configurações

#### "Leads não estão sendo capturados"
1. **Verifique** se o formulário tem `data-lead-capture="true"`
2. **Teste** o formulário manualmente
3. **Contate o suporte técnico** para diagnóstico

## Dicas de Uso Avançado

### Otimizando Performance de Campanhas

#### Análise de CTR
- **CTR baixo:** Teste novos criativos ou públicos
- **CTR alto:** Aumente o orçamento para escalar
- **Compare** CTR entre diferentes campanhas

#### Gestão de Orçamento
- **Monitore CPC** diariamente
- **Redistribua orçamento** para campanhas com melhor ROAS
- **Pause campanhas** com performance ruim

#### Segmentação de Público
- **Analise** quais públicos têm melhor CTR
- **Crie campanhas separadas** para públicos de alta performance
- **Teste** novos públicos similares aos que convertem

### Usando Dados de Landing Pages

#### Análise de Conversão
- **Compare** taxas de conversão entre páginas
- **Identifique** páginas com melhor performance
- **Replique** elementos de sucesso em outras páginas

#### Otimização de Formulários
- **Analise** onde os usuários abandonam o formulário
- **Teste** formulários mais simples
- **Use** campos obrigatórios apenas quando necessário

### Relatórios Personalizados

#### Exportação de Dados
1. **Acesse** a seção desejada (campanhas, leads, etc.)
2. **Use filtros** para selecionar período específico
3. **Exporte** dados em CSV para análise externa

#### Análise em Excel/Google Sheets
- **Importe** dados exportados
- **Crie** tabelas dinâmicas para análise
- **Gere** gráficos personalizados
- **Compartilhe** relatórios com equipe

## Melhores Práticas

### Monitoramento Diário

#### Checklist Diário
- [ ] Verificar métricas do dashboard principal
- [ ] Analisar performance das campanhas ativas
- [ ] Revisar novos leads capturados
- [ ] Verificar status das contas Meta

#### Alertas Importantes
- **CPC muito alto:** Pode indicar baixa relevância
- **CTR muito baixo:** Criativos podem precisar de atualização
- **Gasto acima do orçamento:** Verificar configurações de campanha

### Otimização Semanal

#### Análise de Tendências
- **Compare** performance semana atual vs anterior
- **Identifique** padrões por dia da semana
- **Ajuste** orçamentos baseado em performance

#### Testes A/B
- **Teste** diferentes criativos
- **Varie** textos de anúncios
- **Experimente** diferentes públicos-alvo

### Relatórios Mensais

#### Métricas Principais
- **ROAS médio** do mês
- **Custo por lead** por fonte de tráfego
- **Taxa de conversão** por landing page
- **Crescimento** mês a mês

#### Planejamento Futuro
- **Identifique** oportunidades de melhoria
- **Planeje** novos testes para próximo mês
- **Ajuste** estratégia baseada em resultados

## Suporte e Contato

### Canais de Suporte

#### Suporte Técnico
- **Email:** suporte@seudominio.com
- **Horário:** Segunda a Sexta, 9h às 18h
- **Tempo de resposta:** Até 24 horas

#### Suporte Comercial
- **Email:** comercial@seudominio.com
- **Telefone:** (11) 9999-9999
- **WhatsApp:** Disponível no horário comercial

### Recursos Adicionais

#### Documentação
- **Manual técnico** para desenvolvedores
- **Guias de integração** com Meta API
- **Tutoriais em vídeo** (em desenvolvimento)

#### Treinamentos
- **Webinars mensais** sobre otimização
- **Treinamento personalizado** para equipes
- **Certificação** em uso da plataforma

## Atualizações e Novidades

### Próximas Funcionalidades

#### Em Desenvolvimento
- **Relatórios automáticos** por email
- **Alertas personalizados** por WhatsApp
- **Integração** com Google Ads
- **Dashboard mobile** nativo

#### Melhorias Planejadas
- **IA para otimização** automática de campanhas
- **Sugestões inteligentes** de públicos
- **Análise preditiva** de performance

### Changelog

#### Versão 1.0 (Setembro 2025)
- ✅ Sistema multi-tenant completo
- ✅ Integração Meta Ads API
- ✅ Gerenciamento de landing pages
- ✅ Sistema white-label
- ✅ Dashboard interativo
- ✅ Exportação de dados

---

**Manual elaborado por:** Manus AI  
**Última atualização:** Setembro 2025  
**Versão do sistema:** 1.0

Para dúvidas não cobertas neste manual, entre em contato com nossa equipe de suporte.
