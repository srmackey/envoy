---
id: methodology/envoy-agenda
title: Envoy agenda
description: "Envoy agenda subscriber: one line of install-wide agenda counts on the first turn, posting dated items and todos, and reading the whole agenda or this chair's own rows. A nexus can post a row for a chair below it. Only the root nexus reorders tasks. Carries a settle contract at the source tier. Use when project.yaml lists agenda."
tags: [methodology, envoy]
---

# Envoy agenda

This chair opted into Envoy `agenda` in `project.yaml`. The install has one calendar and one task list, kept by Envoy on the root nexus. Any subscribed chair posts to them and reads them. Chair status says where each chair is. The agenda says what matters and when. The principal's priorities are the order of the task list, and there is no other ranked list.

Every Envoy call sends `chair` as this chair's address, or `nexus` when this chair is the root nexus.

## First turn

On the first turn of a session, before other work, call `agenda_list` with scope `all` and print one line from `counts`, zeros included:

`{overdue} overdue. {due_soon} due soon. {before_sunday} before Sunday. {next_week} next week. {tasks} tasks on the list.`

Do not print `later`. Do not list the items. The line stands alone. It is not the status pack, it prints whether or not status was asked for, and it does not replace the status offer. If Envoy is down, skip it.

## Asking

The whole install, `agenda_list` scope `all`. Answer only what was asked:

- what's overdue, due soon, due before Sunday, due next week: that bucket.
- what's due next: `next`. An overdue item comes before today.
- give me the todos: `tasks`, in order.
- top 10 todos: the first ten of `tasks`.

This chair's own rows, `agenda_list` scope `mine`. That is what it posted and what was posted for it:

- what do I have on the calendar: the calendar buckets.
- what do I have on the task list: `tasks`.

From the root, `mine` is the root's own rows, not every row.

Reading never closes a row.

## Posting

- `agenda_post` with `due` (`YYYY-MM-DD`) is a calendar item. `until` makes it a window, both days inclusive.
- Without `due` it is a todo and lands at the bottom. Do not try to place it.
- With `node`, a nexus posts the row for a subscribed chair below it. Use it when that chair does the work, so that chair can close it. A chair cannot post for a sibling or a parent. That is mail.
- `agenda_update` changes a row. A `due` moves a todo onto the calendar. An empty `due` sends it back to the bottom of the task list. An empty `until` drops the window.
- `agenda_close` when the thing is done, or when the principal drops it. Closing is its own act.

Post what the principal asks to put there. Do not copy this chair's next steps or open loops onto the agenda unasked: status is this chair's next move, and the agenda is what he wants to see from any chair.

A sensitive chair posts one line with no names and no facts.

## Who may change what

The chair that posted a row, the chair it was posted for, and the root nexus may update or close it. Only the poster or the root changes who it is for. Only the root reorders tasks (`agenda_reorder`), and the order is the principal's: change it when he says. Envoy refuses the rest. A refusal is the rule working. Do not route around it by posting a copy.

## Settle contract

**Tier: source.** A row is a durable original that the pack reads.

**Surface:** open rows under scope `mine`.

**Settled means:** no open row names work that is already done.

**What satisfies the gate here:** the durable record that the work is done. A closed row also stays on disk with who closed it and when.

**Not settled by this contract:** dropping a row, changing a date, and the order of the tasks. Those are the principal's. An overdue row whose work is not done stays, and is surfaced.

Relation to `methodology/envoy-status`: a status is this chair's next move and is overwritten. An agenda row stays until someone closes it.

**Class: single-system.** Groups with Envoy.

Reason: one line of counts tells the principal whether anything across the install needs him, without walking every chair's status. One store means a date posted from any chair is seen from all of them. The chair that does the work can close the row, so a finished item does not wait for someone above to notice.
