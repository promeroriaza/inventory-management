# Design tokens

Paste this block at the top of the global (unscoped) `<style>` in `client/src/App.vue`. The values keep the project's existing slate palette and `#2563eb` accent.

```css
:root {
  /* Surfaces and text (slate palette from CLAUDE.md) */
  --color-bg: #f8fafc;            /* app background behind cards */
  --color-surface: #ffffff;       /* cards, sidebar, top bar */
  --color-surface-muted: #f1f5f9; /* hover rows, table header, input bg */
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;

  /* Accent */
  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;   /* active nav item, selected states */

  /* Status (green / blue / yellow / red) */
  --color-success: #059669;  --color-success-soft: #ecfdf5;
  --color-info: #2563eb;     --color-info-soft: #eff6ff;
  --color-warning: #b45309;  --color-warning-soft: #fffbeb;
  --color-danger: #dc2626;   --color-danger-soft: #fef2f2;

  /* Spacing: 4px base */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-7: 32px;
  --space-8: 48px;

  /* Radius */
  --radius-sm: 6px;   /* inputs, badges, small buttons */
  --radius-md: 8px;   /* nav items, buttons */
  --radius-lg: 12px;  /* cards, modals */
  --radius-full: 999px;

  /* Elevation */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);

  /* Type scale */
  --font-size-xs: 0.75rem;    /* 12px: labels, table headers, badges */
  --font-size-sm: 0.875rem;   /* 14px: body, table cells, nav items */
  --font-size-md: 1rem;       /* 16px: card titles */
  --font-size-lg: 1.25rem;    /* 20px: top bar page title */
  --font-size-xl: 1.5rem;     /* 24px: page header h2 */
  --font-size-2xl: 1.875rem;  /* 30px: KPI values */

  /* Layout */
  --sidebar-width: 240px;
  --sidebar-width-collapsed: 72px;
  --topbar-height: 64px;
  --content-max-width: 1440px;

  /* Interaction */
  --focus-ring: 0 0 0 3px rgba(37, 99, 235, 0.35);
  --transition-fast: 150ms ease;
}
```

## Which token where

| Element | Tokens |
|---|---|
| Body / app background | `--color-bg` |
| Card | bg `--color-surface`, 1px `--color-border`, `--radius-lg`, `--shadow-sm`, padding `--space-6` |
| Card header | bottom margin `--space-4`, title `--font-size-md` weight 600 |
| Stats grid / any grid of cards | `gap: var(--space-6)`, bottom margin `--space-6` |
| KPI value / label | `--font-size-2xl` weight 700 / `--font-size-xs` uppercase, letter-spacing 0.05em, `--color-text-muted` |
| Page header | h2 `--font-size-xl` weight 700, p `--font-size-sm` muted, bottom margin `--space-6` |
| Table | header bg `--color-surface-muted`, `--font-size-xs` uppercase muted; cells padding `--space-3` `--space-4`, `--font-size-sm`; row hover `--color-surface-muted` |
| Badge | `--radius-full`, padding `2px var(--space-2)`, `--font-size-xs` weight 600, status `*-soft` bg + status text color |
| Inputs / selects | height 36px, `--radius-sm`, 1px `--color-border`, focus `--focus-ring` |
| Sidebar | bg `--color-surface`, right border `--color-border`, item padding `--space-2` `--space-3`, item gap `--space-1`, `--radius-md` |
| Nav item active | bg `--color-accent-soft`, text `--color-accent`, 3px left bar `--color-accent` |
| Main content | padding `--space-7` (desktop) / `--space-4` (below 640px), max-width `--content-max-width` |
| Modals | `--radius-lg`, `--shadow-md` |

## Rules
- Use a token for any color, spacing, radius or shadow value that has one. Only use a raw value when no token fits, for example a one-off chart dimension.
- Chart series colors can stay as they are, but gridlines and axis text should use `--color-border` and `--color-text-muted`.
- Do not add tokens one at a time in components. If a new token is needed, add it to this `:root` block.
