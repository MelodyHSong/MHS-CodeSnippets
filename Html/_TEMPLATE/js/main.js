// ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
// ☆ Author: ☆ MelodyHSong ☆
// ☆ Language: JavaScript (ES6+)
// ☆ File Name: js/main.js
// ☆ Date: 2026-11-30
// ☆
// ☆ Description: Zero-dependency mobile web app runtime providing desktop
// ☆              browser detection & warning gate, Cosmic Dark/Light theme
// ☆              toggle, mobile drawer + bottom tab navigation, accessible
// ☆              modals, toast notifications, and clipboard utilities.
// ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

(() => {
  "use strict";

  // =========================================================================
  // ☆ 1. Template Configuration
  // =========================================================================
  const APP_CONFIG = {
    enforceMobileOnly: true,      // Display warning gate on desktop browsers
    desktopMinWidth: 900,         // Width threshold (px) for desktop screens
    allowDesktopOverride: true,   // Set to false in production to strictly block desktop
    defaultTheme: "dark",         // "dark" (#0d1117 Cosmic) or "light"
    themeStorageKey: "mhs-mobile-template-theme"
  };

  // Runtime state
  const state = {
    desktopPreviewActive: false,
    drawerOpen: false,
    theme: APP_CONFIG.defaultTheme
  };

  // Theme icons (Sun shown in dark mode to switch to light; Moon shown in light mode)
  const THEME_ICONS = {
    sun: '<circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>',
    moon: '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>'
  };

  // =========================================================================
  // ☆ 2. Safe Storage Helpers
  // =========================================================================
  function safeGetStorage(key) {
    try {
      return window.localStorage.getItem(key);
    } catch {
      return null;
    }
  }

  function safeSetStorage(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch {
      // Ignore storage errors in restricted/private contexts
    }
  }

  // =========================================================================
  // ☆ 3. Desktop Browser Detection & Warning Gate
  // =========================================================================
  function detectDeviceEnvironment() {
    const ua = navigator.userAgent || "";
    const uaDataMobile = Boolean(navigator.userAgentData && navigator.userAgentData.mobile);
    const mobileUARegex = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(ua);
    const isTouchIPad = navigator.platform === "MacIntel" && (navigator.maxTouchPoints || 0) > 1;
    const isMobileUA = uaDataMobile || mobileUARegex || isTouchIPad;

    const hasCoarsePointer = window.matchMedia("(pointer: coarse)").matches;
    const hasFinePointer = window.matchMedia("(pointer: fine)").matches;
    const touchPoints = navigator.maxTouchPoints || 0;
    const width = window.innerWidth;
    const height = window.innerHeight;

    // A browser is treated as mobile when it advertises a mobile UA or uses a coarse
    // touch pointer within a mobile-sized viewport.
    const isMobile = isMobileUA || (hasCoarsePointer && width < APP_CONFIG.desktopMinWidth);
    const isDesktop = !isMobile;

    return {
      isMobile,
      isDesktop,
      width,
      height,
      touchPoints,
      pointerLabel: hasCoarsePointer ? "Touch / Coarse" : hasFinePointer ? "Mouse / Fine" : "Unknown"
    };
  }

  function updateEnvironmentDiagnostics(env) {
    const viewportText = `${env.width}×${env.height}`;
    const touchText = env.touchPoints > 0 ? `${env.touchPoints} pts` : "None";

    const diagViewport = document.getElementById("diag-viewport");
    const diagPointer = document.getElementById("diag-pointer");
    const diagTouch = document.getElementById("diag-touch");

    if (diagViewport) diagViewport.textContent = `Viewport: ${viewportText}`;
    if (diagPointer) diagPointer.textContent = `Pointer: ${env.pointerLabel}`;
    if (diagTouch) diagTouch.textContent = `Touch: ${touchText}`;

    const statViewport = document.getElementById("stat-viewport");
    const statDevice = document.getElementById("stat-device");
    const statTouch = document.getElementById("stat-touch");

    if (statViewport) statViewport.textContent = viewportText;
    if (statDevice) {
      statDevice.textContent = env.isMobile ? "Mobile" : state.desktopPreviewActive ? "Dev Frame" : "Desktop";
    }
    if (statTouch) statTouch.textContent = env.touchPoints > 0 ? "Enabled" : "Pointer";
  }

  function evaluateDesktopGate() {
    const gate = document.getElementById("desktop-gate");
    const previewBtn = document.getElementById("desktop-preview-btn");
    const devBar = document.getElementById("dev-preview-bar");
    const appShell = document.getElementById("app-shell");

    const env = detectDeviceEnvironment();
    updateEnvironmentDiagnostics(env);

    if (!gate || !appShell) return env;

    // Reset dev preview if user switches to an actual mobile viewport / emulator
    if (env.isMobile) {
      state.desktopPreviewActive = false;
    }

    if (previewBtn) {
      previewBtn.hidden = !APP_CONFIG.allowDesktopOverride;
    }

    const shouldBlock = APP_CONFIG.enforceMobileOnly && env.isDesktop && !state.desktopPreviewActive;

    gate.hidden = !shouldBlock;
    appShell.hidden = shouldBlock;
    document.body.classList.toggle("is-locked", shouldBlock || state.drawerOpen);
    document.body.classList.toggle("is-desktop-preview", env.isDesktop && state.desktopPreviewActive);

    if (devBar) {
      devBar.hidden = !(env.isDesktop && state.desktopPreviewActive);
    }

    return env;
  }

  function initDesktopGateControls() {
    const previewBtn = document.getElementById("desktop-preview-btn");
    const exitPreviewBtn = document.getElementById("dev-exit-preview-btn");
    const copyUrlBtn = document.getElementById("desktop-copy-url-btn");

    if (previewBtn) {
      previewBtn.addEventListener("click", () => {
        if (!APP_CONFIG.allowDesktopOverride) return;
        state.desktopPreviewActive = true;
        evaluateDesktopGate();
        toast("Developer mobile frame preview enabled.", { type: "warning" });
      });
    }

    if (exitPreviewBtn) {
      exitPreviewBtn.addEventListener("click", () => {
        state.desktopPreviewActive = false;
        evaluateDesktopGate();
      });
    }

    if (copyUrlBtn) {
      copyUrlBtn.addEventListener("click", async () => {
        const copied = await copyText(window.location.href);
        if (copied) {
          const original = copyUrlBtn.textContent;
          copyUrlBtn.textContent = "☆ Link Copied!";
          window.setTimeout(() => {
            copyUrlBtn.textContent = original;
          }, 2000);
        }
      });
    }

    window.addEventListener("resize", evaluateDesktopGate, { passive: true });
    evaluateDesktopGate();
  }

  // =========================================================================
  // ☆ 4. Cosmic Dark / Light Theme Switcher
  // =========================================================================
  function setTheme(themeName) {
    const normalized = themeName === "light" ? "light" : "dark";
    state.theme = normalized;

    document.documentElement.setAttribute("data-theme", normalized);
    safeSetStorage(APP_CONFIG.themeStorageKey, normalized);

    const themeMeta = document.querySelector('meta[name="theme-color"]');
    if (themeMeta) {
      themeMeta.setAttribute("content", normalized === "light" ? "#f6f8fa" : "#0d1117");
    }

    const toggleBtn = document.getElementById("theme-toggle-btn");
    const themeIcon = document.getElementById("theme-icon");
    const statTheme = document.getElementById("stat-theme");

    if (toggleBtn) {
      const isLight = normalized === "light";
      toggleBtn.setAttribute("aria-pressed", String(isLight));
      toggleBtn.setAttribute(
        "aria-label",
        isLight ? "Switch to Cosmic Dark theme" : "Switch to Light theme"
      );
    }

    if (themeIcon) {
      themeIcon.innerHTML = normalized === "light" ? THEME_ICONS.moon : THEME_ICONS.sun;
    }

    if (statTheme) {
      statTheme.textContent = normalized === "light" ? "Daylight" : "Cosmic Dark";
    }
  }

  function toggleTheme() {
    const next = state.theme === "dark" ? "light" : "dark";
    setTheme(next);
    toast(
      next === "dark" ? "Switched to Cosmic Dark theme ☆" : "Switched to Daylight theme",
      { type: "info", duration: 2200 }
    );
  }

  function initThemeToggle() {
    const saved = safeGetStorage(APP_CONFIG.themeStorageKey);
    setTheme(saved || APP_CONFIG.defaultTheme);

    const toggleBtn = document.getElementById("theme-toggle-btn");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", toggleTheme);
    }
  }

  // =========================================================================
  // ☆ 5. Mobile Navigation Drawer & Smooth Scroll Sync
  // =========================================================================
  function setActiveNav(sectionId) {
    document.querySelectorAll("[data-nav-link]").forEach((link) => {
      const isMatch = link.getAttribute("data-nav-link") === sectionId;
      link.classList.toggle("is-active", isMatch);
      if (isMatch) {
        link.setAttribute("aria-current", "page");
      } else {
        link.removeAttribute("aria-current");
      }
    });
  }

  function setDrawerOpen(open) {
    const drawer = document.getElementById("nav-drawer");
    const backdrop = document.getElementById("drawer-backdrop");
    const openBtn = document.getElementById("drawer-open-btn");
    const closeBtn = document.getElementById("drawer-close-btn");

    state.drawerOpen = Boolean(open);

    if (drawer) {
      drawer.classList.toggle("is-open", state.drawerOpen);
      drawer.setAttribute("aria-hidden", String(!state.drawerOpen));
    }
    if (backdrop) {
      backdrop.classList.toggle("is-open", state.drawerOpen);
      backdrop.setAttribute("aria-hidden", String(!state.drawerOpen));
    }
    if (openBtn) {
      openBtn.setAttribute("aria-expanded", String(state.drawerOpen));
    }

    const gate = document.getElementById("desktop-gate");
    const gateVisible = gate && !gate.hidden;
    document.body.classList.toggle("is-locked", state.drawerOpen || gateVisible);

    if (state.drawerOpen && closeBtn) {
      closeBtn.focus();
    } else if (!state.drawerOpen && openBtn) {
      openBtn.focus();
    }
  }

  function initNavigation() {
    const openBtn = document.getElementById("drawer-open-btn");
    const closeBtn = document.getElementById("drawer-close-btn");
    const backdrop = document.getElementById("drawer-backdrop");

    if (openBtn) openBtn.addEventListener("click", () => setDrawerOpen(true));
    if (closeBtn) closeBtn.addEventListener("click", () => setDrawerOpen(false));
    if (backdrop) backdrop.addEventListener("click", () => setDrawerOpen(false));

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && state.drawerOpen) {
        setDrawerOpen(false);
      }
    });

    // Smooth scroll and active tab updates on nav link clicks
    document.querySelectorAll("[data-nav-link]").forEach((link) => {
      link.addEventListener("click", (event) => {
        const targetId = link.getAttribute("data-nav-link");
        const targetEl = targetId ? document.getElementById(targetId) : null;
        if (targetEl) {
          event.preventDefault();
          setActiveNav(targetId);
          if (state.drawerOpen) setDrawerOpen(false);
          targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
    });

    // Keep bottom tab bar & drawer highlight in sync while scrolling
    const sections = document.querySelectorAll("section.app-section[id]");
    if ("IntersectionObserver" in window && sections.length > 0) {
      const observer = new IntersectionObserver(
        (entries) => {
          const visible = entries
            .filter((entry) => entry.isIntersecting)
            .sort((a, b) => b.intersectionRatio - a.intersectionRatio);

          if (visible.length > 0) {
            setActiveNav(visible[0].target.id);
          }
        },
        {
          rootMargin: "-25% 0px -55% 0px",
          threshold: [0.1, 0.4, 0.7]
        }
      );

      sections.forEach((sec) => observer.observe(sec));
    }
  }

  // =========================================================================
  // ☆ 6. Reusable UI Helpers: Toast, Modal & Copy-to-Clipboard
  // =========================================================================
  function toast(message, options = {}) {
    const { type = "info", duration = 3200 } = options;
    const region = document.getElementById("toast-region");
    if (!region) return;

    const item = document.createElement("div");
    item.className = `toast toast--${type}`;
    item.textContent = message;
    region.appendChild(item);

    window.setTimeout(() => {
      item.classList.add("is-leaving");
      window.setTimeout(() => item.remove(), 220);
    }, duration);
  }

  const modal = {
    open(id) {
      const dialog = document.getElementById(id);
      if (!dialog) return;
      if (state.drawerOpen) setDrawerOpen(false);
      if (typeof dialog.showModal === "function") {
        if (!dialog.open) dialog.showModal();
      } else {
        dialog.setAttribute("open", "");
      }
    },
    close(id) {
      const dialog = id
        ? document.getElementById(id)
        : document.querySelector("dialog[open]");
      if (!dialog) return;
      if (typeof dialog.close === "function") {
        dialog.close();
      } else {
        dialog.removeAttribute("open");
      }
    }
  };

  async function copyText(text) {
    if (!text) return false;

    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch {
      // Fall through to legacy textarea fallback
    }

    // Fallback for file:// or non-HTTPS local testing
    try {
      const textarea = document.createElement("textarea");
      textarea.value = text;
      textarea.setAttribute("readonly", "");
      textarea.style.position = "fixed";
      textarea.style.opacity = "0";
      document.body.appendChild(textarea);
      textarea.select();
      const succeeded = document.execCommand("copy");
      textarea.remove();
      return succeeded;
    } catch {
      return false;
    }
  }

  function initUIHelpers() {
    // Modal triggers
    document.querySelectorAll("[data-modal-open]").forEach((btn) => {
      btn.addEventListener("click", () => {
        modal.open(btn.getAttribute("data-modal-open"));
      });
    });

    document.querySelectorAll("[data-modal-close]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const parentDialog = btn.closest("dialog");
        modal.close(parentDialog ? parentDialog.id : undefined);
      });
    });

    // Close dialog when clicking directly on its backdrop
    document.querySelectorAll("dialog.modal").forEach((dialog) => {
      dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
          modal.close(dialog.id);
        }
      });
    });

    const modalConfirmBtn = document.getElementById("modal-confirm-btn");
    if (modalConfirmBtn) {
      modalConfirmBtn.addEventListener("click", () => {
        modal.close("demo-modal");
        toast("Modal action confirmed ☆", { type: "success" });
      });
    }

    // Toast demo buttons
    const toastDemoMessages = {
      info: "Here's an accessible Cosmic toast notification ☆",
      success: "Operation completed successfully!",
      warning: "Heads up — double check your settings.",
      danger: "Something needs your attention."
    };

    document.querySelectorAll("[data-toast-demo]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const type = btn.getAttribute("data-toast-demo") || "info";
        toast(toastDemoMessages[type] || toastDemoMessages.info, { type });
      });
    });

    // Copy-to-clipboard code block buttons
    document.querySelectorAll("[data-copy-target]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const targetId = btn.getAttribute("data-copy-target");
        const targetEl = targetId ? document.getElementById(targetId) : null;
        if (!targetEl) return;

        const copied = await copyText(targetEl.textContent || "");
        if (copied) {
          const original = btn.textContent;
          btn.textContent = "Copied!";
          btn.classList.add("is-copied");
          toast("Snippet copied to clipboard!", { type: "success", duration: 2000 });
          window.setTimeout(() => {
            btn.textContent = original;
            btn.classList.remove("is-copied");
          }, 1800);
        } else {
          toast("Unable to access clipboard in this browser.", { type: "danger" });
        }
      });
    });

    // Starter demo form submission
    const demoForm = document.getElementById("demo-form");
    if (demoForm) {
      demoForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const formData = new FormData(demoForm);
        const name = String(formData.get("project_name") || "Untitled App").trim();
        toast(`Saved starter settings for "${name}" ☆`, { type: "success" });
      });
    }
  }

  // =========================================================================
  // ☆ 7. Public Helper Namespace & Bootstrap
  // =========================================================================
  window.MHS = {
    config: APP_CONFIG,
    toast,
    modal,
    copyText,
    setTheme,
    toggleTheme,
    checkDevice: evaluateDesktopGate
  };

  document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initNavigation();
    initUIHelpers();
    initDesktopGateControls();
  });
})();
