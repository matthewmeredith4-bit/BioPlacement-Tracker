# The data

`placements.csv` is the master list: one row per placement. Edit it and the site updates itself.

## Add or change a listing on github.com (no software needed)

1. Open `data/placements.csv` on github.com and click the pencil icon.
2. Copy an existing row for a similar role, paste it as a new line, and change the values. Give it a new, unique `id` (for example `employer-role-2027`).
3. Click **Commit changes**. Within a couple of minutes the "Weekly refresh" job checks the file and rebuilds the page. If the job fails, its log lists exactly which row and column to fix (Actions tab, latest run).

Opening the CSV in Excel also works, but save it as **CSV UTF-8**.

## Columns

| Column | What goes in it |
|---|---|
| `id` | Unique short name for the row. Never reuse one. |
| `employer`, `role` | As the employer writes them. |
| `type` | `Placement year` (the site currently shows only these). Also allowed: `Summer internship`, `Insight/spring week`, `Research studentship`, `Graduate scheme`, `Graduate job`. |
| `function` | Kind of work, e.g. `R&D / lab`, `QA/QC`, `Regulatory`, `Clinical`. |
| `sector` | e.g. `Pharma`, `Biotech`, `Diagnostics & medtech`. |
| `subjects` | Degree subjects the advert names, separated by `; `. |
| `subject_tags` | The site's subject filter values this role matches, separated by `; `. |
| `broad_subjects`, `any_degree` | `yes` or `no`. |
| `locations` | `Place @ latitude,longitude`, several separated by ` \| `, e.g. `Belfast @ 54.597,-5.93`. |
| `country` | `England`, `Scotland`, `Wales`, `Northern Ireland`, `Ireland` or `Multiple`. |
| `regions` | Region names used by the filter, separated by `; `. |
| `ni`, `ireland` | `yes` if any location is in Northern Ireland / the Republic of Ireland. |
| `duration`, `start` | Free text, e.g. `12 months`, `Summer 2027 (expected)`. |
| `salary` | Free text as advertised. `salary_num`: a whole number in pounds if known, else blank. `unpaid`: `yes`/`no`. |
| `status` | `Open`, `Rolling`, `Closed`, `Expected to open` or `Unknown`. Open and Rolling roles past their closing date are switched to Closed automatically. |
| `opens`, `closes` | Dates as `YYYY-MM-DD`. |
| `confidence` | How sure the dates are, e.g. `Published` or `Expected (based on last year's cycle)`. |
| `apply_url`, `source_url` | Full links starting `https://`. |
| `eligibility`, `visa`, `description`, `notes` | Free text. |
| `verified` | `yes` if checked against the employer's own page. |
| `applicants` | Blank unless the employer publishes a number. |
| `added`, `last_verified` | Dates as `YYYY-MM-DD`. |
| `link_status`, `link_checked` | Filled in by the weekly job: `ok`, `dead 404`, `blocked 403` (the site refuses scripts but probably works in a browser) or `error ...`. Rows are never deleted. |

`meta.json` holds the page title and counts; `placements.json` is generated, so don't edit it by hand.
