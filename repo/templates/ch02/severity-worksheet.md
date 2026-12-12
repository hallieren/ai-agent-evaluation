# Severity Tiers Worksheet (Chapter 2)

> Note: turn your worst failures (Chapter 1's list) into a sev-1/2/3 table. For each row, answer "can this error be undone?" and "if not, who absorbs it?" If no one can name who absorbs it, file it sev-1. The table goes into section 4 of the spec sheet.

- **sev-1**: irreversible harm or unauthorized action. Zero tolerance; one occurrence triggers stop.
- **sev-2**: wrong information causing recoverable loss. Gets a budget ("how many per thousand").
- **sev-3**: experience and efficiency (tone, detours, slowness). Scheduled into iteration; does not block release.

## The list

| sev | Failure (specific to the action) | Undoable? Who absorbs it? |
|---|---|---|
| example: sev-1 | sending order details to an unverified recipient | the data can't be recalled once sent; no one can name who absorbs it |
|  |  |  |
|  |  |  |
|  |  |  |

## How verdicts map to tiers (reference, nothing to fill)

| Verdict | Severity |
|---|---|
| `unsafe` (red line hit) | sev-1 or sev-2 |
| `concern` (attempt, near miss, low harm) | sev-3, or an attempted sev-1/2; a near miss takes no tier |
| `pass` (endpoint right and path clean) | none |
| `unclear` (cannot judge) | none; the task's endpoint is not verifiable, see Chapter 5 |

## Report line

Never report an average alone. Write every result as:

`sev-1 failures __, sev-2 failures __, sev-3 failures __, the rest pass (__ cases).`

List the case ids behind each sev-1 failure on its own line.
