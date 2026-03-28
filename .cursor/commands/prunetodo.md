# prunetodo

Move **completed** items from the project TODO list into **DONE**, without rewriting prose. Assume default paths **`docs/TODO.md`** → **`docs/DONE.md`** unless the user’s message specifies other files.

## What counts as completed

- Any bullet or line that is **marked done**, including:
  - `- [x] ...` or indented `- [x] ...` (Markdown task checkbox, checked).
  - A **strikethrough** line: `~~- ...~~` or `~~...~~` (treat as completed / explicitly dropped).
- **Nested lists:** If only **some** sub-bullets under a parent are `[x]`, move **only** those lines (and their own sub-bullets if they are part of the completed chunk) to DONE. Leave the parent heading/bullet in TODO if anything under it is still open. If **every** child under a parent is completed, move the **whole** group (parent + children) to DONE.
- Do **not** move items that have no `[x]` and no strikethrough unless the user explicitly says to treat them as done.

## DONE file (growing log, newest first)

- **`docs/DONE.md`** is a chronological log: **new** completions are always inserted **at the top** of the file (below the document title), so older entries stay lower on the page.
- If the file does not exist, create it with a single top-level title only, e.g. `# Completed (from TODO)` — no date heading until the first prune adds one.
- For each run, use **today’s date** as a **second-level heading** in **`dd/mm/yyyy`** form (e.g. `## 28/03/2026`). Use the actual calendar date when the command runs (from the user message if they specify a date for testing; otherwise **today**).
- **Insert** the newly moved block **immediately under** `# Completed (from TODO)`:
  - If a `## dd/mm/yyyy` heading for **today** already exists, put the **new** moved block at the **top** of that section (directly under the `##` line, before any bullets already there from earlier today).
  - If today’s heading does **not** exist yet, insert `## dd/mm/yyyy`, then the moved items, then a blank line, then the **previous** file body (all older `##` sections and their content, in order — unchanged except for being pushed down).
- Do **not** use `---` between date sections unless needed for clarity; rely on `##` headings and blank lines.
- Moved text should keep the **same** indentation, list markers, links, and inner structure as in TODO (avoid turning moved blocks into `#` titles that would break the log — keep moved content as bullets / `###` at most if the source used that).

## TODO file

- Remove only what was moved. **Do not** rephrase or “clean up” remaining bullets beyond removing completed lines/sections.
- Preserve spacing and structure for what stays (blank lines between groups, `# "Features"` sections, etc.).

## Execution

1. Read `docs/TODO.md` (and `docs/DONE.md` if present).
2. Identify completed items per the rules above.
3. Update `docs/DONE.md` (prepend under `#` with `## dd/mm/yyyy` per **DONE file** rules) and `docs/TODO.md` accordingly.
4. Summarize briefly what moved (counts or section names), no long essay.

If there is **nothing** to move, say so and do not edit files.
