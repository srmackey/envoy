# Envoy

**Version 0.7**

Envoy is a local MCP server for a bulletin: membership, published status, mail notes, and one agenda. Files on disk stay the record for the map, the board, local status, and inbox letters. The vault holds published sitreps, mail notes, and agenda rows. Envoy is the bus and the vault. It is not a wiki, not standing guidance, not chair memory, and not the nexus chair. Session briefs are not this server.

Someone who has never sat here should be able to read this file and see how the pieces fit. Locked implementer detail lives in chair overlay, not here.

## Surfaces

The bulletin root is `ENVOY_ROOT` (or `--root`). Required. When that folder has `nexus.md`, each nexus folder holds its records in `_envoy/`, and `ENVOY_HOME` is not the record store. When it does not, the vault is `ENVOY_HOME` (or `--vault`, default `~/.envoy`) and `MAP.md` is the roster.

| Surface | Record | Who writes |
|---|---|---|
| Map | `MAP.md` at the bulletin root | Envoy, when the nexus chair calls map tools |
| Node identity | `<node>/project.yaml`; nexus: `<root>/project.yaml` | That chair |
| Durable board | `FOCUS.md` at the nexus root. Without `nexus.md`, `FOCUS.md` at the bulletin root. A leftover `NOW.md` is read only when `FOCUS.md` is absent | The nexus chair, when the operator ranks it |
| Always-on chairs | The Always-on column in `nexus.md`. Without that file, `always-on.yaml` at the bulletin root | Instance config, not product source |
| Local status | `_status/STATUS.md` on that chair | That node |
| Published status | That nexus's `_envoy/status/<folder basename>.json`. The document's `node` is the address | That node, via status tools |
| Mail letters | `inbox/` files | Node to the nexus inbox; nexus into a node inbox after the gate |
| Mail notes | That nexus's `_envoy/mail/<id>.json`. A note between two nexuses is stored in both | Chairs via note tools |
| Agenda | The root nexus's `_envoy/agenda/<id>.json`, whatever chair posts. Without `nexus.md`, `ENVOY_HOME/agenda/` | Chairs via agenda tools |

`MAP.md` lives on disk at the bulletin root when `nexus.md` is absent. Envoy does not keep a second copy of the roster. When `nexus.md` is present, `map_list` reads that nexus's nodes table. A child nexus is named by its own name. A node is `nexus/node`. `map_upsert` updates status and triggers on that same file, for that nexus's own rows. Published sitreps, mail notes, and agenda rows live only in the vault.

## Map

`MAP.md` is YAML. One row per tracked node, plus a `nexus` row. Untracked trees are absent.

Each row has `name`, `inbox`, `description`, and `status` (`active` / `parked` / `superseded`). `parked` means do not route new work there. `superseded` keeps the name addressable.

`project.yaml` is the node's hardcopy: `category` and `services` live there. `services` is the opt-in list (`status`, `mail`, `agenda`). Absent list means not subscribed. Leftover `syos` is ignored.

The intended read is always `map_list`. A node caller gets the stored rows. A nexus caller gets the same rows joined with each chair's `project.yaml` when that file exists.

Folder for a map `name`: when `nexus.md` is absent, the bulletin root for `nexus`, else `<root>/<name>/`. When `nexus.md` is present, the folder is the one that file's path column names.

## Services

A node opts in. A new message type is a new service, not more fields on an existing one.

**Status.** One vault document per subscriber. Publish overwrites. Not a queue, not acked. The local digest is the node's record. The vault document is the sitrep the parent reads. Ordinary chairs publish the whole digest. Discreet chairs publish a thin sitrep. Subscriber articles: `provisions/articles/methodology/envoy-status.md` and the discreet variant on the chair's map, not in this repo's extract list.

**Status while Envoy is down.** A chair saves its own status at `status/<folder basename>.local.json`, beside the record, as JSON with the `status_put` fields. Every read prefers it when it is newer than the record, so a parent sees it before the chair writes again. Reads do not write. The next `status_put` for that chair removes the file and returns its content in `imported_local_status`, so there is never a second copy. The file's own timestamp dates it. It is always the chair's own write; a nexus writing below itself waits for Envoy.

**Mail.** The note is a bell. The letter is the inbox file. Nodes never write another node's inbox. The nexus chair is the only deliverer. Subscriber article: `provisions/articles/methodology/envoy-mail.md`.

**Agenda.** One calendar and one task list for the whole install, kept in the root nexus's store. A post from any chair, at any depth, lands there, and the author is the calling chair's address. A row with a `due` date is on the calendar; `until` makes it a window, both days inclusive. A row without a date is a task. Giving a task a date moves it onto the calendar, and clearing the date puts it back at the bottom of the task list. A nexus may post a row for a chair below it, named in `node`. That chair can change or close the row, so whoever does the work clears it. A chair cannot post a row for a sibling or for its parent; that is mail.

Who may edit is enforced on the write. Any subscribed chair may post. A chair may change or close only the rows it posted. The root nexus may change or close any row, and only the root reorders the task list. A new task lands at the bottom; the poster does not pick a place in line. Calendar items order by date. Reading never closes a row; closing is its own act, and a closed row stays on disk out of every list.

A list is the whole install, or only the rows the calling chair posted. The root asking for its own rows gets its own posts, not every row. Calendar items fall into buckets by the local date, each item counted once in the earliest bucket its span touches:

- overdue: the last day is before today, and an overdue item is overdue only
- due soon: today or tomorrow
- before Sunday: after tomorrow, through this Sunday (today, when today is Sunday)
- next week: the Monday after this Sunday, through the Sunday after that
- later: anything after that

`next` is the single soonest open item, overdue first. The agenda is not the board. `FOCUS.md` stays the operator's ranked week, and a chair posting to the agenda does not touch it. Subscriber article: `provisions/articles/methodology/envoy-agenda.md`.

## Chair identity

Every tool takes `chair`. When `nexus.md` is present, `chair` is an address: the nexus's own name, or `nexus/node`. `nexus` still names the root nexus. A bare name that matches one node is that node. An ambiguous bare name is `unknown_chair`. A two-segment address whose second part is itself a nexus does not resolve. When `nexus.md` is absent, `chair` is `nexus` or a `MAP.md` name. Envoy trusts `chair` (local single-user). Unknown chairs fail with `unknown_chair`.

## Living NOW

Durable `FOCUS.md` changes only when the operator ranks it. Living NOW is a nexus query: that file, plus the status of this nexus's direct chairs, plus open mail notes. Listing that mail records an ack of shown when the note is intended for the calling chair. The page counts unseen notes and does not record that ack. The hole in the board stays empty until the operator steers. A node call returns the board of the nexus that contains the node. When `nexus.md` sets `focus:` to a direct child, the result includes that child's board as `focus`, and that child is left out of the chair lines.

Board lines (nexus): a ranked line with `node: A` names the chair, and `now_view` returns it in `lines` with A's Forefront as it stands at the moment of the read, plus its `repo:` line when A has one. Nothing is matched against the line's text, so the line stays true when A moves on. A line A has no status for has no Forefront. A line ending with `· waiting` carries `waiting`. A line naming a chair that is not a direct child of the reading nexus is marked `out_of_scope`. Lines with `node: none` stay text.

Chair lines are the nexus's direct children, composed at the read: each child's Forefront, and for a child that is itself a nexus, its own children the same way. A nexus never writes a summary of its children, so nothing above a chair goes stale when that chair writes.

Always-on names come from the Always-on column of the nexus whose board is on screen. Without `nexus.md`, they come from `always-on.yaml`. `now_view` reports `always_on_missing` for names with no This-week line on that board. It does not invent lines.

## Local page

The server serves one page on `127.0.0.1` while it runs. Each host starts its own server process, and they share one port: the first to bind it serves the page, and the rest try again every thirty seconds, so the page stays up while any of them is running. The page thread writes nothing to stdout, which carries the MCP protocol. `envoy view` serves the same page without the tools. `ENVOY_VIEW=0` turns the page off and `ENVOY_VIEW_PORT` moves it.

The page reads the same board, roster, and published sitreps as the tools, plus `_status/STATUS.md`, the pending files in `inbox/`, and the files in `desk/` on each chair. When `_contextforge/workspaces/<folder name>/` is present, status and inbox are read there instead; the desk is always the chair's own folder. When `nexus.md` is present, the page also reads `settle-wait.md` from each nexus's overlay: what a settle pass could not clear, one section per chair. It counts unseen mail notes and never lists them, so viewing does not mark a note seen.

The chair you open leads, in the wide column: its Forefront, then its repo, age, and desk chips and any housekeeping on it, then what on that chair needs you, then where it left off, its next steps, and its open loops. The nexus it sits in is the narrower column beside it, or below it on a narrow screen: one line for the housekeeping under it with the command that clears it, then its board with the first line marked as the next move, then everything else under it that needs you. Opening a nexus uses the same two columns, with its own sitrep on the left and its board on the right. The `focus:` child's board comes first on a nexus that sets one.

Every signal belongs to whoever clears it. Needs you: a board line whose date has passed, an always-on gap, and an item a settle pass left waiting. A board line shows its chair's Forefront under it. Housekeeping, which an agent settling that chair clears without asking: a published sitrep that differs from the local file, an unseen mail note, and an active chair that owes a sitrep and has none. A waiting inbox letter is listed under needs you with no color: processing it is yours, but a letter is not a warning. Everything else is state in plain text, such as when a chair last updated, a coming due date, a dirty repo, and the desk count. Nothing goes stale by age, and dates inside a Forefront are not read as deadlines. Inline markup and links do not count as disagreement. A signal about the open chair shows on that chair, and the nexus shows the rest, so nothing appears twice.

Each signal carries how it clears: who clears it, the step, and the command, behind an info mark that opens on hover, keyboard focus, or a tap, with a button to copy the command. When `nexus.md` is present, the step names the command and the folder to run it in: `/settle` in the chair or `/settle-pass all` in the nexus for housekeeping, `weekly review` for board lines, `process the inbox` for letters. Without it, the step says the same job in plain words.

A chair's name on the page is the `title:` in its `project.yaml`, or its folder name when it has none. Addresses stay folder names, and Jump matches either.

The tree shows every chair with a colored circle: green when it is up to date, blue for housekeeping, amber when something on it needs you, and gray when its registry row does not list `status`, so it publishes no sitrep. A board line counts toward the chair it names, whichever nexus's board holds it. Inbox, mail, and desk counts sit beside the name. The selection lives in the address bar, so links and the back button work.

A sensitive chair's content stays hidden until you show it. Its published sitrep is not compared with its local file, because it publishes less on purpose, and a settle pass's leftovers on it show only as a count.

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
| `now_view` | any | Read `FOCUS.md` for the nexus this chair sits in. A nexus also receives living NOW for its direct chairs |
| `agenda_post` | agenda subscriber | Post a calendar item or a task. A nexus may post one for a chair below it. Author is forced to `chair` |
| `agenda_update` | author, the chair it is for, or root nexus | Change a row's text or dates. Who it is for: author or root nexus |
| `agenda_close` | author, the chair it is for, or root nexus | Close a row |
| `agenda_reorder` | root nexus | Move named tasks to the top of the task list |
| `agenda_list` | any | The calendar by bucket and the task list in order, whole install, or rows this chair posted or that are for it |

Every tool result carries a chair-scoped mail notice: `mail_unacked_for_me` and `mail_acked_authored`.

Success includes `"ok": true`. Failures include `"ok": false` and `"error": <token>`.

## Out of scope

- Addresses with more than one slash
- Filtering or redacting published bodies
- Remote multi-user auth
- Session-brief tools on this server
