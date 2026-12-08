---
id: multi-channel-alerts
title: 14. Alertas Multicanal e Notificações de Emergência
icon: bell
summary: Despachador multicanal (Telegram, Discord, Webhook, Pushover, Ntfy, Apprise para Microsoft Teams, Slack, Google Chat e Gotify) e alertas especializados de rede.
---
### Alertas Multicanal e Notificações de Emergência

O motor de notificações possibilita a distribuição paralela de eventos críticos por múltiplos canais:

* **Canais Suportados:**
  - **Bot do Telegram:** Alertas instantâneos em HTML com detalhes do nó e do equipamento.
  - **Webhook do Discord:** Notificações enriquecidas com cartões visuais e cores por gravidade.
  - **Pushover:** Avisos push prioritários para dispositivos móveis.
  - **Ntfy (sh) Nativo:** Suporte para servidores públicos `ntfy.sh` ou instâncias próprias com autenticação por token.
  - **Webhook Genérico:** Envio de dados em formato JSON para automações externas (Node-RED, n8n, Home Assistant).
  - **Apprise:** Uma única configuração para chegar ao Microsoft Teams, Slack, Google Chat, Gotify e mais de 100 serviços (ver abaixo).
* **Painéis de Configuração e Ocultação de Segredos:**
  - Cartões dedicados em *Definições -> Controlos* com botão de **Teste Imediato**.
  - Ocultação de tokens e endereços URL como `••••••••` para evitar divulgação acidental.
* **Alertas Especializados Integrados:**
  - **Degradação de Bufferbloat:** Aviso imediato perante aumentos acentuados de latência sob carga de rede.
  - **Anomalia no Nó Mesh:** Alerta de radar DFS ou enfraquecimento da ligação sem fios entre nós.
  - **Equipamento Desconhecido Ligado:** Notificação no momento em que um novo dispositivo se associa à rede.
  - **Nó Desligado:** Aviso prioritário em caso de perda de comunicação de qualquer ponto eero.

### Apprise: Microsoft Teams, Slack, Google Chat, Gotify e mais

O [Apprise](https://github.com/caronc/apprise) é uma biblioteca de notificações integrada que corre dentro da aplicação e envia diretamente para cada serviço sem servidores adicionais. Ative-a em **Notificações** e introduza um ou mais URLs Apprise separados por vírgulas ou espaços (também configurável via `APPRISE_URLS`). Depois de guardar, os URLs ficam mascarados (`••••••••`) e **Testar** envia uma mensagem de teste para todos os serviços configurados.

Os alertas mantêm a respetiva gravidade (ícones, cores e formatação adaptados a cada plataforma):

* **Microsoft Teams:** cole o URL do webhook Workflows exatamente como é fornecido (`powerplatform.com` ou `logic.azure.com`).
  - Crie o webhook **a partir do Teams** (**⋯ → Workflows** → **Send webhook alerts to a channel/chat**) para obter um URL assinado terminado em `&sig=…`.
  - Fluxos criados no Power Automate com *Qualquer utilizador no meu inquilino* exigem OAuth e devolvem HTTP 401.
  - Para alertas pessoais, publique em **Chat with Flow bot** indicando-se a si mesmo como destinatário.
* **Slack:** `slack://TokenA/TokenB/TokenC/#canal` ou o URL completo `https://hooks.slack.com/services/…`.
* **Google Chat:** cole o URL do webhook do espaço (`https://chat.googleapis.com/v1/spaces/…`).
* **Gotify:** `gotify://o-seu-servidor/AppToken` (ou `gotifys://` para HTTPS).
* **Outros serviços:** consulte a [wiki do Apprise](https://github.com/caronc/apprise/wiki) para a lista completa de formatos suportados.
