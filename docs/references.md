# Naming a thing that another component owns

Contract: `keturah.reference.v1`. Code: `keturah.reference`. Grammar and test examples for any language: [`reference-v1.json`](../src/keturah/data/reference-v1.json), also returned by `reference_contract()`.

```text
authority[:instance]/kind/identifier[@revision]

abigail:mind-3f9a21c4/memory/u-3bdbe56ed4cbe34f@2
```

```python
from keturah import Reference

ref = Reference.parse("abigail:mind-3f9a21c4/memory/u-3bdbe56ed4cbe34f@2")
ref.authority, ref.instance, ref.kind, ref.identifier, ref.revision
ref.entity               # the memory itself, whatever its revision
ref.same_entity(other)   # True, False, or None when one does not say which mind it means
```

## What each part means

| Part | Says | Does not say |
|---|---|---|
| authority | who decides what the thing is, and what revisions it has | where that component runs, or which release |
| instance | which mind, workspace or model it belongs to | which machine or folder holds it |
| kind, identifier | the authority's own name for it, unchanged | anything another component may interpret |
| revision | one immutable revision | that it is the latest, or that `3` is later than `2` |

Leave the instance out only where the identifier means the same everywhere, as a passage of scripture does. A mind keeps its instance when it is backed up, restored or moved. If the instance was simply not recorded, the reference stays valid but incomplete. Whoever knows where it was written can complete it with `within(instance)`.

**A reference is not a location.** The host that runs the components knows where each one is, and keeps that map to itself.

**A reference is not permission.** Reading one touches nothing. The authority decides who may read what it names, each time it is asked.

## Who uses which names

Each authority decides its own kinds. These are the ones in use or demonstrated, and the list is not closed.

| Authority | Instance | Examples |
|---|---|---|
| `abigail` | the mind | `abigail:mind-3f9a21c4/memory/u-3bdb…@2`, `…/question/agenda:cbo:17`, `…/enquiry/rq…` |
| `jethro` | the mind or workspace | `jethro:mind-3f9a21c4/task/task-0f31…@3` |
| `mahalath` | the mind | `mahalath:mind-3f9a21c4/meaning/abide@1` |
| `deborah` | none | `deborah/process/reply-to-a-reviewer@7`, `deborah/definition/<sha256>` |
| `tirzah` | the ledger instance | `tirzah:shared-memory/source/field-notes@4` |
| `scl` | the model | `scl:jethro/requirement/requirement-stable-task-identity` |
| `ed` | none | `ed/passage/John.15.4` |

A component that keeps its records in Tirzah still owns them. A memory in Abigail's record log is `abigail:…`. Use `tirzah:` for what Tirzah itself is asked for.

## Earlier forms

| Form | Used by | Read | Write back |
|---|---|---|---|
| `service:mind/kind/id@revision` | Abigail M3.7 | already canonical | – |
| `owner:kind:identifier@revision` | Jethro 0.4 | `Reference.from_colon(text, instance=…)` | `to_colon()` |
| `model::record` | SCL | `Reference.from_scl(text, kind)` | `to_scl()` |
| `[kind, key, revision]` | Tirzah consumer contract | `Reference.from_triple(value, authority=…, instance=…)` | `to_triple()` |

Two things to know when converting:

- The colon form never recorded a mind. Without one, `from_colon` leaves it unstated. Writing back is refused when the earlier form cannot say everything the reference says.
- Abigail's own pattern also accepts a bare `%`. Here `%` is written `%25`. No identifier Abigail generates holds one.

`Reference.parse` reads only the canonical text. It does not try the earlier forms, because a caller should know which one it holds.

## Changes to this contract

`v1` keeps its grammar and the meaning of every part. A form that would read differently is a new contract with a new name, and both can be told apart by the `contract` field of the JSON form.
