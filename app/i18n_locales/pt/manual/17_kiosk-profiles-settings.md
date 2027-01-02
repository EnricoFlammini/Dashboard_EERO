---
id: kiosk-profiles-settings
title: 17. Vista Kiosk, Perfis, Brilho LED e Definições Nativas
icon: sliders
summary: Guia passo a passo para /kiosk, WIDGET_TOKEN, /profiles, brilho LED 0-100%, definições nativas eero e atualizações multiplataforma.
---
### 1. Definições nativas eero & Hub de regras
Abra **Definições > Controlos & Convidados** para alterar **SQM**, **UPnP**, **Band Steering**, **WPA3**, **Thread** e **IPv6 upstream**, e consulte todos os encaminhamentos de porta e reservas DHCP num só local. As duas listas começam fechadas e indicam quantas entradas têm; abrem com um clique ou ao pesquisar.

### 2. Gestão dedicada de perfis (`/profiles`)
Crie perfis, renomeie, pause ou retome a Internet com um clique e atribua dispositivos em massa. Só são apresentados os dispositivos sem perfil: para mover um, remova-o primeiro do perfil atual.

### 3. Brilho LED (0–100%)
Ajuste todos os nós não-Echo com **Todos os LEDs** ou individualmente em cada cartão de nó.
Para localizar um eero, clique em **Encontrar** no seu cartão: a luz pisca cerca de 15 segundos e depois volta ao estado anterior.

### 4. Vista Kiosk (`/kiosk`) e `WIDGET_TOKEN`
Use `/kiosk?compact=1&refresh=15&theme=dark` em tablets ou iframes. Com `REQUIRE_LOCAL_AUTH=true`, configure `WIDGET_TOKEN` (apenas leitura em `/api/widget/summary` e `/metrics`).

### 5. Atualizações multiplataforma
A página **Atualizações** apresenta o ambiente detetado, a pasta `DATA_DIR` e o comando adequado.

### 6. Temporizador Wi-Fi Convidados, Pausas Temporizadas, Silêncio e Histórico (v1.8.2)
1. **Temporizador Wi-Fi Convidados:** Em **Definições > Controlos e Convidados**, ative a rede de convidados por `1h`, `2h`, `4h`, `8h` ou **Até às 10:00**. O temporizador fica guardado em SQLite e desliga-se automaticamente no servidor.
2. **Pausas Temporizadas (Dispositivos e Perfis):** Pause um dispositivo ou perfil (`/profiles`) por `30m`, `1h`, `2h` ou **Até às 07:00** com retoma automática ao expirar. **Personalizado...** permite qualquer outra duração até 7 dias, também para o Wi-Fi de convidados.
3. **Horas de Silêncio e Proteção eeroOS:** Em **Definições > Controlos e Convidados > Notificações**, configure horas de silêncio (com exceção opcional para quedas WAN/cloud) e retenção de alertas durante atualizações eeroOS.
4. **Sino de Notificações (30 dias):** Clique no sino no cabeçalho para consultar os últimos 30 dias, ver o estado de entrega, marcar como lidas ou limpar o histórico (Admin).
