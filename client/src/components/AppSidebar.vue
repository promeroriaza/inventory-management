<script setup>
import { onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'
import { navItems } from '../navItems'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'

// mode: 'desktop' | 'tablet' | 'phone' (layout tier decided by App.vue)
// railed: show the 72px icons-only rail
// overlayOpen: phone drawer is open, or tablet sidebar is expanded over the content
const props = defineProps({
  mode: { type: String, default: 'desktop', validator: (v) => ['desktop', 'tablet', 'phone'].includes(v) },
  railed: { type: Boolean, default: false },
  overlayOpen: { type: Boolean, default: false }
})

const emit = defineEmits([
  'toggle-collapse',
  'close',
  'show-profile-details',
  'show-tasks'
])

const { t } = useI18n()

// Escape closes the phone drawer / tablet overlay (only while it is open)
const onKeydown = (event) => {
  if (event.key === 'Escape' && props.overlayOpen) {
    emit('close')
  }
}

onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>

<template>
  <aside
    class="sidebar"
    :class="[`mode-${mode}`, { railed, 'overlay-open': overlayOpen }]"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
          <path d="M10 2.5l7 3.5v8l-7 3.5-7-3.5V6z" />
          <path d="M3 6l7 3.5L17 6M10 9.5v8" />
        </svg>
      </div>
      <div class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
      </div>
      <button
        class="close-button"
        type="button"
        :aria-label="t('nav.closeMenu')"
        @click="emit('close')"
      >
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
          <path d="M5 5l10 10M15 5L5 15" />
        </svg>
      </button>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.companyName')">
      <!-- exact-active-class: '/' is a prefix of every path, so only an exact match may mark Overview active -->
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :active-class="item.to === '/' ? '' : 'is-active'"
        exact-active-class="is-active"
        :title="railed ? t(item.labelKey) : null"
        @click="emit('close')"
      >
        <span class="nav-icon" v-html="item.icon"></span>
        <span class="nav-label">{{ t(item.labelKey) }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <LanguageSwitcher />
      <ProfileMenu
        @show-profile-details="emit('show-profile-details')"
        @show-tasks="emit('show-tasks')"
      />
      <button
        class="collapse-toggle"
        type="button"
        :aria-label="t(railed ? 'nav.expand' : 'nav.collapse')"
        :title="railed ? t('nav.expand') : null"
        @click="emit('toggle-collapse')"
      >
        <svg
          class="collapse-icon"
          :class="{ flipped: railed }"
          width="20"
          height="20"
          viewBox="0 0 20 20"
          fill="none"
          stroke="currentColor"
          stroke-width="1.75"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M11.5 5L6.5 10l5 5" />
          <path d="M16 5v10" />
        </svg>
        <span class="nav-label">{{ t(railed ? 'nav.expand' : 'nav.collapse') }}</span>
      </button>
    </div>
  </aside>
  <!-- Backdrop for phone drawer and tablet overlay (tablet: light, phone: dark) -->
  <div
    v-if="overlayOpen"
    class="sidebar-backdrop"
    :class="`mode-${mode}`"
    aria-hidden="true"
    @click="emit('close')"
  ></div>
</template>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  /* Sits above the sticky top bar (z 50) so footer dropdowns are never covered by it */
  z-index: 60;
  min-width: 0;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: var(--topbar-height);
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.brand-mark {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  background: var(--color-accent);
  color: var(--color-surface);
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.brand-name,
.brand-subtitle {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.brand-name {
  font-size: var(--font-size-sm);
  font-weight: 700;
  color: var(--color-text);
}

.brand-subtitle {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

.close-button {
  display: none;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-4) var(--space-3);
}

.nav-item,
.collapse-toggle {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  padding: var(--space-2) var(--space-3);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-muted);
  font-family: inherit;
  font-size: var(--font-size-sm);
  font-weight: 500;
  text-decoration: none;
  text-align: left;
  cursor: pointer;
  transition: background var(--transition-fast), color var(--transition-fast);
}

.nav-item:hover,
.collapse-toggle:hover {
  background: var(--color-surface-muted);
  color: var(--color-text);
}

.nav-item:focus-visible,
.collapse-toggle:focus-visible,
.close-button:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.nav-item.is-active {
  background: var(--color-accent-soft);
  color: var(--color-accent);
}

/* 3px accent bar on the left edge of the active item */
.nav-item.is-active::before {
  content: '';
  position: absolute;
  left: 0;
  top: var(--space-2);
  bottom: var(--space-2);
  width: 3px;
  border-radius: var(--radius-full);
  background: var(--color-accent);
}

.nav-icon {
  display: inline-flex;
  flex-shrink: 0;
}

.nav-label {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--color-border);
}

.collapse-icon {
  flex-shrink: 0;
  transition: transform var(--transition-fast);
}

.collapse-icon.flipped {
  transform: rotate(180deg);
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.4);
  /* Above the sticky top bar (50) and the in-grid sidebar (60), below the overlay sidebar (200) */
  z-index: 150;
}

/* Tablet: the content stays visible and readable behind the overlay */
.sidebar-backdrop.mode-tablet {
  background: rgba(15, 23, 42, 0.08);
}

/* Desktop has no temporary open state; never show a backdrop there */
.sidebar-backdrop.mode-desktop {
  display: none;
}

/*
 * Collapsed icon rail. Driven by the .railed class (not a media query) because
 * it applies in two tiers: desktop with the saved collapsed preference, and
 * tablet by default. The phone drawer is never railed (App.vue passes false).
 */
.sidebar.railed :deep(.chevron) {
  display: none;
}

/* Visually hidden instead of display:none so the text stays in the
   accessibility tree and keeps naming its button/link in the icon rail */
.sidebar.railed .brand-text,
.sidebar.railed .nav-label,
.sidebar.railed :deep(.language-label),
.sidebar.railed :deep(.profile-name) {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: -1px;
  padding: 0;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
  border: 0;
}

.sidebar.railed .sidebar-brand {
  justify-content: center;
  padding-left: 0;
  padding-right: 0;
}

.sidebar.railed .nav-item,
.sidebar.railed .collapse-toggle,
.sidebar.railed :deep(.language-button),
.sidebar.railed :deep(.profile-button) {
  justify-content: center;
  padding-left: 0;
  padding-right: 0;
}

/* Dropdowns open to the right of the narrow rail, aligned to the bottom of their trigger */
.sidebar.railed :deep(.dropdown-menu) {
  bottom: 0;
  left: calc(100% + var(--space-2));
}

/*
 * Tablet overlay: the expanded sidebar floats over the content instead of
 * widening the grid column, so the page doesn't reflow (and charts/tables
 * don't resize) for what is a momentary peek at the labels.
 */
.sidebar.mode-tablet.overlay-open {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  z-index: 200;
  box-shadow: var(--shadow-md);
}

/* Phone: off-canvas drawer */
.sidebar.mode-phone {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  transform: translateX(-100%);
  transition: transform var(--transition-fast);
  z-index: 200;
  box-shadow: var(--shadow-md);
}

.sidebar.mode-phone.overlay-open {
  transform: translateX(0);
}

.sidebar.mode-phone .collapse-toggle {
  display: none;
}

.sidebar.mode-phone .close-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-muted);
  cursor: pointer;
}

.sidebar.mode-phone .close-button:hover {
  background: var(--color-surface-muted);
  color: var(--color-text);
}
</style>
