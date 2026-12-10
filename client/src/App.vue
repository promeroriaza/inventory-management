<template>
  <div
    class="app-shell"
    :class="[`tier-${viewportTier}`, { 'is-collapsed': viewportTier === 'desktop' && railed }]"
  >
    <AppSidebar
      :mode="viewportTier"
      :railed="railed"
      :overlay-open="overlayOpen"
      @toggle-collapse="toggleCollapse"
      @close="closeNav"
      @show-profile-details="showProfileDetails = true"
      @show-tasks="showTasks = true"
    />
    <div class="app-main">
      <header class="content-topbar">
        <button
          class="menu-button"
          type="button"
          :aria-label="t('nav.openMenu')"
          @click="mobileNavOpen = true"
        >
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M3.5 5.5h13M3.5 10h13M3.5 14.5h13" />
          </svg>
        </button>
        <h1 class="topbar-title">{{ currentPageTitle }}</h1>
        <FilterBar />
      </header>
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import AppSidebar from './components/AppSidebar.vue'
import { navItems } from './navItems'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    AppSidebar
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])
    const route = useRoute()

    // Collapsed state (desktop only) is persisted so the user's preferred sidebar width
    // survives reloads. localStorage can throw (private mode), so guard it.
    const readCollapsed = () => {
      try {
        return localStorage.getItem('sidebar-collapsed') === 'true'
      } catch {
        return false
      }
    }
    const sidebarCollapsed = ref(readCollapsed())

    // Three layout tiers, derived from two media queries:
    //   desktop >= 1280px: full sidebar or rail, user preference persisted
    //   tablet  768-1279px: always a 72px rail; expanding overlays the content
    //   phone   < 768px: off-canvas drawer opened by the hamburger
    const DESKTOP_QUERY = '(min-width: 1280px)'
    const TABLET_QUERY = '(min-width: 768px)'
    const computeTier = () => {
      if (window.matchMedia(DESKTOP_QUERY).matches) return 'desktop'
      if (window.matchMedia(TABLET_QUERY).matches) return 'tablet'
      return 'phone'
    }
    // Computed synchronously so the first paint already has the right layout
    const viewportTier = ref(computeTier())

    // Temporary tablet state: deliberately NOT persisted. The tablet rail is a
    // space-saving default for the viewport, not a user preference, and writing
    // it would overwrite the desktop choice (or make desktop open collapsed).
    const tabletExpanded = ref(false)
    const mobileNavOpen = ref(false)

    // Effective rail state: desktop follows the saved preference, tablet is a
    // rail unless temporarily expanded; the phone drawer is never a rail.
    const railed = computed(() => {
      if (viewportTier.value === 'desktop') return sidebarCollapsed.value
      if (viewportTier.value === 'tablet') return !tabletExpanded.value
      return false
    })
    // Phone drawer and tablet overlay share one "temporary nav open" concept
    const overlayOpen = computed(() =>
      viewportTier.value === 'phone' ? mobileNavOpen.value : tabletExpanded.value
    )

    const toggleCollapse = () => {
      if (viewportTier.value === 'tablet') {
        tabletExpanded.value = !tabletExpanded.value
        return
      }
      sidebarCollapsed.value = !sidebarCollapsed.value
      try {
        localStorage.setItem('sidebar-collapsed', String(sidebarCollapsed.value))
      } catch {
        // Persistence is best-effort; the toggle still works for this session
      }
    }
    const closeNav = () => {
      mobileNavOpen.value = false
      tabletExpanded.value = false
    }

    // Always closed again after navigating
    watch(() => route.path, closeNav)
    // Temporary open states only make sense inside the tier that created them;
    // reset on any tier change so no overlay/backdrop leaks into another layout.
    watch(viewportTier, closeNav)

    // Listeners are added on mount and removed on unmount so the matchMedia
    // objects don't keep a dead component alive (e.g. during HMR).
    let queries = []
    const onTierChange = () => {
      viewportTier.value = computeTier()
    }
    onMounted(() => {
      queries = [window.matchMedia(DESKTOP_QUERY), window.matchMedia(TABLET_QUERY)]
      queries.forEach(q => q.addEventListener('change', onTierChange))
      onTierChange()
    })
    onUnmounted(() => {
      queries.forEach(q => q.removeEventListener('change', onTierChange))
      queries = []
    })

    // Page title comes from the same list the sidebar renders
    const currentPageTitle = computed(() => {
      const item = navItems.find(i => i.to === route.path)
      return item ? t(item.labelKey) : ''
    })

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      viewportTier,
      railed,
      overlayOpen,
      toggleCollapse,
      closeNav,
      mobileNavOpen,
      currentPageTitle,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>


<style>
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

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  font-size: var(--font-size-sm);
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ---------- App shell ---------- */
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  background: var(--color-bg);
  transition: grid-template-columns var(--transition-fast);
}

/* Rail width: desktop when the saved preference is collapsed, and always on
   tablet. The tablet overlay is position: fixed, so it never changes this
   column and the content does not reflow when it opens. */
.app-shell.is-collapsed,
.app-shell.tier-tablet {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}

/* While the tablet overlay is open the sidebar leaves the grid flow (fixed);
   pin the content to column 2 so it doesn't auto-place into the rail column */
.app-shell.tier-tablet .app-main {
  grid-column: 2;
}

/* Phone: single column; the drawer is fixed and out of flow */
.app-shell.tier-phone {
  grid-template-columns: minmax(0, 1fr);
}

/* min-width: 0 lets this grid item shrink below its content width, so wide
   tables scroll inside .table-container instead of stretching the whole layout */
.app-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.content-topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  gap: var(--space-4);
  flex-wrap: wrap;
  min-height: var(--topbar-height);
  padding: var(--space-3) var(--space-7);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}

.topbar-title {
  font-size: var(--font-size-lg);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
  white-space: nowrap;
}

.menu-button {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-text-muted);
  cursor: pointer;
  transition: background var(--transition-fast), color var(--transition-fast);
}

.menu-button:hover {
  background: var(--color-surface-muted);
  color: var(--color-text);
}

.menu-button:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-7);
}

/* Hamburger only exists on phones, where the sidebar is an off-canvas drawer */
.app-shell.tier-phone .menu-button {
  display: inline-flex;
}

/* Tighter gutters below desktop, where the rail already takes 72px */
@media (max-width: 1279px) {
  .content-topbar {
    padding: var(--space-3) var(--space-6);
  }

  .main-content {
    padding: var(--space-6);
  }
}

@media (max-width: 639px) {
  /* Title + wrapped filters make the bar ~190px tall on phones; keeping it
     sticky would cover ~23% of the screen, so it scrolls away with the page.
     The hamburger sits at the top of the page, so it is reachable by scrolling up. */
  .content-topbar {
    position: static;
    padding: var(--space-3) var(--space-4);
    gap: var(--space-3);
  }

  .main-content {
    padding: var(--space-4);
  }
}

/* ---------- Page header ---------- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

/* ---------- Stats ---------- */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-6);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-6);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast);
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--font-size-2xl);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value {
  color: var(--color-warning);
}

.stat-card.success .stat-value {
  color: var(--color-success);
}

.stat-card.danger .stat-value {
  color: var(--color-danger);
}

.stat-card.info .stat-value {
  color: var(--color-info);
}

/* ---------- Cards ---------- */
.card {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--font-size-md);
  font-weight: 600;
  color: var(--color-text);
  letter-spacing: -0.01em;
}

/* ---------- Tables ---------- */
.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-surface-muted);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: 600;
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--color-surface-muted);
  color: var(--color-text);
  font-size: var(--font-size-sm);
}

tbody tr {
  transition: background-color var(--transition-fast);
}

tbody tr:hover {
  background: var(--color-surface-muted);
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block;
  padding: 2px var(--space-2);
  border-radius: var(--radius-full);
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
  white-space: nowrap;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  color: var(--color-success);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger);
}

.badge.info,
.badge.low {
  background: var(--color-info-soft);
  color: var(--color-info);
}

.badge.stable {
  background: var(--color-surface-muted);
  color: var(--color-text-muted);
}

/* ---------- States ---------- */
.loading {
  text-align: center;
  padding: var(--space-8);
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid rgba(220, 38, 38, 0.25);
  color: var(--color-danger);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--font-size-sm);
}
</style>
