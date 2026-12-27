---
id: statistics-usage
title: 10. Estatísticas, Consumo de Dados e Centro de Exportação
icon: chart-bar
summary: Análise de tráfego por dispositivo, widget Top Bandwidth Hogs, gráficos de distribuição e exportação CSV/JSON.
---
### Estatísticas Avançadas, Consumo de Dados e Centro de Exportação

* **Análise de Consumo de Dados por Dispositivo:**
  - No separador **"Consumo de Dados"** da ficha de qualquer equipamento, consulte o volume de download e upload em 3 intervalos: **Últimas 24 horas**, **Últimos 7 dias** e **Últimos 30 dias**.
  - Gráficos interativos Chart.js com indicadores de download, upload e tráfego combinado.
  - Algoritmo resistente a suspensões de equipamentos e reinícios de contadores de hardware.
* **Widget "Top Bandwidth Hogs":**
  - Cartão no painel principal que evidencia os maiores consumidores de largura de banda com acesso direto aos respetivos detalhes.
* **Estatísticas e Distribuição da Rede:**
  - Distribuição de frequências Wi-Fi (2.4 GHz, 5 GHz, 6 GHz, Cabo).
  - Distribuição de carga entre os diferentes nós mesh eero.
  - Categorias de equipamentos e identificação de fabricantes de hardware (OUI).
  - Dicas visuais interativas com lista de dispositivos ao passar o rato sobre os gráficos.
  - **Registo de falhas de Internet:** A cada 30 segundos o painel abre uma ligação a três endereços públicos (1.1.1.1, 8.8.8.8, 9.9.9.9), sem usar os servidores eero. Se nenhum responder duas vezes seguidas, regista uma falha com início, fim e causa (*Fornecedor de Internet* ou *Rede doméstica*). Os problemas da rede doméstica não reduzem a disponibilidade. O registo cobre apenas o tempo em que o painel está ligado, e falhas de poucos segundos podem não ser detetadas. Altere os endereços com `OUTAGE_CHECK_TARGETS`, ou use `off` para desativar as verificações. A lista pode ser transferida em CSV ou JSON.
* **Centro de Exportação de Dados (CSV Padrão e JSON):**
  - Exportação em 1 clique de inventários de dispositivos, testes de velocidade, amostras de sinal e consumos de dados.
