# ☆ Mobile Web App Template ☆

> "Pocket-sized, cosmic-dark, zero-dependency—and politely firm with desktop browsers!"

Welcome to the **Mobile Web App Template**! This multi-file starter kit is designed for building clean, semantic, touch-first mobile web applications in the **MHS Cosmic Dark** style—no bundlers, frameworks, or build steps required.

## ☆ Features

- **Stylized Desktop Browser Warning Gate**: Automatically detects desktop browsers (combining User-Agent, pointer precision, touch capability, and viewport width) and displays a full-screen Cosmic warning explaining that the app is meant for mobile devices only.
- **Configurable Dev Preview**: Includes an optional `allowDesktopOverride` flag in `js/main.js` so you can test inside a centered mobile preview frame while developing, then set it to `false` to strictly block desktop browsers in production.
- **Cosmic Dark & Daylight Themes**: Defaults to the `#0d1117` Cosmic Dark palette with a one-tap theme switcher persisted via `localStorage` and synced to `<meta name="theme-color">`.
- **Responsive Mobile Navigation**: Sticky translucent top bar, accessible slide-over navigation drawer, fixed bottom tab bar with scroll-spy highlighting, and smooth scrolling.
- **Reusable Zero-Dependency UI Helpers (`window.MHS`)**: Accessible toast notifications, native `<dialog>` modals, and copy-to-clipboard buttons (with a `file://`-safe fallback).
- **Mobile-Ready Polish**: `viewport-fit=cover` safe-area support, 44px+ touch tap targets, 16px form inputs to prevent iOS Safari focus zoom, and `prefers-reduced-motion` support.

## ☆ Folder Structure

```text
_TEMPLATE/
├── index.html              # Semantic mobile app shell, desktop gate & starter views
├── manifest.webmanifest    # Optional PWA manifest for "Add to Home Screen"
├── README.md               # This guide
├── assets/
│   └── favicon.svg         # Scalable Cosmic Star SVG icon
├── css/
│   └── styles.css          # Cosmic Dark/Light tokens, desktop gate & mobile UI styles
└── js/
    └── main.js             # Desktop detection, theme switcher, nav & window.MHS helpers
```

## ☆ Usage

1. Copy the `_TEMPLATE` folder and rename it for your new mobile web app.
2. Open `index.html` with **VS Code Live Server** or a lightweight local server:
   ```bash
   # Using Python's built-in HTTP server
   python -m http.server 8000

   # Or using Node.js
   npx serve .
   ```
3. **Previewing on Desktop**:
   - Opening the page normally on a desktop browser displays the stylized **Mobile Devices Only** warning gate.
   - To view the mobile UI, open DevTools (`F12`) and enable **Toggle Device Toolbar** (e.g., iPhone 14 / Pixel), or click **Developer Preview (Mobile Frame)**.
4. **Locking Desktop Out for Production**:
   Edit `APP_CONFIG` at the top of `js/main.js`:
   ```javascript
   const APP_CONFIG = {
     enforceMobileOnly: true,
     desktopMinWidth: 900,
     allowDesktopOverride: false, // Hides the Developer Preview button
     defaultTheme: "dark",
     themeStorageKey: "mhs-mobile-template-theme"
   };
   ```

### Helper API Reference (`window.MHS`)

```javascript
// Display an accessible toast notification ("info" | "success" | "warning" | "danger")
MHS.toast("Saved successfully!", { type: "success", duration: 3200 });

// Open or close a <dialog> modal by element ID
MHS.modal.open("demo-modal");
MHS.modal.close("demo-modal");

// Copy text to clipboard (returns Promise<boolean>)
await MHS.copyText("Hello from MHS Mobile!");

// Programmatically toggle or set theme ("dark" | "light")
MHS.toggleTheme();
MHS.setTheme("dark");
```

## ☆ License

This project is licensed under the MIT License. You are free to use, modify, and distribute this code in your own projects— just keep the headers intact!

---

*Built for thumbs, tuned for stars— MelodyHSong*
