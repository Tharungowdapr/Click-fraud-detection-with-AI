# Analysis Console Page Audit

Reviewed against the routes and API handlers in `web/control.html`, `aegis/api/app.py`, and `aegis/store/db.py`.

## Findings

The console pages are not all placeholders. Most are wired to real API endpoints, but their tables depend on scored click traffic and several model views need simulation labels. An empty database therefore produces empty results by design. Demo data must be started by an analyst; it must not be inserted automatically into a production workspace.

The page named **Combined Analysis** was rendering general analytics while the cross-layer analysis endpoint was unused. It now displays correlated clusters and operational counts above the filtered analytics view. Combined-analysis totals, classifications, and its timeline now respect the requested time window. The event detail drawer also had malformed feedback-button markup; the identity unblock button had malformed quotes; alert details constructed an invalid CSS color; and the event-to-investigation route duplicated the `user` segment, so it opened an empty view. These are corrected with this pass.

## Page inventory and disposition

| Page | Data / purpose | Recommendation |
|---|---|---|
| Start Here | Duplicate list of pages already in the sidebar; its overview is covered by Command Center | Removed. Command Center is the default; old `#/start` links redirect there. |
| Command Center | Live decisions, filters, feed controls, system status | Keep; primary live-operations screen. |
| Alert Center | Open/acknowledged/resolved alerts and analyst actions | Keep; alert lifecycle is distinct from event browsing. |
| Investigations | One identity’s profile, behavior, graph, decisions, recommendations | Keep; focused case investigation. Requires an existing user ID. |
| Incidents | Related high-risk activity grouped into incidents | Keep; incident correlation and block-all are distinct workflows. |
| Combined Analysis | Cross-layer clusters, counts, and filtered analytic breakdowns | Keep; now uses `/api/analysis/combined` as well as `/api/analytics`. |
| Targeted Analysis | Victims, campaigns, clean traffic, and at-risk counts | Keep; victim and spend-oriented view. |
| Campaign Analytics | Per-campaign clicks, suspicious volume, spend, and drill-down | Keep; campaign-level budget view. |
| Event Logs | Search/filter/export scored decisions | Keep; audit-friendly record-level view. |
| Pattern Library | Built-in detections, editable numeric signatures, pattern hits | Keep; signature creation requires two conditions and supports label/alert actions. |
| Saved Attack Scenarios | Save, import, replay, compare, and export simulation runs | Keep for testing and regression; not needed for routine monitoring. |
| Search | Cross-index search across users, campaigns, ads, devices, incidents, alerts | Keep; broader than the command palette’s page navigation. |
| Model Monitor | Model registry, feature importance, drift, evaluation | Keep; drift warms up with live data, and evaluation charts need labeled simulator data. |
| Pipeline | Service/component health, throughput, latency, bus topics | Keep; operational health is distinct from model quality. |
| Blocklist | Active user/device/IP blocks and unblock action | Keep; enforcement state has its own lifecycle. |
| Rules | Heuristic thresholds and layer weights | Keep; privileged configuration surface. |
| Settings | System and optional AI configuration | Keep; central application configuration. |
| Data & Reset | Preview and clear selected data scopes | Keep; privileged destructive workflow. |
| Simulator (`/sim`) | Generate controlled traffic and attack scenarios | Keep as a separate tool; it produces the data used by several pages. |

**Start Here was the one clear removal candidate** because it repeated the sidebar and Command Center overview without a separate data or action workflow. The other pages remain because they support distinct monitoring, investigation, detection, testing, or administration tasks. Settings cross-links are alternate entry points and do not replace those tasks.

## Data and empty-state behavior

- A new or reset workspace may have users and campaign configuration but no click events, incidents, alerts, or campaign statistics. Those pages should explain the required data and offer an explicit synthetic-data action.
- The **Load demo traffic** action now starts one short bot simulation, leaves the analyst on the current page, and refreshes that page after the run. It no longer creates three saved scenarios or redirects to Saved Attack Scenarios.
- Model evaluation requires ground-truth labels. Ordinary `/api/events` traffic is intentionally unlabeled; the model page explains this and the simulator is the supported way to generate labeled examples.
- Empty filters and empty data are different states: the event stream now distinguishes “no traffic” from “no events match these filters.”

## UI and interaction changes

- The event drawer now uses a compact summary, grouped evidence, labeled event details, and a separated two-column action area.
- Removed the redundant Start Here hub, made Command Center the default, retained a redirect for existing `#/start` bookmarks, and corrected sidebar `href` targets to use their registered routes.
- Alert causes and normal decision explanations are shown in a prominent cause card. If no stored cause exists, it explains whether an alert was raised and names the strongest available score contributors. Confidence bands display as bands instead of `NaN`.
- Event actions now navigate to the selected user's investigation, show a confirmation before blocking, and clearly explain that feedback is a label for model evaluation rather than a rewrite of the event decision.
- Drawer width is constrained on desktop and becomes full-screen on narrow screens. The dialog has an accessible label, receives focus when opened, closes on Escape, and traps Tab focus while open. Event and alert lookups show explicit unavailable states instead of blank details.
- Missing event risk, metadata, and identity are presented as unavailable; identity actions are disabled when there is no user ID. Route changes update the active navigation state, including incident and targeted-analysis detail routes.
- Feedback controls use bound handlers instead of malformed inline JavaScript. Alert risk color and identity unblock wiring are corrected.
- The Combined Analysis overview presents time-windowed totals and correlated clusters, with a clear empty state when there are no multi-event clusters.

## Hosting / subdomain

The repository contains local Docker/FastAPI configuration and local development origins, but no production hostname, DNS record, hosting project, or `CNAME`/domain configuration. `aegis.local` is a demo login email domain, not an application subdomain. There is no existing subdomain in the repository to switch to, so no domain configuration was changed.

## Remaining security and verification notes

The separate [Security & Quality Audit](AUDIT.md) records remaining authentication risks, including bearer tokens in local storage and WebSocket token query parameters. This page/UX pass does not resolve those larger authentication changes. The focused test command and lint results are recorded in the implementation summary; browser coverage should be run where Chromium is available.
