/**
 * eero Custom Dashboard & Management Suite - Command Palette Module
 * Ctrl+K / Cmd+K: search devices, nodes, profiles, pages and settings, and run quick actions (Issue #164).
 */
function createPaletteModule() {
  const PER_GROUP = 6;
  const QUICK_PAUSE = 3;
  // Cards of the Controls page, found by their title so the markup needs no extra ids.
  const SETTINGS_CARDS = [
    ['controls.net_settings_title'],
    ['controls.hub_title'],
    ['controls.guest_title', 'view_guest_wifi'],
    ['controls.dns_title', 'view_dns_sync'],
    ['controls.notifications_title'],
    ['controls.digest_title'],
    ['controls.mqtt_title'],
    ['controls.session_title'],
    ['schedules.title'],
    ['controls.ipv6_fw_title'],
    ['controls.mesh_tools_title'],
    ['logs.viewer_title', 'view_logs']
  ];
  const fold = (text) => String(text || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  return {
    showCommandPalette: false,
    paletteQuery: '',
    paletteIndex: 0,
    paletteReturnFocus: null,

    paletteShortcut() {
      return typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform || '') ? '⌘K' : 'Ctrl+K';
    },

    togglePalette() {
      if (this.showCommandPalette) this.closePalette();
      else this.openPalette();
    },

    openPalette() {
      if (!this.currentUser) {
        this.openLocalLoginModal();
        return;
      }
      this.paletteReturnFocus = document.activeElement;
      this.paletteQuery = '';
      this.paletteIndex = 0;
      this.showMobileMenu = false;
      this.showCommandPalette = true;
      this.$nextTick(() => document.getElementById('palette-input')?.focus());
    },

    closePalette() {
      this.showCommandPalette = false;
      if (this.paletteReturnFocus && this.paletteReturnFocus.focus) this.paletteReturnFocus.focus();
      this.paletteReturnFocus = null;
    },

    // Every word must be found somewhere in the item's text; names that start with the query come first.
    paletteMatches(items, query, limit) {
      const words = fold(query).split(/\s+/).filter(Boolean);
      const whole = words.join(' ');
      return items
        .filter(item => { const text = fold(`${item.label} ${item.search || ''}`); return words.every(w => text.includes(w)); })
        .map((item, pos) => ({ item, pos, rank: fold(item.label).startsWith(whole) ? 0 : (fold(item.label).includes(whole) ? 1 : 2) }))
        .sort((a, b) => a.rank - b.rank || a.pos - b.pos)
        .slice(0, limit)
        .map(({ item }) => item);
    },

    palettePages() {
      const page = (tab, label) => ({ id: 'page-' + tab, label: this.t(label), run: () => this.setTab(tab) });
      const pages = [
        page('overview', 'nav.dashboard'),
        page('devices', 'nav.devices'),
        page('speedtest', 'nav.speedtest_only'),
        page('guests', 'nav.guests'),
        page('quality-analytics', 'nav.quality_analytics')
      ];
      if (this.can('view_profiles')) pages.splice(2, 0, page('profiles', 'nav.profiles'));
      this.settingsNavItems().filter(item => item.show).forEach(item => pages.push(page(item.tab, item.label)));
      pages.push(page('news', 'nav.eero_news'), page('manual', 'nav.manual'));
      return pages;
    },

    paletteActions() {
      const actions = [];
      if (this.can('action_run_speedtest')) {
        actions.push({ id: 'act-speedtest', label: this.t('palette.run_speedtest'), run: async () => { await this.setTab('speedtest'); await this.runSpeedtest(); } });
      }
      actions.push({ id: 'act-refresh', label: this.t('header.refresh_title'), run: () => this.manualRefresh() });
      ['light', 'dark', 'system'].filter(mode => mode !== this.currentTheme).forEach(mode => {
        actions.push({ id: 'act-theme-' + mode, label: this.t('palette.use_theme', { theme: this.t('header.theme_' + mode) }), run: () => this.setTheme(mode) });
      });
      return actions;
    },

    paletteGroups() {
      if (!this.showCommandPalette) return [];
      const query = this.paletteQuery.trim();
      const group = (key, items) => ({ key, title: this.t('palette.group_' + key), items });
      const groups = [];

      if (!query) {
        groups.push(group('actions', this.paletteActions()), group('pages', this.palettePages()));
      } else {
        const mayPause = this.can('action_pause_devices');
        const deviceName = d => d.custom_name || d.nickname || d.hostname || d.ip || d.mac || '';
        const devices = this.paletteMatches((this.devices || []).map(d => ({
          id: 'dev-' + (d.mac || d.id), label: deviceName(d), hint: d.ip || d.mac || '', ref: d,
          search: [d.hostname, d.nickname, d.ip, d.mac, d.manufacturer, d.custom_notes].filter(Boolean).join(' '),
          run: () => this.openDeviceModal(d)
        })), query, PER_GROUP);
        const profiles = this.can('view_profiles') ? this.paletteMatches((this.profiles || []).map(p => ({
          id: 'prof-' + p.id, label: p.name || '', ref: p, run: () => this.setTab('profiles')
        })), query, PER_GROUP) : [];
        const nodes = this.paletteMatches((this.eeros || []).map(e => ({
          id: 'node-' + (e.id || e.serial), label: e.name || e.location || e.model || '', hint: e.model || '', ref: e,
          search: [e.location, e.model, e.ip_address, e.serial].filter(Boolean).join(' '),
          run: () => this.paletteShowNode(e)
        })), query, PER_GROUP);

        const actions = this.paletteMatches(this.paletteActions(), query, PER_GROUP);
        if (mayPause) {
          const pauseLabel = (item) => this.t(item.ref.paused ? 'palette.resume' : 'palette.pause', { name: item.label });
          devices.filter(item => !item.ref.is_echo_node).slice(0, QUICK_PAUSE).forEach(item => actions.push({
            id: 'pause-' + item.id, label: pauseLabel(item), run: () => this.setDevicePause(item.ref, !item.ref.paused)
          }));
          profiles.slice(0, QUICK_PAUSE).forEach(item => actions.push({
            id: 'pause-' + item.id, label: pauseLabel(item), run: () => this.toggleProfilePause(item.ref)
          }));
        }
        if (this.can('action_edit_devices')) {
          nodes.filter(item => !item.ref.is_echo_node).forEach(item => actions.push({
            id: 'find-' + item.id, label: this.t('palette.find_node', { name: item.label }), run: () => this.locateEero(item.ref)
          }));
        }
        const settings = SETTINGS_CARDS.filter(([, perm]) => !perm || this.can(perm)).map(([key]) => ({
          id: 'set-' + key, label: this.t(key), run: () => this.paletteShowCard(key)
        }));
        groups.push(
          group('devices', devices),
          group('nodes', nodes),
          group('profiles', profiles),
          group('pages', this.paletteMatches(this.palettePages(), query, PER_GROUP)),
          group('settings', this.paletteMatches(settings, query, PER_GROUP)),
          group('actions', actions)
        );
      }
      // Position of each row in the whole list, for the arrow keys.
      let index = 0;
      return groups.filter(g => g.items.length).map(g => ({ ...g, items: g.items.map(item => ({ ...item, index: index++ })) }));
    },

    paletteItems() {
      return this.paletteGroups().flatMap(g => g.items);
    },

    movePalette(step) {
      const total = this.paletteItems().length;
      if (!total) return;
      this.paletteIndex = (this.paletteIndex + step + total) % total;
      this.$nextTick(() => document.getElementById('palette-option-' + this.paletteIndex)?.scrollIntoView({ block: 'nearest' }));
    },

    async runPaletteItem(item = this.paletteItems()[this.paletteIndex]) {
      if (!item) return;
      this.closePalette();
      await item.run();
    },

    async paletteShowNode(eero) {
      await this.setTab('overview');
      setTimeout(() => document.getElementById('node-card-' + (eero.id || eero.serial))?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50);
    },

    async paletteShowCard(titleKey) {
      await this.setTab('settings-controls');
      setTimeout(() => {
        const title = document.querySelector(`[x-text="t('${titleKey}')"]`);
        if (title) title.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }, 50);
    }
  };
}

if (typeof window !== 'undefined') {
  window.createPaletteModule = createPaletteModule;
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { createPaletteModule };
}
