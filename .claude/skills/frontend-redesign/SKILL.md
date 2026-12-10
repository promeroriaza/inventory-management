---
name: frontend-redesign
description: Redesign the inventory app's Vue 3 UI into a modern SaaS layout with a left vertical navigation sidebar (replacing the top nav bar), a consistent spacing scale and polished professional styling. Use when the user asks to redesign or modernize the UI, move navigation to a sidebar, add a side nav, make spacing consistent, or make the app look like a professional SaaS product.
---

# Frontend Redesign

Turns the Factory Inventory app (`client/`) into a SaaS-style interface:

- A fixed left sidebar replaces the top nav bar.
- Colors, spacing, radius, shadows and type sizes come from design tokens.
- Cards, tables, badges and states look consistent across every view.

**This is a presentation-only change.** Data, API and routing behavior must stay exactly the same.

## Before you start

Read these references when you reach the step that needs them:

- `references/design-tokens.md`: the `:root` token block and when to use each token
- `references/layout-blueprint.md`: the target shell, the `AppSidebar.vue` spec and the breakpoints
- `references/checklist.md`: the visual review and the Playwright verification

Project rules that apply, from `CLAUDE.md`:

- **Every create or significant edit of a `.vue` file goes through the `vue-expert` agent** (`.claude/agents/vue-expert.md`). Give it the relevant reference file contents and exact file paths in its prompt.
- Slate palette: `#0f172a`, `#64748b`, `#e2e8f0`. Status colors: green, blue, yellow, red. Accent: `#2563eb`.
- Charts are custom SVG and layouts use CSS Grid. Keep both.
- **No emojis in the UI.** Icons are inline SVG line icons.
- Use unique `:key`s in `v-for`, never the index.
- Add comments on non-obvious logic.

## Current layout (what you are replacing)

| Piece | Where |
|---|---|
| Top bar `header.top-nav > .nav-container`: logo (`nav.companyName`, `nav.subtitle`), `.nav-tabs` with 6 `router-link`s, `LanguageSwitcher`, `ProfileMenu` | `client/src/App.vue` template |
| `FilterBar` (4 selects backed by `useFilters`) directly under the header | `client/src/components/FilterBar.vue` |
| `main.main-content` with max-width 1600px wrapping `<router-view>` | `client/src/App.vue` |
| Global unscoped styles: `.card`, `.card-header`, `.card-title`, `.stats-grid`, `.stat-card`, `.stat-label`, `.stat-value`, `.page-header`, `.table-container`, `.badge`, `.loading`, `.error` | `client/src/App.vue` `<style>` |
| Routes `/`, `/inventory`, `/orders`, `/demand`, `/spending`, `/reports` | `client/src/main.js` |
| Nav labels from `t('nav.*')`, except **"Reports", which is hardcoded** | `client/src/locales/en.js`, `ja.js` |

Before you plan, check the current state again. The files may have changed since this skill was written.

## Workflow

### 1. Audit
- Read `App.vue`, `main.js`, `FilterBar.vue`, `ProfileMenu.vue`, `LanguageSwitcher.vue`, and skim each file in `client/src/views/`.
- Find the hardcoded values that should become tokens:
  ```bash
  grep -rnoE "#[0-9a-fA-F]{3,6}\b" client/src | sort | uniq -c | sort -rn | head -40
  grep -rnoE "(padding|margin|gap):[^;]+" client/src | head -60
  ```
- Note any dropdowns in `ProfileMenu` and `LanguageSwitcher` that open downward or to the right. Once they sit at the bottom of the sidebar they must open **upward**.

### 2. Tokens first
- Paste the `:root` block from `references/design-tokens.md` at the top of the global `<style>` in `App.vue`.
- Do not change any colors yet. The tokens map to the existing palette, so this step should leave the UI unchanged.

### 3. Layout shell (delegate to vue-expert)
- Create `client/src/components/AppSidebar.vue` exactly as `references/layout-blueprint.md` specifies:
  - the nav items array
  - inline SVG icons
  - the active state
  - collapse to an icon rail, saved in `localStorage`
  - three viewport tiers: expanded by default at 1280px and above (toggle saved), an icons-only rail at 768–1279px that expands as a temporary overlay, and an off-canvas drawer below 768px
- Rework `App.vue` into the `.app-shell` grid from the blueprint:
  - Remove `.top-nav`, `.nav-container`, `.nav-tabs` and their styles.
  - Move `LanguageSwitcher` and `ProfileMenu` into the sidebar footer.
  - Add a slim content top bar that holds the hamburger (mobile only), the page title and `FilterBar`.
- Keep everything else in `App.vue` as it is: the `ProfileDetailsModal` and `TasksModal` wiring, the task handlers, and the `useAuth`/`useI18n` usage.

### 4. Polish pass
- Rewrite the global classes listed above to use the tokens, following the guidance in `design-tokens.md`.
- Then go through the scoped `<style>` of each view and component and replace raw hex, `px` and `rem` values with tokens wherever a token exists.
- Make these consistent:
  - card padding: `--space-6`
  - grid gaps: `--space-6`
  - table cell padding: `--space-3` / `--space-4`
  - badge shape
  - `:focus-visible` rings (`--focus-ring`)
- Restyle `FilterBar` as an inline toolbar: compact selects with labels above, aligned to the top bar.
- Large view files such as `Dashboard.vue` and `Spending.vue` can go to vue-expert one at a time.

### 5. i18n
- Add every new string to **both** `en.js` and `ja.js`. Expected new keys: `nav.reports`, `nav.collapse`, `nav.expand`, `nav.openMenu`, `nav.closeMenu`.
- Replace the hardcoded "Reports" label with `t('nav.reports')`.
- Never hardcode visible text or `aria-label`s.

### 6. Verify
Follow `references/checklist.md`:

- Start the servers if they are not running: `/start`.
- Use the Playwright MCP tools against `http://localhost:3000`.
- Fix every issue you find before you report done.

## Guardrails
- Do **not** change `client/src/api.js`, the logic of the composables (`useFilters`, `useAuth`, `useI18n`), the route paths in `main.js`, anything under `server/`, or the JSON data.
- Do not add UI libraries or icon packages. Use plain CSS and inline SVG only.
- Keep the SVG charts. Only restyle their colors and spacing through the tokens.
- Do not add a route for `Backlog.vue` as part of this redesign. If the user wants that, it is a separate change.
- Keep each change reviewable: tokens, then shell, then polish, then i18n. Summarize each stage for the user.
