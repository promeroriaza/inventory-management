// Single source of truth for navigation: used by AppSidebar (links) and
// App.vue (page title lookup) so the two cannot drift apart.
// Order matches the routes in main.js. Icons are 20x20 line icons that
// inherit the text color through stroke="currentColor".
const svg = (body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`

export const navItems = [
  {
    to: '/',
    labelKey: 'nav.overview',
    icon: svg('<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="11" y="3" width="6" height="6" rx="1"/><rect x="3" y="11" width="6" height="6" rx="1"/><rect x="11" y="11" width="6" height="6" rx="1"/>')
  },
  {
    to: '/inventory',
    labelKey: 'nav.inventory',
    icon: svg('<path d="M10 2.5l7 3.5v8l-7 3.5-7-3.5V6z"/><path d="M3 6l7 3.5L17 6"/><path d="M10 9.5v8"/>')
  },
  {
    to: '/orders',
    labelKey: 'nav.orders',
    icon: svg('<rect x="4" y="3" width="12" height="14" rx="2"/><path d="M7 7.5h6M7 10.5h6M7 13.5h3"/>')
  },
  {
    to: '/spending',
    labelKey: 'nav.finance',
    icon: svg('<rect x="2.5" y="5" width="15" height="10" rx="2"/><circle cx="10" cy="10" r="2.25"/><path d="M5.5 10h.01M14.5 10h.01"/>')
  },
  {
    to: '/demand',
    labelKey: 'nav.demandForecast',
    icon: svg('<path d="M2.5 14l5-5 3 3 7-7"/><path d="M12.5 5h5v5"/>')
  },
  {
    to: '/reports',
    labelKey: 'nav.reports',
    icon: svg('<path d="M3.5 17V3.5M3.5 17h13"/><rect x="6.5" y="10" width="2.5" height="4.5" rx=".5"/><rect x="10.5" y="6.5" width="2.5" height="8" rx=".5"/><rect x="14" y="11.5" width="2" height="3" rx=".5"/>')
  }
]
