---
id: kiosk-profiles-settings
title: 17. Vista Kiosk, Perfis, Brilho LED e Definições Nativas
icon: sliders
summary: Guia passo a passo para /kiosk, WIDGET_TOKEN, /profiles, brilho LED 0-100%, definições nativas eero e atualizações multiplataforma.
---
### 1. Definições nativas eero & Hub de regras
Abra **Definições > Controlos & Convidados** para alterar **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** e **IPv6 upstream**, e consulte todos os encaminhamentos de porta e reservas DHCP num só local.

### 2. Gestão dedicada de perfis (`/profiles`)
Crie perfis, renomeie, pause ou retome a Internet com um clique e atribua dispositivos em massa.

### 3. Brilho LED (0–100%)
Ajuste todos os nós não-Echo com **Todos os LEDs** ou individualmente em cada cartão de nó.

### 4. Vista Kiosk (`/kiosk`) e `WIDGET_TOKEN`
Use `/kiosk?compact=1&refresh=15&theme=dark` em tablets ou iframes. Com `REQUIRE_LOCAL_AUTH=true`, configure `WIDGET_TOKEN` (apenas leitura em `/api/widget/summary` e `/metrics`).

### 5. Atualizações multiplataforma
A página **Atualizações** apresenta o ambiente detetado, a pasta `DATA_DIR` e o comando adequado.
