# Layout blueprint

## Target shell

```
+--------------------+-------------------------------------------------------+
| [logo] Catalyst    |  [=] Page title        [Period][Location][Cat][Stat] |  <- .content-topbar (sticky)
|        Components  +-------------------------------------------------------+
|--------------------|                                                       |
|  [ic] Overview  <- |   <router-view />                                     |
|  [ic] Inventory    |   (views keep their own .page-header, cards, etc.)    |
|  [ic] Orders       |                                                       |
|  [ic] Finance      |                                                       |
|  [ic] Demand       |                                                       |
|  [ic] Reports      |                                                       |
|                    |                                                       |
|--------------------|                                                       |
|  [Language]        |                                                       |
|  [Avatar  Name  v] |                                                       |
|  [<< Collapse]     |                                                       |
+--------------------+-------------------------------------------------------+
   AppSidebar.vue                        .app-main
```

## App.vue template skeleton

```html
<div class="app-shell" :class="{ 'is-collapsed': sidebarCollapsed }">
  <AppSidebar
    :collapsed="sidebarCollapsed"
    :mobile-open="mobileNavOpen"
    @toggle-collapse="toggleCollapse"
    @close-mobile="mobileNavOpen = false"
    @show-profile-details="showProfileDetails = true"
    @show-tasks="showTasks = true"
  />
  <div class="app-main">
    <header class="content-topbar">
      <button class="menu-button" :aria-label="t('nav.openMenu')" @click="mobileNavOpen = true">
        <!-- inline SVG hamburger; only visible below 768px -->
      </button>
      <h1 class="topbar-title">{{ currentPageTitle }}</h1>
      <FilterBar />
    </header>
    <main class="main-content">
      <router-view />
    </main>
  </div>
  <!-- ProfileDetailsModal and TasksModal unchanged -->
</div>
```

- `currentPageTitle` is a computed property. It finds the current route in the same nav items list the sidebar uses and returns `t(labelKey)`. Export that list from one place, for example `client/src/navItems.js`, so the sidebar and the title cannot drift apart.
- `sidebarCollapsed`: a `ref` read from `localStorage.getItem('sidebar-collapsed') === 'true'` and written back on every toggle. Add a comment explaining why the state is saved.
- `mobileNavOpen`: a `ref(false)`, closed again on every route change with `watch(() => route.path, ...)`.

### Shell CSS

```css
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) 1fr;
  min-height: 100vh;
  background: var(--color-bg);
  transition: grid-template-columns var(--transition-fast);
}
.app-shell.is-collapsed { grid-template-columns: var(--sidebar-width-collapsed) 1fr; }
.app-main { min-width: 0; display: flex; flex-direction: column; } /* min-width:0 stops wide tables from stretching the grid */
.content-topbar {
  position: sticky; top: 0; z-index: 50;
  display: flex; align-items: center; gap: var(--space-4); flex-wrap: wrap;
  min-height: var(--topbar-height);
  padding: var(--space-3) var(--space-7);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}
.main-content { width: 100%; max-width: var(--content-max-width); margin: 0 auto; padding: var(--space-7); }
```

## AppSidebar.vue spec

**Props:** `collapsed: Boolean`, `mobileOpen: Boolean`
**Emits:** `toggle-collapse`, `close-mobile`, `show-profile-details`, `show-tasks` (the last two are passed through from `ProfileMenu`)

**Structure:**
```html
<aside class="sidebar" :class="{ collapsed, 'mobile-open': mobileOpen }">
  <div class="sidebar-brand">  <!-- logo mark (SVG or initials block) + nav.companyName + nav.subtitle; hide text when collapsed -->
  <nav class="sidebar-nav">
    <router-link v-for="item in navItems" :key="item.to" :to="item.to"
                 class="nav-item" :title="collapsed ? t(item.labelKey) : null">
      <span class="nav-icon" v-html="item.icon"></span>  <!-- or an inline <svg> per item via a small icon map -->
      <span class="nav-label">{{ t(item.labelKey) }}</span>
    </router-link>
  </nav>
  <div class="sidebar-footer">
    <LanguageSwitcher />
    <ProfileMenu @show-profile-details="$emit('show-profile-details')" @show-tasks="$emit('show-tasks')" />
    <button class="collapse-toggle" :aria-label="t(collapsed ? 'nav.expand' : 'nav.collapse')" @click="$emit('toggle-collapse')">
  </div>
</aside>
<div v-if="mobileOpen" class="sidebar-backdrop" @click="$emit('close-mobile')"></div>
```

**Nav items:** keep them in the same order as the routes in `main.js`.

| to | labelKey | icon |
|---|---|---|
| `/` | `nav.overview` | grid / layout |
| `/inventory` | `nav.inventory` | box / package |
| `/orders` | `nav.orders` | clipboard / list |
| `/spending` | `nav.finance` | currency / wallet |
| `/demand` | `nav.demandForecast` | trending-up line |
| `/reports` | `nav.reports` | bar chart |

Icons should be 20x20 inline SVG line icons with `stroke="currentColor"`, `stroke-width="1.75"` and `fill="none"`, so they inherit the item's text color. Do not use emojis or an icon font.

**Active state:**
- Use `router-link`'s `exact-active-class` for `/` so that Overview is not marked active on every route. Other routes can use `active-class`.
- Active items get `--color-accent-soft` as the background, `--color-accent` as the text color, and a 3px accent bar drawn with `::before` on the left edge.

**Sidebar styles:**
- `position: sticky; top: 0; height: 100vh;` in the grid column, laid out as a flex column.
- The nav area scrolls (`overflow-y: auto`) and the footer stays pinned to the bottom.
- When `collapsed`, hide `.nav-label` and the brand text, center the icons, and show the label as a `title` tooltip.
- The dropdowns in `ProfileMenu` and `LanguageSwitcher` must open **upward** (`bottom: 100%`). When the sidebar is collapsed they should open to the right. If this needs a prop or a class, add it to those components.

## Breakpoints

| Width | Behavior |
|---|---|
| >= 1280px (desktop) | Sidebar is in the grid column, expanded by default. The collapse toggle switches between 240px and the 72px rail, and the choice is saved in `localStorage`. Hamburger hidden. |
| 768–1279px (tablet) | Always shows the 72px icons-only rail in the grid column, whatever the saved preference. The toggle opens the full 240px sidebar as an **overlay** above the content (fixed position, `--shadow-md`, light backdrop), so the content does not reflow. The overlay closes on route change, backdrop click, Escape, or when the viewport leaves this tier. This expanded state is temporary and is never saved. Hamburger hidden. |
| < 768px (phone) | `.app-shell` becomes one column. The sidebar is `position: fixed`, `width: var(--sidebar-width)`, and off-canvas (`transform: translateX(-100%)`). `.mobile-open` slides it in over a semi-transparent backdrop. The hamburger shows in the top bar. The collapse toggle is hidden. |
| < 640px | `.main-content` and `.content-topbar` padding drops to `--space-4`. `FilterBar` wraps to full width below the title. |

Track the tier with a reactive `viewportTier` (`'desktop' | 'tablet' | 'phone'`) built from two `matchMedia` queries, `(min-width: 1280px)` and `(min-width: 768px)`. Add their listeners in `onMounted` and remove them in `onUnmounted`. Drive the rail styling from a class rather than from a media query only, so desktop-collapsed and tablet use the same rail CSS. Add comments that explain why the tablet overlay is not saved, why it overlays instead of reflowing, and why `min-width: 0` is set on `.app-main`.

## Accessibility
- The sidebar is an `<aside>` containing a `<nav aria-label>`. Every icon-only button has a translated `aria-label`.
- Pressing Escape closes the mobile drawer and the tablet overlay.
- Every interactive element shows `:focus-visible { box-shadow: var(--focus-ring); outline: none; }`.
- Text contrast is at least 4.5:1. `--color-text-muted` on white passes; `--color-text-subtle` should only be used for decorative text.
