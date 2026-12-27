---
id: device-details
title: 5. Metadados de Dispositivo, IPs Estáticos e Reencaminhamento de Portas
icon: adjustments
summary: Perfil, nomes personalizados, ícones de categoria, notas locais, reservas DHCP, IPv6 e port forwarding.
---
### Gestão e Configuração Individual de Dispositivos

* **Janela de Detalhes do Dispositivo:**
  - **Nome e Categoria Personalizados:** Atribua categorias (Computador, Telemóvel, Casa Inteligente, Entretenimento, Gaming, Servidor/NAS, Outro) guardadas na base SQLite local.
  - **Notas e Documentação Local:** Espaço livre para apontamentos sobre localização, portas de serviços ou manutenção. As notas não são cifradas: não guarde palavras-passe nelas.
  - **Endereços IPv6 Dual-Stack e Cópia em 1 Clique:** Painel dedicado que lista endereços SLAAC e locais com botão de cópia rápida.
  - **Reserva DHCP (IP Estático):** Defina um endereço IP permanente com verificação automática de conflitos.
  - **Reencaminhamento de Portas e Firewall IPv6:** Configure regras IPv4 (Porta WAN -> Porta LAN) e aberturas de firewall IPv6 (pinholes) para portas TCP/UDP.
  - **Mudança de Perfil:** Reatribua o dispositivo a outro perfil eero diretamente na janela de edição.
  - **Seletor Visual de Categorias:** Escolha ícones intuitivos com opção de reposição para os valores predefinidos da eero.
  - **Sincronização Imediata da Cache RAM:** Ao guardar metadados, a cache em memória é atualizada imediatamente sem esperar pelo próximo ciclo.
