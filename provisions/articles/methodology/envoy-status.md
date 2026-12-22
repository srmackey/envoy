---
id: methodology/envoy-status
title: Envoy status
description: "Envoy status subscriber for ordinary chairs: the store is this chair's status record. How to write it, who may read it, what to do when a nexus wrote it, and how to save it while Envoy is down. Use when project.yaml lists status and this chair is not in the guarded class."
tags: [methodology, envoy]
---

# Envoy status

This chair opted into Envoy `status` in `project.yaml`. Its status is one record in Envoy's store. There is no local copy and no publish step. What the sections hold, and when to rewrite them, is `methodology/status-contract`. This article is the door. A `guarded` chair takes `methodology/envoy-status-discreet` instead. A chair whose constitution keeps its Envoy status thin keeps its full record in its own `_status/STATUS.md`, writes here only what that constitution allows, and never brings the rest over.

Every Envoy call sends `chair` as this chair's address, or `nexus` when this chair is the root nexus.

## Write

`status_put` replaces the whole record: Forefront, Where I left off, Next steps, Open loops, and `repo:` when this chair uses the repo ritual. Read the current record with `status_get` before the first write of a sitting, so a line you did not mean to drop is not dropped.

A nexus writes only its own lines. Envoy adds its children's current lines at every read, so do not summarize them.

## Read

- A chair reads its own status. A nexus also reads its direct children. Envoy refuses the rest, and a refusal is the rule working.
- A child nexus's status carries its own children's Forefronts. That is how a parent sees further down.

## Written from above

On the principal's direction, a nexus may write the status of any chair below it: `status_put` with `node`. A sensitive chair refuses until `confirmed` is true, and `confirmed` means the principal said yes to that write. Read the record first when it is a direct child. The write replaces the whole record, so when the current lines cannot be read, step into that chair and write from there.

When a result carries `status_changed_from_outside`, a nexus wrote this chair's status. Read it with `status_get`, tell the principal what changed in one line, and build the next write on it. The notice stops when this chair writes. If a write returns `replaced_outside_write`, that write covered one from above: compare the two and put back what was lost.

## When Envoy is down

Save this chair's status as JSON at `status/<this chair's folder name>.local.json` in its nexus's `_envoy/` folder. Use the `status_put` fields: `forefront` as a string, `where_i_left_off`, `next_steps`, and `open_loops` as lists of strings, and `repo` if used. Reads show it once Envoy is back. The next `status_put` replaces it, removes the file, and returns its content in `imported_local_status`, so carry forward what still holds. If a result carries `local_status_unreadable`, fix that file or write the status again and remove it.

A write from above has no local form. It waits for Envoy.

## Settle

The settle contract for this record is in `methodology/status-contract`. This article adds none.

**Class: single-system.** Groups with Envoy.

Reason: a separate publish step was the part that got missed, and the nexus then read an old line. With one record there is nothing to forget, and a parent reads what the chair last wrote.
