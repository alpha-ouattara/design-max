# Design Tokens Starter v2.0 — 3-Tiers OKLCH, Liquid Glass, M3 Springs & `design-lock.json`

Pose **toujours** les tokens et le contrat `design-lock.json` en premier. Cette architecture à **3 niveaux** (`--ref-*` → `--sys-*` → `--comp-*`) associée à `@layer` élimine les conflits de spécificité et les régressions lors des itérations.

---

## 1. Architecture CSS 2026 Complète (`tokens.css`)

Inclut :
- **5 conteneurs de surface tonale OKLCH** (inspirés Google M3 HCT) + fallbacks Hex sûrs
- **Matériau Apple Liquid Glass** (réservé à la navigation flottante) + fallback `prefers-reduced-transparency`
- **Séparation Motion M3 Expressive** (*Spatial Springs* en `linear()` vs *Effects Springs* amortis à 1.0) + fallback `prefers-reduced-motion`
- **Échelle `z-index` verrouillée** et helper de **concentricité**

```css
@layer reset, theme, base, antd, tokens, components, utilities;

@layer tokens {
  :root {
    /* =====================================================================
       TIER 1 : REFERENCE TOKENS (Valeurs perceptuelles OKLCH + Hex fallback)
       ===================================================================== */
    --ref-brand-hue: 25; /* Exemple : Terre cuite éditoriale */

    /* Surfaces neutres chaudes (Light) */
    --ref-neutral-99: #FCFBF9;
    --ref-neutral-97: #F7F4EF;
    --ref-neutral-95: #F0ECE4;
    --ref-neutral-92: #E7E1D6;
    --ref-neutral-88: #DDD5C7;

    --ref-ink-10: #181512;
    --ref-ink-35: #575049;
    --ref-ink-48: #6E665E;

    --ref-accent-45: #A63A24;
    --ref-accent-38: #8C2E1B;
    --ref-on-accent: #FFFFFF;

    /* =====================================================================
       TIER 2 : SYSTEM SEMANTIC TOKENS (Seule couche réassignée en Dark Mode)
       ===================================================================== */
    --bg-canvas: var(--ref-neutral-97);
    --surface-lowest: var(--ref-neutral-99);
    --surface-low: var(--ref-neutral-97);
    --bg-surface: #FFFFFF;
    --surface-high: var(--ref-neutral-95);
    --surface-highest: var(--ref-neutral-92);

    --text-primary: var(--ref-ink-10);
    --text-secondary: var(--ref-ink-35);
    --text-muted: var(--ref-ink-48);

    --accent-primary: var(--ref-accent-45);
    --accent-hover: var(--ref-accent-38);
    --accent-on-primary: var(--ref-on-accent);
    --accent-subtle: rgba(166, 58, 36, 0.09);

    --border-subtle: rgba(24, 21, 18, 0.09);
    --border-strong: rgba(24, 21, 18, 0.20);

    /* Apple 2026 — Liquid Glass (Navigation & contrôles flottants UNIQUEMENT) */
    --sys-glass-bg: rgba(252, 251, 249, 0.72);
    --sys-glass-border: rgba(24, 21, 18, 0.08);
    --sys-glass-specular: rgba(255, 255, 255, 0.65);
    --sys-glass-blur: 20px;

    /* Sémantique statut */
    --status-success: #1E6B47;
    --status-warning: #9A5B06;
    --status-danger: #B42318;

    /* Typographie */
    --font-display: "Instrument Serif", Georgia, serif;
    --font-body: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: "JetBrains Mono", ui-monospace, monospace;

    /* Géométrie & Rayons Concentriques */
    --radius-xs: 4px;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 20px;
    --radius-pill: 9999px;
    --container-max: 1240px;
    --gutter: clamp(1.25rem, 4vw, 3rem);

    /* Échelle Z-Index Verrouillée (Zéro z-index magique) */
    --z-base: 1;
    --z-sticky: 20;
    --z-glass-nav: 40;
    --z-drawer: 60;
    --z-modal: 80;
    --z-toast: 100;

    /* Google M3 Expressive — Physique des Ressorts Séparée */
    --sys-duration-spatial-fast: 300ms;
    --sys-duration-spatial: 420ms;
    --sys-ease-spatial-standard: cubic-bezier(0.2, 0, 0, 1);
    --sys-ease-spatial-expressive: linear(
      0, 0.03 3.6%, 0.134 8.2%, 0.283 13.5%, 0.463 19.3%,
      0.771 29.5%, 1.05 41.3%, 1.125 49%, 1.035 61%, 0.992 74%, 1 100%
    );

    /* Effects Springs : amortissement critique (damping = 1.0, ZÉRO overshoot) */
    --sys-duration-effects: 160ms;
    --sys-ease-effects: cubic-bezier(0.2, 0, 0, 1);

    /* Dérivation Densité (inspiration Ant Design Seed -> Map : sizeUnit=4, sizeStep=4) */
    --ref-size-unit: 4px;
    --sys-space-xs: calc(var(--ref-size-unit) * 2);   /* 8px */
    --sys-space-sm: calc(var(--ref-size-unit) * 3);   /* 12px */
    --sys-space-md: calc(var(--ref-size-unit) * 4);   /* 16px */
    --sys-space-lg: calc(var(--ref-size-unit) * 6);   /* 24px */
    --sys-space-xl: calc(var(--ref-size-unit) * 8);   /* 32px */
    --sys-control-height: 36px;
  }

  /* Mode Densité Compact (consoles B2B / back-offices — équivalent compactAlgorithm) */
  :root[data-density="compact"] {
    --sys-space-xs: calc(var(--ref-size-unit) * 1);   /* 4px */
    --sys-space-sm: calc(var(--ref-size-unit) * 2);   /* 8px */
    --sys-space-md: calc(var(--ref-size-unit) * 3);   /* 12px */
    --sys-space-lg: calc(var(--ref-size-unit) * 4);   /* 16px */
    --sys-space-xl: calc(var(--ref-size-unit) * 6);   /* 24px */
    --sys-control-height: 28px;
  }

  /* Amélioration progressive OKLCH perceptuelle (navigateurs modernes) */
  @supports (color: oklch(0.5 0.1 20)) {
    :root {
      --surface-lowest: oklch(0.993 0.004 var(--ref-brand-hue));
      --surface-low: oklch(0.974 0.007 var(--ref-brand-hue));
      --surface-high: oklch(0.946 0.010 var(--ref-brand-hue));
      --surface-highest: oklch(0.918 0.013 var(--ref-brand-hue));
    }
  }

  /* =====================================================================
     DARK MODE : OBSIDIAN SPATIAL (5 paliers tonals croissants)
     ===================================================================== */
  :root[data-theme="dark"] {
    --bg-canvas: #0A0B0E;
    --surface-lowest: #07080A;
    --surface-low: #0F1116;
    --bg-surface: #13161D;
    --surface-high: #1A1E27;
    --surface-highest: #222733;

    --text-primary: #F2F4F8;
    --text-secondary: #A6AEBC;
    --text-muted: #848D9E;

    --accent-primary: #34D399;
    --accent-hover: #24B882;
    --accent-on-primary: #071912;
    --accent-subtle: rgba(52, 211, 153, 0.12);

    --border-subtle: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.16);

    --sys-glass-bg: rgba(18, 21, 28, 0.66);
    --sys-glass-border: rgba(255, 255, 255, 0.10);
    --sys-glass-specular: rgba(255, 255, 255, 0.18);
  }
}

/* =========================================================================
   TIER 3 : COMPOSANTS FONDAMENTAUX & GARDE-FOUS D'ACCESSIBILITÉ 2026
   ========================================================================= */
@layer components {
  /* Barre flottante Apple Liquid Glass (Plan Fonctionnel uniquement) */
  .nav-liquid-glass {
    position: sticky;
    top: 12px;
    z-index: var(--z-glass-nav);
    background: var(--sys-glass-bg);
    backdrop-filter: blur(var(--sys-glass-blur)) saturate(180%);
    -webkit-backdrop-filter: blur(var(--sys-glass-blur)) saturate(180%);
    border: 1px solid var(--sys-glass-border);
    box-shadow:
      inset 0 1px 0 0 var(--sys-glass-specular),
      0 10px 30px -10px rgba(0, 0, 0, 0.12);
    border-radius: var(--radius-pill);
  }

  /* Carte Concentrique & Squircle (Plan Contenu — opaque/tonale) */
  .card-concentric {
    --comp-card-radius: var(--radius-lg);
    --comp-card-pad: 12px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--comp-card-radius);
    corner-shape: squircle;
    padding: var(--comp-card-pad);
    transition:
      transform var(--sys-duration-spatial-fast) var(--sys-ease-spatial-standard),
      background-color var(--sys-duration-effects) var(--sys-ease-effects),
      border-color var(--sys-duration-effects) var(--sys-ease-effects);
  }

  .card-concentric__inner {
    border-radius: max(0px, calc(var(--comp-card-radius) - var(--comp-card-pad)));
    corner-shape: squircle;
  }
}

/* Fallbacks Système Obligatoires (Zéro-Régression Accessibilité) */
@media (prefers-reduced-transparency: reduce) {
  .nav-liquid-glass {
    background: var(--surface-high);
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## 2. Template `design-lock.json` v2.0 (Contrat Anti-Régression & PPTX)

À placer à la racine du projet et à valider avec `audit_tokens.py` et `check_regression.py` :

```json
{
  "schema_version": "2.0",
  "project": "Executive Clarity — Deck & App",
  "archetype": "Executive Clarity",
  "paradigm_2026": "apple-optical",
  "colors": {
    "bg_canvas": "#FAFBFC",
    "surface_lowest": "#FFFFFF",
    "surface_low": "#F8FAFC",
    "bg_surface": "#FFFFFF",
    "surface_high": "#F1F5F9",
    "surface_highest": "#E2E8F0",
    "bg_dark": "#0F223D",
    "text_primary": "#111827",
    "text_secondary": "#4B5563",
    "text_muted": "#64748B",
    "text_on_dark": "#F8FAFC",
    "accent_primary": "#0D7A72",
    "accent_on_primary": "#FFFFFF",
    "border_subtle": "#E2E8F0",
    "status_success": "#166534",
    "status_warning": "#A16207",
    "status_danger": "#B91C1C"
  },
  "typography": {
    "display": "Georgia",
    "body": "Segoe UI",
    "mono": "Consolas",
    "scale_px": {
      "display": 56,
      "h1": 36,
      "h2": 24,
      "body": 16,
      "small": 13
    }
  },
  "geometry": {
    "spacing_base_px": 4,
    "radii_px": [0, 6, 12, 20, 9999],
    "corner_shape": "squircle",
    "concentric_nesting": true,
    "slide_margin_in": 0.7,
    "max_glass_layers_per_view": 1
  },
  "motion": {
    "scheme": "standard",
    "forbid_transition_all": true,
    "require_reduced_motion": true,
    "require_reduced_transparency": true
  }
}
```
