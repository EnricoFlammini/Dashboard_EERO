---
id: homelab-mqtt
title: 12. Integração HomeLab via MQTT e Home Assistant
icon: home
summary: Cliente MQTT assíncrono, Auto-Discovery do Home Assistant, telemetria em tempo real e entidades device_tracker.
---
### Integração HomeLab via MQTT e Deteção no Home Assistant

O sistema integra-se de forma nativa com ambientes de domótica através do protocolo MQTT:

* **Deteção Automática no Home Assistant (MQTT Auto-Discovery):**
  - Publicação de acordo com os padrões oficiais sob o prefixo configurado (por omissão `homeassistant/`).
  - **Sensores de Rede:**
    - `eero WAN Download` e `eero WAN Upload` (unidade padronizada em `Mbit/s` com classe `data_rate`).
    - `eero WAN Ping` (latência em milissegundos).
    - `eero Network Health` (índice de saúde de 0 a 100).
    - `eero Connected Clients` (total de equipamentos ligados).
    - `eero Guest Clients` (dispositivos ligados ao Wi-Fi de convidados; sobe acima de 0 quando chega um convidado, útil para automações "chegou um convidado").
    - `eero Mesh Nodes Online` (número de nós eero operacionais).
  - **Seguimento de Presença (`device_tracker`):**
    - Criação automática de entidades para cada cliente com estado `home` / `not_home`.
    - Atributos completos: IP local, endereço MAC, nó ligado, banda Wi-Fi e marca temporal `last_seen_connected`.
    - Atributos `is_guest` (`true` / `false`) e `network_type` (`guest` / `main`), para que as automações distingam os clientes do Wi-Fi de convidados da rede principal.
    - Republicação automática da configuração assim que o dispositivo obtém o seu nome de rede definitivo.
* **Widget para dashboards Homelab (`GET /api/widget/summary`):**
  - Um único JSON compacto para mosaicos do Homarr, Dashy, Glance, Homepage e semelhantes: `internet`, `cloud_status`, `health_score`, `download_mbps` / `upload_mbps` atuais, `clients` (`connected`, `guests`, `known`), `mesh` (`nodes_online`, `nodes_total`), `last_speedtest` e `updated_at`.
  - Servido a partir da cache em memória do dashboard, por isso consultá-lo nunca chama a cloud eero. O acesso segue o resto da API: aberto por omissão; com `REQUIRE_LOCAL_AUTH=true` é necessário um utilizador local com sessão iniciada ou o token só de leitura `WIDGET_TOKEN` (como em `/metrics`).
* **Telemetria em Direto de Alta Frequência (`MQTT_LIVE_INTERVAL`):**
  - Permite definir um intervalo rápido independente (ex.: 5 segundos) para publicar o tráfego WAN e clientes sem sobrecarregar o broker.
* **Fiabilidade e Religação:**
  - Compatível com brokers locais e remotos (Mosquitto, EMQX, HiveMQ) com religação automática por recuo exponencial.

#### Lista rápida passo a passo
1. Verifique o estado da ligação e atualize os dados.
2. Ajuste apenas a opção pretendida e guarde.
3. Confirme que o indicador de estado é atualizado.
