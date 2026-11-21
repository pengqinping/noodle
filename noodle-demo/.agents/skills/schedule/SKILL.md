---
name: schedule
description: Reads backlog and produces work orders for the loop.
schedule: "When orders are empty or after backlog changes"
---

# Schedule

Read `todos.md` for backlog items. Write `.noodle/orders-next.json` with orders for each unchecked item.

Each order has a single execute stage:

```json
{
  "orders": [
    {
      "id": "1",
      "title": "the backlog item title",
      "rationale": "unchecked backlog item ready for work",
      "stages": [
        {
          "do": "execute",
          "with": "claude",
          "model": "glm-4.7",
          "runtime": "process"
        }
      ]
    }
  ]
}
```

When no unchecked items remain, write `{"orders": []}`.

## Constraints

- An order may ONLY contain these top-level fields: `id`, `title`, `rationale`, `plan`, `stages`.
- NEVER put `extra_prompt`, `prompt`, `do`, `with`, `model`, or `runtime` at the order top level. Stage fields belong inside each stage object only.
- Optional guidance for the cook goes inside a stage as `"extra_prompt": "<instructions>"` (max ~1000 chars).
