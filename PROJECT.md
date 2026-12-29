# Signal Desk | Incident tracker
Build a polished responsive offline incident desk for an SRE. Deliver one self-contained index.html with embedded CSS and vanilla JavaScript. No external requests, imports, frames, service workers, external navigation or build steps. Store incidents in localStorage. The initial board is empty. Use accessible labels and keyboard-friendly controls. Treat user input as plain text.

Use the following exact data-testid attributes (in parentheses). All actions are immediate without extra dialogs. Use native input, button and select controls.

* Title input (title), priority select (priority, values P1 P2 P3 P4) and button (create). Trim titles, reject blank titles, allow duplicate titles. Newly created incidents are open. Clear title after creation.
* Search input (search) filters as typed by case-insensitive title substring. A status select (filter, values all open resolved) defaults to all. Combine both filters. Remove excluded rows from DOM.
* Every result has data-testid="incident" containing a text-only element (name), priority text (severity), lowercase status text (status), and a toggle button (toggle) to resolve or reopen only that record.
* Global numeric counts (total, open-count, resolved-count) each hold just the integer, independent of filters. Keep counts in sync. Persist incidents and statuses across refreshes. Filters reset on reload.
* Include an informative empty state. Design for a 390px phone and a laptop.
