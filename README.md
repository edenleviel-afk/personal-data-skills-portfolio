# Personal Data & Skills Portfolio

An interactive dashboard that helps employers decide whether there is a fit for their role. It is available in Hebrew and English.

- **The story:** four roles and the thread that connects them.
- **Skills:** a map of micro-skills, each with a level and the evidence behind it.
- **Projects:** open a project to see its steps, tests, open items and skills.
- **Fit check:** pick a role, change its requirements, and see a fit score with the gaps.
- **How it works:** the rating rules and the SQL.

## Run

```bash
pip install -r requirements.txt
```

```bash
streamlit run app.py
```

## Structure

| Path | Content |
|---|---|
| `data/*.csv` | All content: roles, achievements, projects, skills, evidence, target roles |
| `sql/schema.sql` | Tables and constraints |
| `sql/views.sql` | Skill rating rules |
| `sql/queries/` | Queries used by the dashboard, including the fit score |
| `db.py` | Loads the CSV files into SQLite and runs the queries |
| `app.py` | Streamlit interface |
| `inbox.py`, `google/inbox.gs` | Message form and anonymous view counts, stored in a private Google Sheet |
| `charts.py` | Example charts for the report projects, with simulated data |
| `tests/` | Checks of the rating rules and the fit score (`pytest`) |

## Update content

Edit the CSV files and save them as "CSV UTF-8". Levels are not typed in. They follow from `declared` in `skills.csv` and the rows in `evidence.csv`, by the rules in `sql/views.sql`.

- **Micro-skill:** a row in `skills.csv` with a `parent_id`. The parent has no `declared` value, and its level is the average of its micro-skills.
- **Evidence:** `depth` is `core` when the skill was the heart of the work, otherwise `support`.
- **Course finished:** in `education.csv`, set `status` to `completed` and clear `expected_end`. The linked skills rise by two points.
- **Project steps:** `project_details.csv`, with `kind` as `step`, `check` or `open`.

## Link for a specific employer

Add `?role=` to open the fit check on a role, and `&lang=en` for English: `?role=data_analyst&lang=en`.
The role ids are in `data/target_roles.csv`.
Add `?project=` to open one project: `?project=grants`.

## Contact details

This repository is public, so contact details are not stored in it. Add them in the Streamlit secrets:

```toml
[contact]
email = "..."
linkedin = "https://..."

[inbox]
url = "https://script.google.com/macros/s/.../exec"
```

## Messages and view counts

Without `[inbox]` the message form is hidden and nothing is counted. To turn it on:

1. Create a Google Sheet, open Extensions > Apps Script and paste `google/inbox.gs`.
2. Run `setup` once and approve access.
3. Deploy > New deployment > Web app, with "Execute as: Me" and "Who has access: Anyone".
4. Put the address in the secrets as shown above.

Add `?src=` to a link to see where visits come from, for example `?src=linkedin`. Use `?src=me` for your own visits, which the summary leaves out.

Built with AI tools.
