# Triage Labels

The skills speak in terms of five canonical triage roles. This file maps those roles to the actual label strings used in this repo's issue tracker.

| Canonical role    | Label in our tracker | Meaning                                  |
| ----------------- | -------------------- | ---------------------------------------- |
| `needs-triage`    | `needs-triage`       | Maintainer needs to evaluate this issue  |
| `needs-info`      | `needs-info`         | Waiting on reporter for more information |
| `ready-for-agent` | `ready-for-agent`    | Fully specified, ready for an AFK agent  |
| `ready-for-human` | `ready-for-human`    | Requires human implementation            |
| `wontfix`         | `wontfix`            | Will not be actioned                     |

When a skill mentions a role (e.g. "apply the AFK-ready triage label"), use the corresponding label string from this table.

Edit the "Label in our tracker" column to match whatever vocabulary you actually use.

In Linear these five labels form the single-select "Agentic State Machine" group, so an issue carries at most one. When you move an issue to a new triage role, remove the old label as you add the new one.

## Category roles

A Category role records the kind of work a ticket is. Every triaged ticket carries exactly one: `bug` (something is broken) or `enhancement` (new feature or improvement). `to-tickets` sets it when it creates a ticket, and `triage` sets or corrects it. Specs, `scout` decision tickets, and tickets `intake` routes carry none.

| Category      | Written as          | Also read as |
| ------------- | ------------------- | ------------ |
| `bug`         | label `bug`         |              |
| `enhancement` | label `feature`     | `improvement` |

"Written as" is `label <name>` or `issue type <name>`. Labels are the default. Use `issue type` only when the team already records the kind of work as an issue type. On Jira, when `enhancement` is an issue type, it must be the ticket issue type `issue-tracker.md` names, so every ticket `to-tickets` creates is an `enhancement`.

"Also read as" lists other values on this tracker that read as the role, for example `feature` or `improvement` for `enhancement`. Skills read these but never write them. A tracker value that maps to no role, such as `documentation`, is an extra label, not a category.

To recategorize a ticket, edit the label or the issue type field in place. Never move or recreate the ticket. If the tracker rejects the edit, leave the ticket as it is and say so in the triage comment. Never fill a custom field for a category.

## Claim roles

A Claim role records where an agent is with a ticket. `/ph-build:foreman` applies `agent-claimed` when it claims a ticket, and unattended ticket runs move it on from there. A ticket run that stalls applies `agent-stalled` even to a ticket nobody claimed. A Claim role is a sub-state of `ready-for-agent`: a ticket carries one only while it is `ready-for-agent`, and loses it when triage moves the ticket on. A ticket carries at most one Claim role at a time.

| Claim role      | Written as            | Meaning                                       |
| --------------- | --------------------- | --------------------------------------------- |
| `agent-claimed` | label `agent-claimed` | The Foreman has the ticket; no Worker started |
| `agent-working` | label `agent-working` | A Worker is building it                       |
| `agent-stalled` | label `agent-stalled` | The run stalled; a human should look          |

Each role defaults to a plain label named after it. To use a custom field instead, write the field and its value in the "Written as" column, for example `field "Agent Status" = Working`. The Foreman never creates labels or fields, so whatever this table names must already exist on the tracker.
