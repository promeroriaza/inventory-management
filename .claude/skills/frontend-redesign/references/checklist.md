# Redesign checklist

Go through every item before reporting the redesign as done. Report anything you could not check.

## Visual review
- [ ] There is no top nav bar left. The sidebar is on the left and the content top bar shows the page title and filters.
- [ ] Spacing follows the token scale. Card padding, grid gaps and section margins are the same on every view.
- [ ] Every card uses the same radius, border and shadow. No view has its own card style left over.
- [ ] Table headers, row heights, hover color and badges look the same in Inventory, Orders, Spending and the Dashboard.
- [ ] The active nav item is clear, and Overview is not also highlighted on other routes.
- [ ] Hover, active and `:focus-visible` states exist on nav items, buttons, selects and table rows.
- [ ] In the collapsed sidebar the icons are centered, the tooltips show labels, and no text is clipped.
- [ ] In Japanese (`ja`), long labels fit or truncate with an ellipsis. The sidebar does not widen and nothing overlaps.
- [ ] The `ProfileMenu` and `LanguageSwitcher` dropdowns open fully on screen, in both expanded and collapsed mode.
- [ ] The modals (profile details, tasks) still open and sit above the sidebar.
- [ ] There are no emojis anywhere in the UI.
- [ ] No hardcoded visible text. Every new label exists in both `en.js` and `ja.js`.

## Code review
- [ ] `git diff --stat` shows changes only under `client/src/` (App.vue, components, views, locales, and any new nav items file).
- [ ] `api.js`, the composables' logic, the route paths, `server/` and the data are unchanged.
- [ ] The nav `v-for` uses `:key="item.to"`.
- [ ] Non-obvious logic has comments: collapse persistence, breakpoint behavior, `min-width: 0`, `exact-active-class`.
- [ ] `grep -rnE "#[0-9a-fA-F]{6}" client/src/App.vue` returns hex values only inside the `:root` token block.
- [ ] `cd client && npm run build` succeeds.

## Playwright verification (`mcp__playwright__*`)
Servers must be running (`/start`). The frontend is at `http://localhost:3000`.

1. Resize to **1440x900**. Navigate to each route (`/`, `/inventory`, `/orders`, `/demand`, `/spending`, `/reports`) and take a screenshot of each. Confirm that the page title in the top bar matches the route and that the right nav item is active.
2. Click the collapse toggle. Take a screenshot. Reload the page and confirm the sidebar is still collapsed, because the state is saved in `localStorage`. Expand it again.
3. Resize to **1000x800** (tablet). Confirm the 72px icon rail shows by default and there is no hamburger. Click the toggle and confirm the full sidebar opens as an overlay without moving the main content, then take a screenshot. Click a nav item and confirm the overlay closes. Open it again and press Escape. Confirm `localStorage['sidebar-collapsed']` did not change.
3b. Resize to **600x800** (phone). Confirm the sidebar is hidden and the hamburger is visible. Open the drawer, click a nav item, and confirm the drawer closes and the route changes. Open the drawer again and press Escape to close it. Resize from tablet with the overlay open to 600px and to 1440px, and confirm no overlay or backdrop is left behind.
4. Resize to **390x844**. Take a screenshot of `/` and `/orders`. Check that nothing overflows horizontally and that the filters wrap below the title.
5. Back at 1440px, switch the language to Japanese. Take a screenshot of the sidebar both expanded and collapsed. Switch back to English.
6. On `/orders`, change each of the 4 filters. Confirm with `browser_network_requests` that `/api/orders` is called again with the right query parameters and that the table updates.
7. Open the profile menu, open Profile details and close it, then open Tasks and close it.
8. Run `browser_console_messages` and confirm there are no new errors or Vue warnings. The `/api/tasks` 404 is a known backend issue and is not caused by the redesign.

Show the user the 1440px Dashboard screenshot and the 1000px tablet overlay screenshot when you report the result.
