# Noodle Demo

A small demo project driven by a Noodle cook session — an autonomous coding agent that schedules work from a backlog and executes each item in an isolated git worktree.

This repo is the demo's working surface: it holds the backlog, a sample CLI command, and the backlog adapters Noodle calls to read and update that backlog.

## What's here

### `bin/hello-world`

A minimal CLI command. Run it with:

```sh
./bin/hello-world
```

It prints `Hello from Noodle`.

### `adapters/`

Shell scripts that manage `todos.md` on Noodle's behalf. They are registered in `.noodle.toml` under `[adapters.backlog]`:

- **`backlog-sync`** — parses `todos.md` into JSON objects (id, title, status, section, tags, estimate, plan) so Noodle can read the backlog.
- **`backlog-add`** — appends a new backlog item, then auto-commits `todos.md`.
- **`backlog-done`** — marks an item complete, then auto-commits `todos.md`.
- **`backlog-edit`** — edits an existing item, then auto-commits `todos.md`.

`backlog-add`, `backlog-done`, and `backlog-edit` are thin wrappers around their `.orig` counterparts; the wrapper layer commits `todos.md` after each change so the root checkout stays clean for Noodle's merge queue.

### `todos.md`

The backlog. Items are Markdown checkboxes grouped under `##` sections. Noodle turns each unchecked item into an execute-stage order; checking one off (`[x]`) marks it done.

## Configuration

`.noodle.toml` configures the cook session: routing (provider/model), skill paths, agent shims, and the backlog adapter scripts.
