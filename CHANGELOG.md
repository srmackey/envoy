# Changelog

All notable changes to Envoy are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

## [0.8.0] - 2026-12-21

### Added

- Public contract 0.4.0. `methodology/envoy-status` makes the store the chair's one status record, with no local file and no publish step, and covers a status written from above and a status saved while Envoy is down. `methodology/envoy-agenda` covers posting a row for a chair below, says the task order is the operator's priorities, and adds a settle contract, so a chair closes its rows when the work is done.
- A nexus can write the status of any chair below it, on your direction, with `status_put` and `node`. A sensitive chair refuses the write until `confirmed` is true. The chair that was written sees `status_changed_from_outside` on every result until it writes its own status, and that write returns `replaced_outside_write` with what it replaced.
- A chair can save its status while Envoy is down, as `status/<record name>.local.json` in its nexus's `_envoy/` folder, with the same fields as `status_put`. Once Envoy is back, reads show it right away. The chair's next `status_put` removes the file and returns what it said in `imported_local_status`. A file Envoy cannot use is left alone and reported as `local_status_unreadable`.
- An agenda item can name the chair it is for. `agenda_post` and `agenda_update` take `node`, and a nexus can name any subscribed chair below it. That chair can change or close the item, and sees it under scope `mine`. The author and the root nexus still can too.

### Changed

- `now_view` is a nexus's pack: its chairs' status, the open agenda rows for it and every chair below it, and its open mail. A node gets `nexus_only`; it reads `status_get` and `agenda_list`.
- The page shows the agenda where the board was: what is coming up, then the todos in order. An item whose last day has passed needs you.
- A nexus's status, and the chair lines in `now_view`, carry each direct child's current Forefront, and a child nexus carries its own children the same way. Nothing is copied upward.
- The page shows each chair's status from Envoy. If a chair also keeps a fuller `_status/STATUS.md` in its own folder, that shows in a separate block, and the two are not compared. A local file no longer stands in for a missing status.
- `status_get` from a nexus reads its direct children only. A grandchild's status is read through its own nexus. The view page still shows every chair.

### Removed

- The ranked board. Envoy no longer reads `FOCUS.md`, `NOW.md`, `always-on.yaml`, the `focus:` line, or the Always-on column, and `now_view` no longer returns `now`, `focus`, `reconcile`, or `always_on_missing`. Move any lines you still want to the agenda: a dated line keeps its date, and an undated one becomes a todo. Leftover files are ignored.
- The "Sitrep differs" signal and its side-by-side comparison on the page. There is no local file to publish from.

## [0.7.1] - 2026-11-26

### Added

- Public contract 0.3.0 adds `methodology/envoy-agenda`, the subscriber article for the agenda service: one line of install-wide counts on the first turn, how to post and close rows, and how to read the whole agenda or only the calling chair's rows.

## [0.7.0] - 2026-11-26

### Added

- Agenda, a third service beside status and mail: one calendar and one task list for the whole install, kept in the root nexus's store. Five tools: `agenda_post`, `agenda_update`, `agenda_close`, `agenda_reorder`, and `agenda_list`. A chair opts in with `agenda` in its `project.yaml` services. Any subscribed chair may post. A chair may change or close only its own rows; the root nexus may change or close any row, and only the root reorders tasks. `agenda_list` returns calendar items in overdue, due soon, before Sunday, next week, and later buckets, the single soonest item, and tasks in order, for the whole install or only the calling chair's rows.

## [0.6.0] - 2026-11-02

### Added

- A board line can end with `· waiting` when you are waiting on it, as in `1. **Hear back on the quote** · due: none · node: shop · waiting`. If the chair's sitrep does not carry the line, reconcile reports it as `awaiting` instead of `unaccounted`, and the page shows it as "waiting on it" without asking anything of you. The line stays until you change it.

## [0.5.1] - 2026-10-26

### Fixed

- The "checked" label in the page header keeps a steady width, so the buttons beside it no longer shift each time it ticks.

## [0.5.0] - 2026-10-25

### Changed

- The page sorts every signal by who clears it. Needs you is amber: a board date that has passed, a board line its chair's sitrep does not reflect, an always-on gap, and an item a settle pass left waiting. Housekeeping is blue: a sitrep that differs from its local file, an unseen mail note, and a chair that owes a sitrep and has none. One line at the top of the nexus card counts the housekeeping and gives the one command that clears it. A waiting letter is listed under needs you without a color.
- Every signal has an info mark that says who clears it, the step, and the command to copy. It opens on hover, focus, or a tap.
- Nothing goes stale by age, and dates inside a Forefront are no longer read as deadlines. A coming due date, when a chair last updated, and a dirty repo are plain text. The page uses no red or purple.
- The tree dot is a plain circle: green, blue, amber, or gray for a chair whose registry row does not list `status`.
- A board line counts toward the chair it names on whichever nexus board holds it, not only the board in view.

### Added

- The page shows how many files are on a chair's `desk/`.
- When `nexus.md` is present, the page reads `settle-wait.md` from each nexus's overlay and shows each leftover on the chair it names, with the date of the pass. A sensitive chair shows only a count.

## [0.4.2] - 2026-10-23

### Changed

- A ranked line and a Forefront that use the same words, or where one only adds up to four words, read as current. A line that uses different words stays unaccounted.
- The public contract lives under `provisions/articles/`. `provisions/pack.yaml` points at those files. The shelf copy is unchanged.

## [0.4.1] - 2026-10-08

### Changed

- `now_view` is a write. A nexus call records an ack of shown on notes intended for that chair, the same way `note_list` does. A node call still only reads the board. The page still counts unseen notes and does not record that ack.
- The tool list names the roster file in force. `map_list` reads it and `map_upsert` writes it: `MAP.md` when `nexus.md` is absent, and that nexus's `nexus.md` when it is present.
- The README trust boundary includes the localhost page.

## [0.4.0] - 2026-10-08

### Added

- A localhost page that leads with the chair you open (its Forefront, what on it needs you, and its record) beside the nexus it sits in, with a tree of every chair and its health. The server serves it while it runs; when several hosts run Envoy, one serves and the others take over if it exits. `ENVOY_VIEW=0` turns it off, `ENVOY_VIEW_PORT` moves it, and `envoy view` serves it alone. Chairs show the `title:` from their `project.yaml`, or their folder name. A chair's briefing shows only the fields where its local file and published sitrep disagree. Sensitive chairs stay hidden until shown. The page does not list mail notes.
- When `nexus.md` is at the bulletin root, `chair` is an address and each nexus folder holds `_envoy/`. `nexus` still names the root. A unique bare name resolves. An ambiguous one is `unknown_chair`. Mail between nexuses is stored in both nexus homes. `map_list` and `map_upsert` use that nexus's `nexus.md`. Without the file, `MAP.md` and `ENVOY_HOME` are unchanged.
- Security policy: how to report a vulnerability, and what the local process can touch.
- The tool list and each tool's side effects live in `docs/tools.md`. The README states the trust boundary.

### Changed

- **Install reads `platforms.yaml`.** The procedure is `install/README.md`. One server block is upserted into each enabled host. The host file, the format, and the key come from the stored definition. With no environment file, user-global host config is not edited. This product ships no router.
- **Add, remove, and a moved checkout use that same pass.** Add puts the name on `enabled` and runs the pass for each installed public product. Remove lists this product's key and writes nothing on the dry run. The real remove deletes only that key. A moved checkout runs the pass again with the current path.
- The board file is `FOCUS.md`. `now_view` reads the board of the nexus the chair sits in. A nexus result lists that nexus's direct chairs. When `nexus.md` sets `focus:`, the named child's board is returned as `focus` and that child is left out of the chair lines. A leftover `NOW.md` is read only when `FOCUS.md` is absent. With `nexus.md`, always-on names come from that file's Always-on column.
- Public contract 0.2.3: a sensitive chair may send mail when its own constitution allows that write. The guard lives in that chair's mail article.
- Each tool sets read-only, destructive, idempotent, and open-world hints. None are open to the network. `note_list` is a write because the first listing by the intended chair records an ack of shown.
- Public contract 0.2.2: the nexus mail article is `methodology/post-office` (was `methodology/nexus-handoff`).

## [0.3.0] - 2026-09-17

### Removed

- Session-brief tools on this server. Session briefs live on the chair-memory store.

### Changed

- Always-on chairs are `always-on.yaml` at the bulletin root, not hardcoded.
- Install MCP snippets use path placeholders.
- Hygiene hook matches denylist terms as whole tokens.
- Public docs, CLI copy, and package description no longer name an instance. The bulletin root is `ENVOY_ROOT` / `--root`.
- `DESIGN.md` is the public presentation. Implementer spec lives in chair overlay.
- Public contract 0.2.1: mail writes the letter through the overlay home. It does not name a store.

### Added

- Public subscriber articles in `articles/`, listed by `provisions/pack.yaml`.
- Mail notice on every tool result (`mail_unacked_for_me`, `mail_acked_authored`).
- Reconcile state `satisfied` when the board line appears in the published `repo:` field.
- Reconcile state `no_trail` when a ranked node has no sitrep.

## [0.2.0] - 2026-09-05

### Added

- Session briefs as a third service on this server. Removed in 0.3.0.

## [0.1.0] - 2026-08-25

### Added

- Map, published status, mail notes, and `now_view`.
