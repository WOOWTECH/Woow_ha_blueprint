/**
 * WOOW Blueprint Manager - Custom Panel
 * A management panel for WOOW Home Assistant blueprints.
 * Uses vanilla Web Components for maximum compatibility with HA frontend.
 */

const CATEGORIES = {
  lighting: {
    name_zh: "\u71c8\u5149\u63a7\u5236",
    name_en: "Lighting",
    icon: "mdi:lightbulb-group",
    blueprints: ["adalight", "switch_trigger_lights", "binary_sensor_trigger_light"],
  },
  scene: {
    name_zh: "\u5834\u666f\u5faa\u74b0",
    name_en: "Scene Loop",
    icon: "mdi:palette",
    blueprints: ["scenes_loop_detail", "scenes_loop_simple", "adascene_multi", "adascene_single"],
  },
  notify: {
    name_zh: "\u901a\u77e5\u63d0\u9192",
    name_en: "Notification",
    icon: "mdi:bell-ring",
    blueprints: ["entity_state_trigger_notify", "todo_trigger_notify"],
  },
  climate: {
    name_zh: "\u74b0\u5883\u63a7\u5236",
    name_en: "Climate",
    icon: "mdi:thermostat",
    blueprints: ["greenhouse", "sync_climate", "light_sync_cover_and_fan"],
  },
  device: {
    name_zh: "\u8a2d\u5099\u63a7\u5236",
    name_en: "Device Control",
    icon: "mdi:devices",
    blueprints: [
      "switch_trigger_things",
      "binary_sensor_trigger_things",
      "calendar_trigger_things",
      "time_pattern_trigger_things_simple",
      "time_pattern_trigger_things_complex",
      "voice_trigger_things",
    ],
  },
};

const BLUEPRINT_META = {
  adalight: {
    name_zh: "\u81ea\u9069\u61c9\u71c8\u5149",
    name_en: "Adaptive Lighting",
    desc_zh: "\u6839\u64da\u4e00\u5929\u4e2d 6 \u500b\u6642\u6bb5\u81ea\u52d5\u8abf\u6574\u71c8\u5149\u4eae\u5ea6\u8207\u8272\u6eab",
    desc_en: "Auto-adjust brightness and color temperature across 6 daily time periods",
  },
  switch_trigger_lights: {
    name_zh: "\u958b\u95dc\u89f8\u767c\u71c8\u5149",
    name_en: "Switch Trigger Lights",
    desc_zh: "\u591a\u5207\u958b\u95dc\u63a7\u5236\u71c8\u5149\u5be6\u9ad4\uff0c\u652f\u63f4\u540c\u6b65\u5207\u63db",
    desc_en: "Multi-switch controls light entities with synchronized toggle",
  },
  binary_sensor_trigger_light: {
    name_zh: "\u611f\u6e2c\u5668\u89f8\u767c\u71c8\u5149",
    name_en: "Binary Sensor Trigger Light",
    desc_zh: "\u4e8c\u5143\u611f\u6e2c\u5668\u89f8\u767c\u71c8\u5149\u81ea\u52d5\u958b\u95dc",
    desc_en: "Binary sensor triggers automatic light on/off",
  },
  scenes_loop_detail: {
    name_zh: "\u5834\u666f\u5faa\u74b0\uff08\u9032\u968e\uff09",
    name_en: "Scene Loop (Detail)",
    desc_zh: "\u9032\u968e\u5834\u666f\u5faa\u74b0\u64ad\u653e\uff0c\u652f\u63f4\u81ea\u8a02\u6642\u9593\u8207\u8f49\u5834",
    desc_en: "Advanced scene loop with custom timing and transitions",
  },
  scenes_loop_simple: {
    name_zh: "\u5834\u666f\u5faa\u74b0\uff08\u7c21\u6613\uff09",
    name_en: "Scene Loop (Simple)",
    desc_zh: "\u7c21\u6613\u5834\u666f\u5faa\u74b0\u64ad\u653e",
    desc_en: "Simple scene loop playback",
  },
  adascene_multi: {
    name_zh: "\u81ea\u9069\u61c9\u5834\u666f\uff08\u591a\u5834\u666f\uff09",
    name_en: "Adaptive Scene (Multi)",
    desc_zh: "\u6839\u64da\u6642\u6bb5\u81ea\u52d5\u5207\u63db\u591a\u500b\u5834\u666f",
    desc_en: "Auto-switch multiple scenes based on time period",
  },
  adascene_single: {
    name_zh: "\u81ea\u9069\u61c9\u5834\u666f\uff08\u55ae\u5834\u666f\uff09",
    name_en: "Adaptive Scene (Single)",
    desc_zh: "\u6839\u64da\u6642\u6bb5\u81ea\u52d5\u5957\u7528\u55ae\u4e00\u5834\u666f",
    desc_en: "Auto-apply single scene based on time period",
  },
  entity_state_trigger_notify: {
    name_zh: "\u5be6\u9ad4\u72c0\u614b\u89f8\u767c\u901a\u77e5",
    name_en: "Entity State Trigger Notify",
    desc_zh: "\u5be6\u9ad4\u72c0\u614b\u8b8a\u5316\u6642\u767c\u9001\u901a\u77e5",
    desc_en: "Send notification when entity state changes",
  },
  todo_trigger_notify: {
    name_zh: "\u5f85\u8fa6\u4e8b\u9805\u89f8\u767c\u901a\u77e5",
    name_en: "Todo Trigger Notify",
    desc_zh: "\u5f85\u8fa6\u4e8b\u9805\u66f4\u65b0\u6642\u89f8\u767c\u901a\u77e5",
    desc_en: "Trigger notification when todo item updates",
  },
  greenhouse: {
    name_zh: "\u6eab\u5ba4\u81ea\u52d5\u63a7\u5236",
    name_en: "Greenhouse Control",
    desc_zh: "\u6eab\u5ba4\u74b0\u5883\u81ea\u52d5\u76e3\u63a7\u8207\u63a7\u5236",
    desc_en: "Automated greenhouse environment monitoring and control",
  },
  sync_climate: {
    name_zh: "\u540c\u6b65\u6eab\u63a7",
    name_en: "Sync Climate",
    desc_zh: "\u591a\u53f0\u51b7\u6c23\u540c\u6b65\u63a7\u5236\u6eab\u5ea6\u8207\u6a21\u5f0f",
    desc_en: "Synchronize temperature and mode across multiple climate devices",
  },
  light_sync_cover_and_fan: {
    name_zh: "\u71c8\u5149\u540c\u6b65\u7a97\u7c3e\u98ce\u6247",
    name_en: "Light Sync Cover & Fan",
    desc_zh: "\u71c8\u5149\u72c0\u614b\u540c\u6b65\u63a7\u5236\u7a97\u7c3e\u8207\u98a8\u6247",
    desc_en: "Sync cover and fan control based on light state",
  },
  switch_trigger_things: {
    name_zh: "\u958b\u95dc\u89f8\u767c\u52d5\u4f5c",
    name_en: "Switch Trigger Things",
    desc_zh: "\u591a\u5207\u958b\u95dc\u89f8\u767c\u5404\u7a2e\u5be6\u9ad4\u52d5\u4f5c",
    desc_en: "Multi-switch triggers various entity actions",
  },
  binary_sensor_trigger_things: {
    name_zh: "\u611f\u6e2c\u5668\u89f8\u767c\u52d5\u4f5c",
    name_en: "Binary Sensor Trigger Things",
    desc_zh: "\u4e8c\u5143\u611f\u6e2c\u5668\u89f8\u767c\u5404\u7a2e\u5be6\u9ad4\u52d5\u4f5c",
    desc_en: "Binary sensor triggers various entity actions",
  },
  calendar_trigger_things: {
    name_zh: "\u884c\u4e8b\u66c6\u89f8\u767c\u52d5\u4f5c",
    name_en: "Calendar Trigger Things",
    desc_zh: "\u884c\u4e8b\u66c6\u4e8b\u4ef6\u89f8\u767c\u5404\u7a2e\u5be6\u9ad4\u52d5\u4f5c",
    desc_en: "Calendar events trigger various entity actions",
  },
  time_pattern_trigger_things_simple: {
    name_zh: "\u6642\u9593\u6a21\u5f0f\u89f8\u767c\u52d5\u4f5c\uff08\u7c21\u6613\uff09",
    name_en: "Time Pattern Trigger (Simple)",
    desc_zh: "\u4f9d\u7167\u8a2d\u5b9a\u7684\u6642\u9593\u6a21\u5f0f\u89f8\u767c\u6307\u5b9a\u52d5\u4f5c",
    desc_en: "Trigger actions based on time patterns",
  },
  time_pattern_trigger_things_complex: {
    name_zh: "\u6642\u9593\u6a21\u5f0f\u89f8\u767c\u52d5\u4f5c\uff08\u9032\u968e\uff09",
    name_en: "Time Pattern Trigger (Complex)",
    desc_zh: "\u9032\u968e\u6642\u9593\u6a21\u5f0f\u89f8\u767c\uff0c\u652f\u63f4\u591a\u6642\u6bb5\u8207\u689d\u4ef6",
    desc_en: "Advanced time pattern trigger with multiple periods and conditions",
  },
  voice_trigger_things: {
    name_zh: "\u8a9e\u97f3\u89f8\u767c\u52d5\u4f5c",
    name_en: "Voice Trigger Things",
    desc_zh: "\u8a9e\u97f3\u52a9\u624b\u89f8\u767c\u5404\u7a2e\u5be6\u9ad4\u52d5\u4f5c",
    desc_en: "Voice assistant triggers various entity actions",
  },
};

const UI_STRINGS = {
  zh: {
    title: "WOOW \u85cd\u5716\u7ba1\u7406\u5668",
    deployed: "\u5df2\u90e8\u7f72",
    automations: "\u5df2\u5efa\u7acb\u7684\u81ea\u52d5\u5316",
    no_automations: "\u5c1a\u7121\u81ea\u52d5\u5316",
    enabled: "\u555f\u7528\u4e2d",
    disabled: "\u5df2\u505c\u7528",
    edit: "\u7de8\u8f2f",
  },
  en: {
    title: "WOOW Blueprint Manager",
    deployed: "Deployed",
    automations: "Automations",
    no_automations: "No automations yet",
    enabled: "Enabled",
    disabled: "Disabled",
    edit: "Edit",
  },
};

class WoowBlueprintPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._activeTab = "lighting";
    this._automations = [];
    this._hass = null;
  }

  set hass(hass) {
    const oldHass = this._hass;
    this._hass = hass;
    if (!oldHass || oldHass.language !== hass.language) {
      this._updateSidebarTitle();
      this._render();
    }
    if (!oldHass || oldHass.states !== hass.states) {
      this._loadAutomations();
    }
  }

  get hass() {
    return this._hass;
  }

  set panel(panel) {
    this._panel = panel;
  }

  set narrow(narrow) {
    this._narrow = narrow;
  }

  get _lang() {
    if (!this._hass) return "en";
    const lang = this._hass.language || "en";
    return lang.startsWith("zh") ? "zh" : "en";
  }

  get _ui() {
    return UI_STRINGS[this._lang] || UI_STRINGS.en;
  }

  _getName(meta) {
    return this._lang === "zh" ? meta.name_zh : meta.name_en;
  }

  _getDesc(meta) {
    return this._lang === "zh" ? meta.desc_zh : meta.desc_en;
  }

  _updateSidebarTitle() {
    if (!this._hass) return;
    const title =
      this._lang === "zh" ? "WOOW 藍圖管理器" : "WOOW Blueprint Manager";
    // Update the panel title in hass.panels so sidebar reflects correct language
    try {
      const panelKey = "woow-blueprints";
      if (this._hass.panels && this._hass.panels[panelKey]) {
        this._hass.panels[panelKey].title = title;
      }
      // Also update sidebar DOM directly for immediate effect
      const ha = document.querySelector("home-assistant");
      if (ha && ha.shadowRoot) {
        const haPanel =
          ha.shadowRoot.querySelector("home-assistant-main") ||
          ha.shadowRoot.querySelector("ha-panel-custom");
        if (haPanel && haPanel.shadowRoot) {
          const sidebar = haPanel.shadowRoot.querySelector("ha-sidebar");
          if (sidebar && sidebar.shadowRoot) {
            const items = sidebar.shadowRoot.querySelectorAll("a.sidebar-item");
            for (const item of items) {
              const span = item.querySelector(".item-text");
              if (
                span &&
                (span.textContent.includes("WOOW") ||
                  span.textContent.includes("藍圖"))
              ) {
                span.textContent = title;
                break;
              }
            }
          }
        }
      }
    } catch (e) {
      // Sidebar update is best-effort, panel content title always works
    }
  }

  connectedCallback() {
    this._render();
  }

  async _loadAutomations() {
    if (!this._hass) return;
    const states = Object.values(this._hass.states).filter(
      (s) => s.entity_id.startsWith("automation.") && s.attributes.id
    );
    const automations = [];
    for (const state of states) {
      try {
        // Try REST API first (works for both YAML and UI-based automations)
        const autoId = state.attributes.id;
        const resp = await this._hass.callApi(
          "GET",
          `config/automation/config/${autoId}`
        );
        if (
          resp &&
          resp.use_blueprint &&
          resp.use_blueprint.path &&
          resp.use_blueprint.path.includes("woowtech/")
        ) {
          automations.push({
            entity_id: state.entity_id,
            name: state.attributes.friendly_name || state.entity_id,
            state: state.state,
            blueprint_path: resp.use_blueprint.path,
            automation_id: autoId,
          });
        }
      } catch (e) {
        // Fallback: try WS API
        try {
          const config = await this._hass.callWS({
            type: "automation/config",
            entity_id: state.entity_id,
          });
          if (
            config &&
            config.use_blueprint &&
            config.use_blueprint.path &&
            config.use_blueprint.path.includes("woowtech/")
          ) {
            automations.push({
              entity_id: state.entity_id,
              name: state.attributes.friendly_name || state.entity_id,
              state: state.state,
              blueprint_path: config.use_blueprint.path,
              automation_id: state.attributes.id,
            });
          }
        } catch (e2) {
          // Skip automations we can't read config for
        }
      }
    }
    this._automations = automations;
    this._render();
  }

  _getBlueprintKey(path) {
    const parts = path.split("/");
    const filename = parts[parts.length - 1];
    return filename.replace(".yaml", "");
  }

  _getAutomationsForBlueprint(blueprintKey) {
    return this._automations.filter(
      (a) => this._getBlueprintKey(a.blueprint_path) === blueprintKey
    );
  }

  async _toggleAutomation(entityId) {
    await this._hass.callService("automation", "toggle", {
      entity_id: entityId,
    });
  }

  _navigateToEdit(automationId) {
    history.pushState(null, "", `/config/automation/edit/${automationId}`);
    const event = new Event("location-changed", { bubbles: true, composed: true });
    event.detail = { replace: false };
    this.dispatchEvent(event);
  }

  _handleTabChange(tabId) {
    this._activeTab = tabId;
    this._render();
  }

  _render() {
    const ui = this._ui;
    const activeCategory = CATEGORIES[this._activeTab];

    const tabsHtml = Object.entries(CATEGORIES)
      .map(
        ([key, cat]) => `
        <div class="tab ${this._activeTab === key ? "active" : ""}" data-tab="${key}">
          <ha-icon icon="${cat.icon}" style="--mdc-icon-size: 18px;"></ha-icon>
          <span>${this._getName(cat)}</span>
        </div>`
      )
      .join("");

    const blueprintsHtml = activeCategory.blueprints
      .map((bpKey) => {
        const meta = BLUEPRINT_META[bpKey];
        if (!meta) return "";
        const automations = this._getAutomationsForBlueprint(bpKey);
        const automationsListHtml =
          automations.length === 0
            ? `<div class="no-automations">${ui.no_automations}</div>`
            : automations
                .map(
                  (auto) => `
              <div class="automation-item">
                <div class="automation-info">
                  <span class="automation-name">${this._escHtml(auto.name)}</span>
                  <span class="automation-state ${auto.state}">
                    ${auto.state === "on" ? ui.enabled : ui.disabled}
                  </span>
                </div>
                <div class="automation-actions">
                  <button class="action-btn toggle-btn" data-entity="${auto.entity_id}">
                    ${auto.state === "on" ? "\u23f8" : "\u25b6"}
                  </button>
                  <button class="action-btn edit-btn" data-id="${auto.automation_id}">
                    ${ui.edit} \u2197
                  </button>
                </div>
              </div>`
                )
                .join("");

        return `
          <div class="blueprint-card">
            <div class="blueprint-header">
              <span class="blueprint-name">${this._escHtml(this._getName(meta))}</span>
              <span class="blueprint-status">\u2713 ${ui.deployed}</span>
            </div>
            <div class="blueprint-desc">${this._escHtml(this._getDesc(meta))}</div>
            <div class="automations-section">
              <div class="automations-title">${ui.automations} (${automations.length})</div>
              ${automationsListHtml}
            </div>
          </div>`;
      })
      .join("");

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          padding: 16px;
        }
        .header {
          display: flex;
          align-items: center;
          padding: 0 16px 16px;
        }
        .header h1 {
          font-size: 20px;
          font-weight: 500;
          margin: 0;
          color: var(--primary-text-color);
        }
        .tabs {
          display: flex;
          border-bottom: 1px solid var(--divider-color, #e0e0e0);
          margin-bottom: 16px;
          overflow-x: auto;
          padding: 0 16px;
        }
        .tab {
          padding: 12px 20px;
          cursor: pointer;
          border-bottom: 2px solid transparent;
          color: var(--secondary-text-color, #666);
          font-size: 14px;
          font-weight: 500;
          white-space: nowrap;
          transition: color 0.2s, border-color 0.2s;
          display: flex;
          align-items: center;
          gap: 8px;
        }
        .tab:hover {
          color: var(--primary-color, #03a9f4);
        }
        .tab.active {
          color: var(--primary-color, #03a9f4);
          border-bottom-color: var(--primary-color, #03a9f4);
        }
        .content {
          padding: 0 16px;
        }
        .blueprint-card {
          background: var(--ha-card-background, var(--card-background-color, #fff));
          border-radius: 12px;
          padding: 16px;
          margin-bottom: 16px;
          box-shadow: var(--ha-card-box-shadow, 0 2px 4px rgba(0,0,0,0.1));
        }
        .blueprint-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
        }
        .blueprint-name {
          font-size: 16px;
          font-weight: 500;
          color: var(--primary-text-color, #212121);
        }
        .blueprint-status {
          font-size: 12px;
          color: var(--success-color, #4caf50);
          background: rgba(76, 175, 80, 0.1);
          padding: 4px 8px;
          border-radius: 4px;
        }
        .blueprint-desc {
          font-size: 14px;
          color: var(--secondary-text-color, #666);
          margin-bottom: 12px;
        }
        .automations-section {
          border-top: 1px solid var(--divider-color, #e0e0e0);
          padding-top: 12px;
        }
        .automations-title {
          font-size: 13px;
          font-weight: 500;
          color: var(--secondary-text-color, #666);
          margin-bottom: 8px;
        }
        .automation-item {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 8px 12px;
          background: var(--secondary-background-color, #f5f5f5);
          border-radius: 8px;
          margin-bottom: 6px;
        }
        .automation-info {
          display: flex;
          align-items: center;
          gap: 8px;
          flex: 1;
          min-width: 0;
        }
        .automation-name {
          font-size: 14px;
          color: var(--primary-text-color, #212121);
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .automation-state {
          font-size: 12px;
          padding: 2px 6px;
          border-radius: 4px;
        }
        .automation-state.on {
          color: var(--success-color, #4caf50);
          background: rgba(76, 175, 80, 0.1);
        }
        .automation-state.off {
          color: var(--error-color, #f44336);
          background: rgba(244, 67, 54, 0.1);
        }
        .automation-actions {
          display: flex;
          align-items: center;
          gap: 8px;
        }
        .action-btn {
          cursor: pointer;
          background: none;
          border: none;
          color: var(--primary-color, #03a9f4);
          font-size: 13px;
          padding: 4px 8px;
          border-radius: 4px;
          transition: background 0.2s;
        }
        .action-btn:hover {
          background: rgba(3, 169, 244, 0.1);
        }
        .no-automations {
          font-size: 13px;
          color: var(--secondary-text-color, #666);
          font-style: italic;
        }
      </style>
      <div class="header">
        <h1>${ui.title}</h1>
      </div>
      <div class="tabs">
        ${tabsHtml}
      </div>
      <div class="content">
        ${blueprintsHtml}
      </div>
    `;

    // Attach event listeners
    this.shadowRoot.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        this._handleTabChange(tab.dataset.tab);
      });
    });

    this.shadowRoot.querySelectorAll(".toggle-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._toggleAutomation(btn.dataset.entity);
      });
    });

    this.shadowRoot.querySelectorAll(".edit-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._navigateToEdit(btn.dataset.id);
      });
    });
  }

  _escHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }
}

customElements.define("woow-blueprint-panel", WoowBlueprintPanel);
