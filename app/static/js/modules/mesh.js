/**
 * eero Custom Dashboard & Management Suite - Mesh & Network Module
 * Handles mesh node topology, reboot actions, public WAN IP resolution,
 * node placement diagnostics, and multi-network fleet management.
 */
function createMeshModule() {
  return {
network: {},
    // Public WAN IP & double-NAT detection (Issue #115)
    publicIpInfo: null,
    networkTransfer: null,
    networkThread: null,
    networkThreadFetchedAt: 0,
    networkThreadNetId: '',
    publicIpFetchedAt: 0,
    globalLedBrightness: 100,
    ledBrightnessSaving: '',
    eeros: [],

availableNetworks: [],
    activeNetworkId: '',
    isSwitchingNetwork: false,
    get noNetworksFound() {
      return Boolean(this.isAuthenticated && !this.isDemoMode && this.authChecked && Array.isArray(this.availableNetworks) && this.availableNetworks.length === 0);
    },

    // Device Data Usage Insights State (v1.5.0),

serialClaimForm: {
      serial: '',
      location: ''
    },
    assistantPrompt: '',
    assistantReply: '',
    assistantLoading: false,
    scheduleModalMode: 'create', // 'create' | 'edit'
    scheduleForm: {
      id: '',
      name: '',
      days: ['mon', 'tue', 'wed', 'thu', 'fri'],
      start_time: '21:00',
      end_time: '07:00',
      action: 'pause',
      target_type: 'category',
      target_id: 'gaming',
      is_active: true
    },

    getAmazonProductImage(item) {
      if (!item || typeof item !== 'object') return null;
      const mfg = String(item.manufacturer || '').toLowerCase();
      const model = [item.model_name, item.model, item.product_name, item.device_type]
        .map(v => String(v || '')).join(' ').toLowerCase();
      const names = [item.reported_hostname, item.hostname, item.nickname, item.custom_name, item.name]
        .map(v => String(v || '')).join(' ').toLowerCase();
      const combined = `${model} ${names}`.trim();

      const explicitAmazonKeyword = [
        'echo dot', 'echo pop', 'echo spot', 'echo show', 'echo studio',
        'echo plus', 'echo hub', 'echo sub', 'amazon echo',
        'fire tv', 'firetv', 'fire stick', 'firestick', 'fire_tv', 'firecube',
        'fire tablet', 'fire hd', 'fire max', 'kindle',
        'ring doorbell', 'ring camera', 'ring chime',
        'ring stick up', 'ring spotlight', 'ring floodlight',
        'blink camera', 'blink mini', 'blink outdoor', 'blink indoor', 'blink doorbell'
      ].some(kw => combined.includes(kw));

      const isAmazonVendor = (
        item.is_echo_node
        || item.is_proxied_node
        || mfg.includes('amazon')
        || mfg.includes('ring')
        || mfg.includes('blink')
        || explicitAmazonKeyword
      );
      if (!isAmazonVendor) return null;

      if (combined.includes('fire tv cube') || combined.includes('firecube')) return '/static/img/products/fire-tv-cube.png';
      if (combined.includes('fire tv') || combined.includes('firetv') || combined.includes('fire stick') || combined.includes('firestick') || combined.includes('fire_tv')) return '/static/img/products/fire-tv-stick.png';
      if (combined.includes('fire tablet') || combined.includes('fire hd') || combined.includes('fire max')) return '/static/img/products/fire-tablet.png';
      if (combined.includes('kindle')) return '/static/img/products/kindle.png';
      if (
        mfg.includes('ring')
        || mfg.includes('blink')
        || [
          'ring doorbell', 'ring camera', 'ring chime',
          'ring stick up', 'ring spotlight', 'ring floodlight',
          'blink camera', 'blink mini', 'blink outdoor', 'blink indoor', 'blink doorbell'
        ].some(kw => combined.includes(kw))
      ) return '/static/img/products/ring-camera.png';
      if (combined.includes('echo show') || combined.includes('echo hub')) return '/static/img/products/echo-show.png';
      if (combined.includes('echo studio') || combined.includes('echo plus') || combined.includes('echo sub')) return '/static/img/products/echo-studio.png';
      if (combined.includes('echo pop')) return '/static/img/products/echo-pop.png';
      if (combined.includes('echo spot')) return '/static/img/products/echo-spot.png';
      if (combined.includes('echo dot')) {
        if (/\b(1st|2nd|3rd|first|second|third)\s*gen(?:eration)?\b|\bgen\s*[123]\b|\bdot\s*[123]\b|\b(1ª|2ª|3ª)\s*gen\b/.test(combined)) {
          return '/static/img/products/echo-dot-gen3.png';
        }
        return '/static/img/products/echo-dot.png';
      }
      if (combined.includes('echo') || combined.includes('alexa') || item.is_echo_node) {
        return '/static/img/products/echo-4th-gen.png';
      }
      return null;
    },

    getEeroProductImage(node) {
      if (!node) return null;
      if (node.is_echo_node) {
        return this.getAmazonProductImage(node) || '/static/img/products/echo-dot.png';
      }
      const codes = {
        A01: 'eero-gen1',
        B01: 'eero-pro',
        D01: 'eero-beacon',
        J01: 'eero-gen2',
        K01: 'eero-pro-6',
        N01: 'eero-6',
        Q01: 'eero-6-extender',
        R01: 'eero-6-plus',
        S01: 'eero-pro-6e',
        T01: 'eero-poe-6',
        U01: 'eero-poe-gateway',
        V01: 'eero-max-7',
        PA1: 'eero-7',
        ME1: 'eero-pro-7',
        SN1: 'eero-outdoor-7',
        NV01: 'eero-poe-7',
        RG4: 'eero-signal-4g',
        RG5: 'eero-signal-5g',
        FH01: 'eero-telephone-adapter'
      };
      const names = {
        eeromax7: 'eero-max-7',
        eeropro7: 'eero-pro-7',
        eero7: 'eero-7',
        eerooutdoor7: 'eero-outdoor-7',
        eeropoe7: 'eero-poe-7',
        eeropoe6: 'eero-poe-6',
        eeropoegateway: 'eero-poe-gateway',
        eeropro6e: 'eero-pro-6e',
        eeropro6: 'eero-pro-6',
        'eero6+': 'eero-6-plus',
        eero6plus: 'eero-6-plus',
        'eero6+extender': 'eero-6-plus-extender',
        eero6plusextender: 'eero-6-plus-extender',
        eero6extender: 'eero-6-extender',
        eero6: 'eero-6',
        eerobeacon: 'eero-beacon',
        eeropro: 'eero-pro',
        eeropro2ndgen: 'eero-pro',
        eero1stgen: 'eero-gen1',
        eero1stgeneration: 'eero-gen1',
        eero2ndgen: 'eero-gen2',
        eero2ndgeneration: 'eero-gen2',
        eerosignal4glte: 'eero-signal-4g',
        eerosignal4g: 'eero-signal-4g',
        eerosignal5g: 'eero-signal-5g',
        eerotelephoneadapter: 'eero-telephone-adapter',
        eerofh01: 'eero-telephone-adapter'
      };

      const rawCode = String(node.model_number || node.model_code || node.hardware_model || '').replace(/[^a-zA-Z0-9]/g, '').toUpperCase();
      if (rawCode) {
        for (const [prefix, img] of Object.entries(codes)) {
          if (rawCode.startsWith(prefix) && rawCode.length >= prefix.length + (prefix.length === 4 ? 0 : 1)) {
            return `/static/img/products/${img}.png`;
          }
        }
      }

      const rawModel = String(node.model || node.model_name || node.product_name || '');
      const baseModel = rawModel.replace(/\([^)]*\)/g, '').replace(/[\s_()\-]/g, '').toLowerCase();
      if (names[baseModel]) {
        return `/static/img/products/${names[baseModel]}.png`;
      }
      const fullModel = rawModel.replace(/[\s_()\-]/g, '').toLowerCase();
      if (names[fullModel]) {
        return `/static/img/products/${names[fullModel]}.png`;
      }

      const modelAsCode = rawModel.replace(/[^a-zA-Z0-9]/g, '').toUpperCase();
      if (/^[A-Z]{1,2}[0-9][A-Z0-9]{1,6}$/.test(modelAsCode)) {
        for (const [prefix, img] of Object.entries(codes)) {
          if (modelAsCode.startsWith(prefix) && modelAsCode.length >= prefix.length + (prefix.length === 4 ? 0 : 1)) {
            return `/static/img/products/${img}.png`;
          }
        }
      }
      return null;
    },

    formatBackhaul(eero) {
      if (!eero) return '';
      if (eero.is_gateway) {
        return this.t('dashboard.backhaul_gateway');
      }
      const bh = String(eero.backhaul_type || '').trim();
      const isWired = Boolean(eero.is_wired || eero.wired || bh.toLowerCase().includes('cablato') || bh.toLowerCase().includes('ethernet') || bh.toLowerCase().includes('wired'));
      if (isWired) {
        if (/\b10\s*Gbps\b/i.test(bh) || bh.includes('10000')) return 'Ethernet (10 Gbps)';
        if (/\b2\.5\s*Gbps\b/i.test(bh) || bh.includes('2500') || bh.includes('2.5G')) return 'Ethernet (2.5 Gbps)';
        if (/\b5(?:\.0)?\s*Gbps\b/i.test(bh) || bh.includes('5000') || bh.includes('5.0G')) return 'Ethernet (5.0 Gbps)';
        if (/\b1(?:\.0)?\s*Gbps\b/i.test(bh) || bh.includes('1000') || bh.includes('1Gbps')) return 'Ethernet (1.0 Gbps)';
        if (/\b100\s*Mbps\b/i.test(bh) || bh.includes('100M')) return 'Ethernet (100 Mbps)';
        // "Ethernet (Wired)" from the API (or "Ethernet (Cablato)" in older cached data) carries no speed: localize the label.
        if (/\((?:wired|cablato)\)/i.test(bh)) return this.t('dashboard.backhaul_wired');
        if (bh.includes('(') && bh.includes(')')) return bh;
        return this.t('dashboard.backhaul_wired');
      }
      if (bh) {
        const cleanBh = bh.replace(/\s*\((?:stimata|estimated)\)/gi, '').trim();
        const isEstimated = Boolean(eero.backhaul_estimated || /\((?:stimata|estimated)\)/i.test(bh));
        if (isEstimated) {
          const estLabel = this.t('dashboard.backhaul_estimated');
          return `${cleanBh} ${estLabel}`;
        }
        return cleanBh;
      }
      const modelStr = String(eero.model || '').toLowerCase();
      const is6Eor7 = modelStr.includes('pro 6e') || modelStr.includes('max 7') || modelStr.includes('outdoor 7') || modelStr.includes('k010001') || modelStr.includes('s010001') || modelStr.includes('t010001');
      if (is6Eor7) {
        return this.t('dashboard.backhaul_wireless_6ghz');
      }
      return this.t('dashboard.backhaul_wireless');
    },

    formatNodeStatus(eero) {
      if (!eero) return '';
      const isRebooting = ['rebooting', 'yellow'].includes(eero.status) || String(eero.state || '').toUpperCase() === 'REBOOTING';
      if (isRebooting) {
        const rebootLabel = this.t('js.format_node_status.rebooting');
        const reconnLabel = this.t('js.format_node_status.reconnecting');
        return `${rebootLabel} • ${reconnLabel}`;
      }
      const isOnline = ['online', 'green'].includes(eero.status);
      const statusLabel = isOnline ? this.t('devices.status_online') : this.t('devices.status_offline');
      const healthLabel = isOnline 
        ? this.t('dashboard.status_normal')
        : (this.t('controls.mqtt_status_disconnected'));
      return `${statusLabel} • ${healthLabel}`;
    },

async openConnectedDevices(nodeId = 'all', category = 'all') {
      this.deviceSearchQuery = '';
      this.selectedBandFilter = 'all';
      this.selectedNodeFilter = nodeId || 'all';
      this.selectedCategoryFilter = category || 'all';
      this.selectedProfileFilter = 'all';
      this.selectedIpTypeFilter = 'all';
      this.showConnectedOnly = true;
      await this.setTab('devices');
    },

async fetchPublicIp() {
      // The server caches lookups for 30 minutes; re-ask every 5 (or 60s when unresolved) or when eero's WAN IP changes.
      const wanChanged = this.publicIpInfo && this.publicIpInfo.eero_wan_ip !== (this.network.public_ip || null);
      const ttlMs = (this.publicIpInfo && this.publicIpInfo.public_ip) ? 300000 : 60000;
      if (this.publicIpInfo && !wanChanged && Date.now() - this.publicIpFetchedAt < ttlMs) return;
      this.publicIpFetchedAt = Date.now();
      try {
        const res = await fetch('/api/network/public-ip');
        const json = await res.json();
        if (json.status === 'success') this.publicIpInfo = json.data;
      } catch (err) {
        console.error("Fetch public IP error:", err);
      }
    },

// =========================================================================
    // NETWORK & NODES ACTIONS
    // =========================================================================
    async rebootNetwork() {
      const confirmMsg = this.t('js.reboot_network.are_you_sure_you');
      if (!confirm(confirmMsg)) return;

      try {
        const res = await fetch('/api/network/reboot', { method: 'POST' });
        const data = await res.json();
        const title = this.t('js.reboot_network.network_reboot');
        this.showToast(title, data.message || (this.t('js.reboot_network.reboot_command_sent')), "info");
      } catch (err) {
        const title = this.t('js.reboot_network.reboot_error');
        this.showToast(title, err.message, "error");
      }
    },

    async rebootEero(eero) {
      const eid = eero.id || eero.serial;
      const confirmMsg = this.t('js.reboot_eero.reboot_node', { name: eero.name || eid });
      if (!confirm(confirmMsg)) return;

      try {
        const res = await fetch(`/api/network/eeros/${eid}/reboot`, { method: 'POST' });
        const data = await res.json();
        const title = this.t('js.reboot_eero.node_reboot');
        this.showToast(title, data.message || (this.t('js.reboot_eero.rebooting_node', { name: eero.name })), "info");
      } catch (err) {
        const title = this.t('js.reboot_network.reboot_error');
        this.showToast(title, err.message, "error");
      }
    },

    async toggleEeroLed(eero) {
      const eid = eero.id || eero.serial;
      const targetState = !eero.led_on;
      try {
        const res = await fetch(`/api/network/eeros/${eid}/led`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ led_on: targetState })
        });
        const data = await res.json();
        if (!res.ok || data.status === 'error') {
          throw new Error(data.message || data.detail || (this.t('js.toggle_eero_led.failed_to_update_led')));
        }
        eero.led_on = targetState;
        const title = this.t('js.toggle_eero_led.led_updated');
        const msg = this.t('js.toggle_eero_led.led_state', { name: eero.name, state: targetState ? this.t('common.on') : this.t('common.off') });
        this.showToast(title, msg, "success");
      } catch (err) {
        const title = this.t('js.toggle_eero_led.led_error');
        this.showToast(title, err.message, "error");
      }
    },

    // Blinks a node's light for about 15 seconds so you can tell which one it is (Issue #165)
    locatingEeros: {},
    async locateEero(eero) {
      const eid = String(eero.id || eero.serial);
      if (this.locatingEeros[eid]) return;
      this.locatingEeros = { ...this.locatingEeros, [eid]: true };
      const title = this.t('dashboard.locate_btn');
      try {
        const res = await fetch(`/api/network/eeros/${encodeURIComponent(eid)}/locate`, { method: 'POST' });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || this.t('js.toggle_eero_led.failed_to_update_led'));
        this.showToast(title, this.t('dashboard.locate_started', { name: eero.name || eid }), 'info');
        await new Promise(resolve => setTimeout(resolve, 15000));
      } catch (err) {
        this.showToast(title, err.message, 'error');
      } finally {
        const { [eid]: _done, ...rest } = this.locatingEeros;
        this.locatingEeros = rest;
      }
    },

    async toggleAllLeds(ledOn) {
      try {
        const res = await fetch('/api/network/leds', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ led_on: ledOn })
        });
        const data = await res.json();
        if (!res.ok || data.status === 'error') {
          throw new Error(data.message || data.detail || (this.t('js.toggle_all_leds.failed_to_update_all')));
        }
        this.eeros.forEach(e => e.led_on = ledOn);
        const title = this.t('js.toggle_all_leds.all_leds');
        const msg = this.t('js.toggle_all_leds.all_leds_set_to', { state: ledOn ? this.t('common.on_plural') : this.t('common.off_plural') });
        this.showToast(title, msg, "success");
      } catch (err) {
        const title = this.t('js.toggle_eero_led.led_error');
        this.showToast(title, err.message, "error");
      }
    },

    dedupeEeros(list) {
      const out = [];
      const byKey = new Map();
      for (const item of (Array.isArray(list) ? list : [])) {
        if (!item || typeof item !== 'object') continue;
        const key = String(item.id || item.serial || item.mac_address || item.name || '').trim().toLowerCase();
        if (!key) {
          out.push(item);
          continue;
        }
        if (byKey.has(key)) {
          out[byKey.get(key)] = item;
        } else {
          byKey.set(key, out.length);
          out.push(item);
        }
      }
      return out;
    },

    syncGlobalLedBrightness() {
      if (this.ledBrightnessSaving) return;
      const levels = (this.eeros || [])
        .filter(e => e && !e.is_echo_node && Number.isFinite(Number(e.led_brightness)))
        .map(e => Math.max(0, Math.min(100, Number(e.led_brightness))));
      if (levels.length > 0) {
        const avg = levels.reduce((a, b) => a + b, 0) / levels.length;
        this.globalLedBrightness = Math.round(avg);
      }
    },

    async setEeroLedBrightness(eero, rawValue) {
      const eid = eero.id || eero.serial;
      if (!eid) return;
      const level = Math.max(0, Math.min(100, parseInt(rawValue, 10) || 0));
      this.ledBrightnessSaving = String(eid);
      try {
        const res = await fetch(`/api/network/eeros/${encodeURIComponent(eid)}/led-brightness`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ brightness: level })
        });
        const data = await res.json();
        if (!res.ok || data.status === 'error') {
          throw new Error(data.detail || data.message || this.t('js.toggle_eero_led.failed_to_update_led'));
        }
        eero.led_brightness = level;
        eero.led_on = level > 0;
        this.showToast(
          this.t('js.toggle_eero_led.led_updated'),
          this.t('dashboard.led_brightness_updated', { name: eero.name, level }),
          'success'
        );
      } catch (err) {
        this.showToast(this.t('js.toggle_eero_led.led_error'), err.message, 'error');
        if (typeof this.fetchOverview === 'function') await this.fetchOverview();
      } finally {
        this.ledBrightnessSaving = '';
        this.syncGlobalLedBrightness();
      }
    },

    async setAllLedsBrightness(rawValue) {
      const level = Math.max(0, Math.min(100, parseInt(rawValue, 10) || 0));
      this.globalLedBrightness = level;
      this.ledBrightnessSaving = '__all__';
      try {
        const res = await fetch('/api/network/leds/brightness', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ brightness: level })
        });
        const data = await res.json();
        if (!res.ok || data.status === 'error') {
          throw new Error(data.detail || data.message || this.t('js.toggle_all_leds.failed_to_update_all'));
        }
        (this.eeros || []).forEach(e => {
          if (!e.is_echo_node) {
            e.led_brightness = level;
            e.led_on = level > 0;
          }
        });
        this.showToast(
          this.t('js.toggle_all_leds.all_leds'),
          this.t('dashboard.led_brightness_updated', { name: this.t('dashboard.led_brightness_all'), level }),
          'success'
        );
      } catch (err) {
        this.showToast(this.t('js.toggle_eero_led.led_error'), err.message, 'error');
        if (typeof this.fetchOverview === 'function') await this.fetchOverview();
      } finally {
        this.ledBrightnessSaving = '';
      }
    },

get latestSpeedtest() {
      if (this.lastSpeedtestResult && this.lastSpeedtestResult.download_mbps) {
        return this.lastSpeedtestResult;
      }
      if (this.speedtestHistory && this.speedtestHistory.length > 0) {
        return this.speedtestHistory[0];
      }
      if (this.network && this.network.speedtest && this.network.speedtest.download_mbps) {
        return this.network.speedtest;
      }
      return { download_mbps: 0, upload_mbps: 0, ping_ms: 0 };
    },

    get gatewayNode() {
      return (this.eeros || []).find(e => e.is_gateway) || (this.eeros || [])[0] || {};
    },

    get onlineNodeCount() {
      return (this.eeros || []).filter(e => ['online', 'green'].includes(e.status)).length;
    },

    // Dashboard card: connected clients split by Wi-Fi band / wired, plus guest and new counts.
    get connectedClientSummary() {
      const connected = (this.devices || []).filter(d => d.connected);
      const bands = [
        { key: '6', label: '6 GHz', color: 'bg-violet-500', match: d => String(d.wireless_band || '').startsWith('6') },
        { key: '5', label: '5 GHz', color: 'bg-sky-500', match: d => String(d.wireless_band || '').startsWith('5') },
        { key: '2.4', label: '2.4 GHz', color: 'bg-amber-500', match: d => String(d.wireless_band || '').startsWith('2') },
        { key: 'wired', label: this.t('devices.wired_tag'), color: 'bg-emerald-500', match: d => d.connection_type === 'wired' || d.wireless === false }
      ];
      const counted = new Set();
      const segments = bands.map(b => {
        const hits = connected.filter(d => !counted.has(d) && b.match(d));
        hits.forEach(d => counted.add(d));
        return { key: b.key, label: b.label, color: b.color, count: hits.length };
      }).filter(s => s.count > 0);
      return {
        total: connected.length,
        known: (this.devices || []).length,
        guests: connected.filter(d => d.is_guest).length,
        fresh: (this.devices || []).filter(d => d.is_new).length,
        segments
      };
    },

    // Polyline points (viewBox 100x28) for the dashboard card's download trend, oldest test first.
    get speedtestSparkline() {
      const values = (this.speedtestHistory || []).slice(0, 20).reverse().map(t => Number(t.download_mbps) || 0);
      if (values.length < 2) return '';
      const max = Math.max(...values);
      const min = Math.min(...values);
      const range = max - min || 1;
      return values.map((v, i) => {
        const x = (i / (values.length - 1)) * 100;
        const y = 26 - ((v - min) / range) * 24;
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      }).join(' ');
    },

// =========================================================================
    // MULTI-NETWORK FLEET MANAGEMENT (v1.5.0 - Issue #22)
    // =========================================================================
    async fetchNetworkThread(force = false) {
      const currentNetId = String(this.activeNetworkId || '');
      if (!force && this.networkThread && this.networkThreadNetId === currentNetId && (Date.now() - this.networkThreadFetchedAt) < 300000) {
        return;
      }
      this.networkThreadFetchedAt = Date.now();
      this.networkThreadNetId = currentNetId;
      try {
        const res = await fetch('/api/network/thread');
        const json = await res.json();
        if (json.status === 'success') this.networkThread = json;
      } catch (err) {
        console.error("Fetch network thread error:", err);
      }
    },
    async fetchNetworkTransfer() {
      try {
        const res = await fetch('/api/network/transfer');
        const json = await res.json();
        if (json.status === 'success') this.networkTransfer = json;
      } catch (err) {
        console.error("Fetch network transfer error:", err);
      }
    },

    transferShare(node) {
      const nodes = (this.networkTransfer && this.networkTransfer.local && this.networkTransfer.local.nodes) || [];
      const max = Math.max(1, ...nodes.map(n => n.download_bytes + n.upload_bytes));
      return Math.round(((node.download_bytes + node.upload_bytes) / max) * 100);
    },

    // Mesh node cards: client load and traffic helpers
    nodeClientCount(eero) {
      if (eero.connected_clients_count !== undefined) return eero.connected_clients_count;
      return (this.devices || []).filter(d => d.connected && (d.connected_eero_id === eero.id || d.connected_eero_name === eero.name)).length;
    },
    // Connected clients of a node: ring share of the whole network + one dot per client coloured by link type.
    nodeClientBreakdown(eero) {
      const mine = (this.devices || []).filter(d => d.connected
        && (d.connected_eero_id === eero.id || d.connected_eero_name === eero.name));
      const kindOf = (d) => {
        if (d.is_guest) return 'guest';
        if (d.connection_type === 'wired' || d.wireless === false) return 'wired';
        const f = String((d.interface && d.interface.frequency) || '');
        if (f.startsWith('6')) return 'wifi6';
        if (f.startsWith('5')) return 'wifi5';
        if (f.startsWith('2')) return 'wifi24';
        return 'wifi';
      };
      const order = ['wired', 'wifi6', 'wifi5', 'wifi24', 'wifi', 'guest'];
      const counts = {};
      mine.forEach(d => { const k = kindOf(d); counts[k] = (counts[k] || 0) + 1; });
      const reported = eero.connected_clients_count !== undefined ? eero.connected_clients_count : mine.length;
      const totalAll = (this.devices || []).filter(d => d.connected).length;
      const MAX_DOTS = 24;
      const dots = [];
      order.forEach(k => { for (let n = 0; n < (counts[k] || 0); n++) dots.push(k); });
      return {
        total: reported,
        share: totalAll > 0 ? Math.min(100, Math.round((reported / totalAll) * 100)) : 0,
        dots: dots.slice(0, MAX_DOTS),
        more: Math.max(0, dots.length - MAX_DOTS),
        legend: order.filter(k => counts[k]).map(k => ({ kind: k, count: counts[k] })),
      };
    },
    clientDotClass(kind) {
      return ({
        wired: 'bg-emerald-400',
        wifi6: 'bg-violet-500',
        wifi5: 'bg-sky-500',
        wifi24: 'bg-amber-400',
        wifi: 'bg-slate-400',
        guest: 'bg-transparent ring-2 ring-fuchsia-400',
      })[kind] || 'bg-slate-400';
    },
    nodeTraffic(eero) {
      const nodes = (this.networkTransfer && this.networkTransfer.local && this.networkTransfer.local.nodes) || [];
      return nodes.find(n => String(n.id) === String(eero.id)) || null;
    },
    nodeAccentClass(eero) {
      if (['online', 'green'].includes(eero.status)) return 'from-emerald-400 via-emerald-500 to-teal-400';
      if (['rebooting', 'yellow'].includes(eero.status) || String(eero.state || '').toUpperCase() === 'REBOOTING') return 'from-amber-400 to-orange-400';
      return 'from-rose-500 to-red-400';
    },

    // Per-node download/upload split of the bar, relative to the busiest node (percent of full width).
    transferSplit(node) {
      const nodes = (this.networkTransfer && this.networkTransfer.local && this.networkTransfer.local.nodes) || [];
      const max = Math.max(1, ...nodes.map(n => n.download_bytes + n.upload_bytes));
      return { down: (node.download_bytes / max) * 100, up: (node.upload_bytes / max) * 100 };
    },

    // Share of the whole network's traffic carried by this node.
    transferPercent(node) {
      const l = this.networkTransfer && this.networkTransfer.local;
      const total = l ? (l.download_bytes + l.upload_bytes) : 0;
      return total > 0 ? Math.round(((node.download_bytes + node.upload_bytes) / total) * 100) : 0;
    },

    // Share of download vs upload for the whole network.
    transferDownPercent() {
      const l = this.networkTransfer && this.networkTransfer.local;
      const total = l ? (l.download_bytes + l.upload_bytes) : 0;
      return total > 0 ? Math.round((l.download_bytes / total) * 100) : 50;
    },

    // Colour tier of a port by negotiated speed.
    portSpeedClass(port) {
      if (!port.link) return 'text-slate-400 dark:text-slate-500';
      const m = port.speed_mbps || 0;
      if (port.derated_reason) return 'text-amber-600 dark:text-amber-400';
      if (m >= 2500) return 'text-violet-600 dark:text-violet-400';
      if (m >= 1000) return 'text-emerald-600 dark:text-emerald-400';
      if (m >= 100) return 'text-amber-600 dark:text-amber-400';
      return 'text-rose-600 dark:text-rose-400';
    },

    portTileClass(port) {
      if (!port.link) return 'border-dashed border-slate-300/70 dark:border-white/10 bg-transparent opacity-70';
      if (port.derated_reason) return 'border-amber-400/50 bg-amber-500/5';
      return 'border-emerald-400/30 bg-emerald-500/[0.04]';
    },

    wiringSummary() {
      const nodes = this.eeros || [];
      let total = 0, up = 0, reduced = 0;
      for (const n of nodes) for (const p of (n.ports || [])) { total++; if (p.link) up++; if (p.link && p.derated_reason) reduced++; }
      return { nodes: nodes.length, total, up, reduced };
    },

    nodeKind(node) {
      if (node.is_gateway || node.gateway) return 'gateway';
      return (node.ports || []).some(p => p.link && p.role === 'uplink') ? 'wired' : 'wireless';
    },

    portNeighborLabel(port) {
      const nb = port.neighbor;
      if (nb && nb.name) return (nb.type === 'EERO' ? 'eero: ' : '') + nb.name + (nb.port ? ' (' + nb.port + ')' : '');
      // eero names the link only from the node side: list every node that uses this port as its uplink (#182)
      const down = (port.downstream || []).filter(d => d && d.name);
      if (down.length) return 'eero: ' + down.map(d => d.name + (d.port ? ' (' + d.port + ')' : '')).join(', ');
      const lldp = (port.lldp || []).map(l => [l.name, l.ip].filter(Boolean).join(' · ')).filter(Boolean);
      if (lldp.length) return lldp.join(', ');
      return this.t('dashboard.wiring_no_neighbor');
    },

    formatBytes(bytes, decimals = 1) {
      if (!bytes || bytes <= 0 || isNaN(bytes)) return '0 B';
      const k = 1024;
      const dm = decimals < 0 ? 0 : decimals;
      const sizes = ['B', 'KB', 'MB', 'GB', 'TB', 'PB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      const idx = Math.min(i, sizes.length - 1);
      return parseFloat((bytes / Math.pow(k, idx)).toFixed(dm)) + ' ' + sizes[idx];
    },

    formatTrafficRate(mbps) {
      if (mbps === undefined || mbps === null || isNaN(mbps)) return '';
      const num = Number(mbps);
      if (num <= 0.05) return '';
      if (num >= 100) return Math.round(num) + 'M';
      return num.toFixed(1) + 'M';
    },

    formatSpeed(mbps) {
      return this.formatTrafficRate(mbps);
    },

    async fetchAvailableNetworks() {
      try {
        const res = await fetch('/api/network/list');
        const data = await res.json();
        if (data.status === 'success') {
          this.availableNetworks = data.networks || [];
          this.activeNetworkId = data.active_network_id || (this.network ? this.network.id : '');
        }
      } catch (err) {
        console.error('Fetch available networks error:', err);
      }
    },

    async switchActiveNetwork(networkId) {
      if (!networkId || networkId === this.activeNetworkId || this.isSwitchingNetwork) return;
      this.isSwitchingNetwork = true;
      try {
        const res = await fetch('/api/network/switch', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ network_id: networkId })
        });
        const data = await res.json();
        if (data.status === 'success') {
          this.activeNetworkId = data.active_network_id;
          if (data.data) {
            this.network = data.data.network || {};
            this.eeros = this.dedupeEeros(data.data.eeros || []);
            this.syncGlobalLedBrightness();
            this.devices = data.data.devices || [];
            this.profiles = data.data.profiles || [];
            this.healthScore = data.data.health_score || 100;
            this.healthDetails = data.data.health_details || null;
            this.lastPollTime = data.data.last_poll_time;
          }
          this.publicIpInfo = null;
          this.publicIpFetchedAt = 0;
          this.networkThreadFetchedAt = 0;
          await this.fetchPublicIp();
          await this.fetchAvailableNetworks();
          await this.fetchTopHogs(this.topHogsPeriod);
          this.showToast(this.t('toasts.network_switched'), this.t('toasts.network_switched_desc', { network: networkId }), 'success');
        } else {
          this.showToast(this.t('toasts.network_switch_error'), data.detail || data.message || this.t('toasts.operation_failed'), 'error');
        }
      } catch (err) {
        console.error('Switch network error:', err);
        this.showToast(this.t('toasts.error'), String(err), 'error');
      } finally {
        this.isSwitchingNetwork = false;
      }
    }
  };
}

if (typeof window !== 'undefined') {
  window.createMeshModule = createMeshModule;
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { createMeshModule };
}
