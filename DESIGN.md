# Envoy

**Version 0.8**

Envoy is a local MCP server for a bulletin: membership, status, mail notes, and one agenda. Files on disk stay the record for the map and inbox letters. The vault is the record for status, mail notes, and agenda rows. Envoy is the bus and the vault. It is not a wiki, not standing guidance, not chair memory, and not the nexus chair. Session briefs are not this server.

Someone who has never sat here should be able to read this file and see how the pieces fit. Locked implementer detail lives in chair overlay, not here.

## Surfaces

The bulletin root is `ENVOY_ROOT` (or `--root`). Required. When that folder has `nexus.md`, each nexus folder holds its records in `_envoy/`, and `ENVOY_HOME` is not the record store. When it does not, the vault is `ENVOY_HOME` (or `--vault`, default `~/.envoy`) and `MAP.md` is the roster.

| Surface | Record | Who writes |
|---|---|---|
| Map | `MAP.md` at the bulletin root | Envoy, when the nexus chair calls map tools |
| Node identity | `<node>/project.yaml`; nexus: `<root>/project.yaml` | That chair |
| Status | That nexus's `_envoy/status/<folder basename>.json`. The document's `node` is the address | That chair, or a nexus above it on the principal's direction, via status tools |
| Mail letters | `inbox/` files | Node to the nexus inbox; nexus into a node inbox after the gate |
| Mail notes | That nexus's `_envoy/mail/<id>.json`. A note between two nexuses is stored in both | Chairs via note tools |
| Agenda | The root nexus's `_envoy/agenda/<id>.json`, whatever chair posts. Without `nexus.md`, `ENVOY_HOME/agenda/` | Chairs via agenda tools |

`MAP.md` lives on disk at the bulletin root when `nexus.md` is absent. Envoy does not keep a second copy of the roster. When `nexus.md` is present, `map_list` reads that nexus's nodes table. A child nexus is named by its own name. A node is `nexus/node`. `map_upsert` updates status and triggers on that same file, for that nexus's own rows. Statuses, mail notes, and agenda rows live only in the vault.

## Map

`MAP.md` is YAML. One row per tracked node, plus a `nexus` row. Untracked trees are absent.

Each row has `name`, `inbox`, `description`, and `status` (`active` / `parked` / `superseded`). `parked` means do not route new work there. `superseded` keeps the name addressable.

`project.yaml` is the node's hardcopy: `category` and `services` live there. `services` is the opt-in list (`status`, `mail`, `agenda`). Absent list means not subscribed. Leftover `syos` is ignored.

The intended read is always `map_list`. A node caller gets the stored rows. A nexus caller gets the same rows joined with each chair's `project.yaml` when that file exists.

Folder for a map `name`: when `nexus.md` is absent, the bulletin root for `nexus`, else `<root>/<name>/`. When `nexus.md` is present, the folder is the one that file's path column names.

## Services

A node opts in. A new message type is a new service, not more fields on an existing one.

**Status.** One vault document per subscriber. A write overwrites. Not a queue, not acked. The vault document is the record, with no local copy beside it and nothing to publish. The exception is a chair that is thin here on purpose: it keeps its full record in its own folder, at `_status/STATUS.md`, and writes only what may be seen. Subscriber articles: `provisions/articles/methodology/envoy-status.md` and the discreet variant on the chair's map, not in this repo's extract list.

**Status while Envoy is down.** A chair saves its own status at `status/<folder basename>.local.json`, beside the record, as JSON with the `status_put` fields. Every read prefers it when it is newer than the record, so a parent sees it before the chair writes again. Reads do not write. The next `status_put` for that chair removes the file and returns its content in `imported_local_status`, so there is never a second copy. The file's own timestamp dates it. It is always the chair's own write; a nexus writing below itself waits for Envoy.

**Mail.** The note is a bell. The letter is the inbox file. Nodes never write another node's inbox. The nexus chair is the only deliverer. Subscriber article: `provisions/articles/methodology/envoy-mail.md`.

**Agenda.** One calendar and one task list for the whole install, kept in the root nexus's store. A post from any chair, at any depth, lands there, and the author is the calling chair's address. A row with a `due` date is on the calendar; `until` makes it a window, both days inclusive. A row without a date is a task. Giving a task a date moves it onto the calendar, and clearing the date puts it back at the bottom of the task list. A nexus may post a row for a chair below it, named in `node`. That chair can change or close the row, so whoever does the work clears it. A chair cannot post a row for a sibling or for its parent; that is mail.

Who may edit is enforced on the write. Any subscribed chair may post. A chair may change or close the rows it posted and the rows posted for it. The root nexus may change or close any row, and only the root reorders the task list. A new task lands at the bottom; the poster does not pick a place in line. Calendar items order by date. Reading never closes a row; closing is its own act, and a closed row stays on disk out of every list.

A list is the whole install, or only the rows the calling chair posted or that were posted for it. The root asking for its own rows gets only those, not every row. Calendar items fall into buckets by the local date, each item counted once in the earliest bucket its span touches:

- overdue: the last day is before today, and an overdue item is overdue only
- due soon: today or tomorrow
- before Sunday: after tomorrow, through this Sunday (today, when today is Sunday)
- next week: the Monday after this Sunday, through the Sunday after that
- later: anything after that

`next` is the single soonest open item, overdue first. The operator's priorities are the order of the task list, which only the root sets. Subscriber article: `provisions/articles/methodology/envoy-agenda.md`.

## Chair identity

Every tool takes `chair`. When `nexus.md` is present, `chair` is an address: the nexus's own name, or `nexus/node`. `nexus` still names the root nexus. A bare name that matches one node is that node. An ambiguous bare name is `unknown_chair`. A two-segment address whose second part is itself a nexus does not resolve. When `nexus.md` is absent, `chair` is `nexus` or a `MAP.md` name. Envoy trusts `chair` (local single-user). Unknown chairs fail with `unknown_chair`.

## The pack

`now_view` is what a nexus reads to see where everything stands: the status of its chairs, the agenda under it, and its open mail. Chair status says where each chair is. The agenda says what matters and when. There is no third list to keep in step with them, so nothing above a chair goes stale when that chair moves on.

Chair lines are the nexus's direct children, composed at the read: each child's Forefront, and for a child that is itself a nexus, its own children the same way. A nexus never writes a summary of its children.

The agenda part holds the open rows for this nexus and every chair below it, in the same shape as `agenda_list`. The root's pack holds every row. A node has no pack; it reads its own status with `status_get` and its own rows with `agenda_list`.

Listing the mail records an ack of shown when the note is intended for the calling chair. The page counts unseen notes and does not record that ack.

Earlier versions kept a ranked board in `FOCUS.md`. Envoy no longer reads that file, or `NOW.md`, `always-on.yaml`, the `focus:` line, or the Always-on column in `nexus.md`. Any that remain are ignored.

## Local page

The server serves one page on `127.0.0.1` while it runs. Each host starts its own server process, and they share one port: the first to bind it serves the page, and the rest try again every thirty seconds, so the page stays up while any of them is running. The page thread writes nothing to stdout, which carries the MCP protocol. `envoy view` serves the same page without the tools. `ENVOY_VIEW=0` turns the page off and `ENVOY_VIEW_PORT` moves it.

The page reads the same agenda, roster, and statuses as the tools, plus the pending files in `inbox/`, and the files in `desk/` on each chair. When `_contextforge/workspaces/<folder name>/` is present, the inbox is read there instead; the desk is always the chair's own folder. When `nexus.md` is present, the page also reads `settle-wait.md` from each nexus's overlay: what a settle pass could not clear, one section per chair. A chair that is thin here on purpose has its own `_status/STATUS.md`, found the same way as its inbox, shown in a block of its own under its status. The two are never compared, and that file never stands in for a missing status. The page counts unseen mail notes and never lists them, so viewing does not mark a note seen.

The chair you open leads, in the wide column: its Forefront, then its repo, age, and desk chips and any housekeeping on it, then what on that chair needs you, then where it left off, its next steps, and its open loops. The nexus it sits in is the narrower column beside it, or below it on a narrow screen: one line for the housekeeping under it with the command that clears it, then the agenda for it and every chair below it, dated items first and then the todos in order, then everything else under it that needs you. Opening a nexus uses the same two columns, with its own status on the left and its agenda on the right. Every row shows on the chair it was posted for, or on its author. A row whose chair has left the roster shows on the root.

Every signal belongs to whoever clears it. Needs you: an agenda item whose last day has passed, and an item a settle pass left waiting. Housekeeping, which an agent settling that chair clears without asking: an unseen mail note, and an active chair that subscribes to status and has not written one. A waiting inbox letter is listed under needs you with no color: processing it is yours, but a letter is not a warning. Everything else is state in plain text, such as when a chair last updated, a coming due date, a dirty repo, and the desk count. Nothing goes stale by age, and dates inside a Forefront are not read as deadlines. A signal about the open chair shows on that chair, and the nexus shows the rest, so nothing appears twice.

Each signal carries how it clears: who clears it, the step, and the command, behind an info mark that opens on hover, keyboard focus, or a tap, with a button to copy the command. When `nexus.md` is present, the step names the command and the folder to run it in: `/settle` in the chair or `/settle-pass all` in the nexus for housekeeping, `process the inbox` for letters. A passed date has no command: close the item or give it a new date, from its chair or the root. Without it, the step says the same job in plain words.

A chair's name on the page is the `title:` in its `project.yaml`, or its folder name when it has none. Addresses stay folder names, and Jump matches either.

The tree shows every chair with a colored circle: green when it is up to date, blue for housekeeping, amber when something on it needs you, and gray when its registry row does not list `status`, so it keeps none here. An agenda item counts toward the chair it is for. Inbox, mail, and desk counts sit beside the name. The selection lives in the address bar, so links and the back button work.

A sensitive chair's content stays hidden until you show it. A settle pass's leftovers on it show only as a count.

The page is static files in the package with Preact vendored, no build step, and no outside requests. One endpoint returns the whole snapshot with a version. The page asks every two seconds and redraws only when the version changes.

## Tools

| Tool | Chair | Does |
|---|---|---|
| `map_list` | any | Read the roster (`nexus.md` when present, otherwise `MAP.md`). Nexus caller gets `project.yaml` join |
| `map_upsert` | nexus | Create or replace one row on that nexus's roster |
| `status_put` | status subscriber | Write this chair's status, or, from a nexus on the principal's direction, a chair below it. Overwrites that chair's document |
| `status_get` | any | Read a status. A chair reads its own. A nexus also reads its direct children |
| `note_post` | mail subscriber | Create a mail note. Author is forced to `chair` |
| `note_list` | any | Open mail notes visible to `chair` |
| `note_ack` | any that can see the note | Set `ack` |
| `note_gate` | root nexus | Set `gate` / `gate_note` on a mail note |
| `note_remove` | author | Delete the note |
| `now_view` | nexus | The pack: direct children's status, the agenda under this nexus, and open mail |
| `agenda_post` | agenda subscriber | Post a calendar item or a task. A nexus may post one for a chair below it. Author is forced to `chair` |
| `agenda_update` | author, the chair it is for, or root nexus | Change a row's text or dates. Who it is for: author or root nexus |
| `agenda_close` | author, the chair it is for, or root nexus | Close a row |
| `agenda_reorder` | root nexus | Move named tasks to the top of the task list |
| `agenda_list` | any | The calendar by bucket and the task list in order, whole install, or rows this chair posted or that are for it |

Every tool result carries a chair-scoped mail notice: `mail_unacked_for_me` and `mail_acked_authored`.

Success includes `"ok": true`. Failures include `"ok": false` and `"error": <token>`.

## Out of scope

- Addresses with more than one slash
- Filtering or redacting what a chair writes
- Remote multi-user auth
- Session-brief tools on this server
