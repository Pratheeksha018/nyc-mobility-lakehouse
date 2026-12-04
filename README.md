# NYC Mobility Lakehouse

A batch data lakehouse on AWS built from NYC taxi trip data, deployed with Terraform and GitHub Actions.

**Goal:** show cloud data engineering skills (S3, Glue, Athena, Iceberg, Step Functions, Terraform, CI/CD) built on top of my real experience in data migration and validation.

**Status:** Day 2 of a 21-day sprint is complete. AWS services start on Day 4.

## Planned architecture

```
TLC monthly files -> Lambda -> S3 bronze (raw)
                            -> Glue (PySpark) -> S3 silver (clean Iceberg) + quarantine table
                                              -> Athena CTAS -> S3 gold (business tables)
Step Functions runs the chain, CloudWatch monitors it, Terraform + GitHub Actions deploy it.
```

Out of scope for now (planned as next steps): Redshift, dbt, DMS/CDC, Flink, Lake Formation, QuickSight.

## Progress log

| Day | Topic | Status |
|---|---|---|
| 1 | Account safety, tools, repo | Done |
| 2 | Python and Pandas on one month of taxi data | Done |
| 3 | SQL with DuckDB | Next |

---

## Day 1: Setup

**What I did:**
1. Created an AWS account, turned on MFA for the root user, and stopped using root for daily work.
2. Set an AWS Budget with email alerts so cost surprises cannot happen.
3. Installed Git, Python and AWS CLI.
4. Created this GitHub repository and made the first commit.

**Why:** Real teams treat an AWS account like production from the first day. A budget alert and MFA are the first things an interviewer checks. A Git repo from day one makes the commit history show steady progress.

---

## Day 2: Explore one month of NYC taxi data with Pandas

**Goal:** load January 2024 yellow taxi data on my laptop, answer 3 questions, and commit the work through a branch and pull request.

### Commands used and why

| Command | Why I used it |
|---|---|
| `git status` | Shows which branch I am on and which files changed. I run it before every commit. |
| `git checkout -b feat/explore-taxi-data` | Creates a new branch and switches to it. Work goes on a feature branch, never directly on `main`, so `main` always stays clean. |
| `python3 --version` | Confirms Python is installed. On a Mac the command is `python3`, not `python`. |
| `python3 -m venv .venv` | Creates a virtual environment so this project's packages stay separate from the rest of the laptop. |
| `source .venv/bin/activate` | Turns the environment on. `(.venv)` appears at the start of the terminal line. |
| `pip install pandas pyarrow duckdb` | Installs the libraries: `pandas` for tables, `pyarrow` so Pandas can read Parquet, `duckdb` for SQL on files (Day 3). |
| `pip list` | Confirms the packages were installed. |
| `pip freeze > requirements.txt` | Saves the exact package versions so anyone can recreate the setup with `pip install -r requirements.txt`. |
| `mkdir data scripts sql` | Creates folders: `data/` for downloaded files, `scripts/` for Python, `sql/` for queries. |
| `printf ".venv/\ndata/\n*.parquet\n.terraform/\n*.tfstate\n.env\n" > .gitignore` | Tells Git to ignore the virtual environment, large data files, Terraform state and secrets. Git is for code, not data or keys. |
| `curl -o data/yellow_2024-01.parquet <TLC url>` | Downloads one month of public NYC taxi data (about 48 MB). |
| `ls -lh data/` | Checks the file size to confirm the download worked. |
| `python -c "import pandas as pd; ..."` | A quick look at the data: 2,964,624 rows and 19 columns. |
| `python3 scripts/explore.py` | Runs the analysis script. |
| `git add <files>` | Chooses which files go into the next commit. I name files explicitly so `data/` and `.venv/` never get added by accident. |
| `git commit -m "feat: ..."` | Saves a snapshot with a message. I use Conventional Commit prefixes (`feat:`, `fix:`, `docs:`). |
| `git push -u origin <branch>` | Uploads the branch to GitHub and remembers it for future pushes. |
| Pull request on GitHub, then **Merge** | Shows the change in review form and merges it into `main`. This is how changes reach production in real teams. |
| `git checkout main` then `git pull` | Goes back to `main` and downloads the merged changes. |
| `git config --global user.name` / `user.email` | Sets my commit identity so GitHub links commits to my profile. |

### The analysis (`scripts/explore.py`)

| Question | Method | Result |
|---|---|---|
| Size of the data | `df.shape` | 2,964,624 rows, 19 columns |
| Q1: average fare and tip by hour | `groupby` on pickup hour | Fares jump at 4 to 5 am (about $22 to $27 versus $17 to $19 in the day), likely long airport trips |
| Q2: busiest pickup zones | `value_counts` on `PULocationID` | Zones 132, 161 and 237 are the top three (145,240, 143,471 and 142,708 trips) |
| Q3: bad rows | Filter: fare <= 0, distance <= 0, or dropoff before pickup | 95,022 bad rows, 3.21% of the data |

**Why Q3 matters:** about 1 in 31 trips is bad. In the pipeline I will not delete these rows. They go to a quarantine table with a reason code, so data loss is visible and auditable. This is the same reconciliation mindset I use in migration work.

### Problems I hit and how I fixed them

| Problem | Cause | Fix |
|---|---|---|
| `zsh: command not found: python` | On macOS the command is `python3` | Used `python3` to create the venv. Inside the venv, `python` and `pip` work. |
| `upstream is gone` warning | The GitHub repo had no `main` branch yet, because the Day 1 push never arrived | Ran `git push -u origin main` |
| `Password authentication is not supported` | GitHub no longer accepts account passwords for Git | Created a personal access token (classic, `repo` scope) at GitHub Settings > Developer settings, and pasted it in the password prompt |
| Token pasted into a chat by mistake | Mistake | Deleted it at github.com/settings/tokens and created a new one. **Lesson: treat tokens like passwords and never share them.** |
| Terminal stuck at `quote>` | A stray quote character was pasted, so the shell waited for a closing quote | Pressed Ctrl+C. Lesson: paste one command at a time. |
| Commit warned about an automatic identity | Git guessed name and email from the laptop hostname | Set `user.name` and `user.email` with `git config --global` |
| `git pull` said "Already up to date" after pushing a branch | The pull request was not merged yet, so `main` had no new changes | Created and merged the PR on GitHub, then ran `git pull` on `main` |

### What I learned (Day 2)

- Why work happens on branches and merges through pull requests.
- Why a virtual environment and `requirements.txt` make a project reproducible.
- Why data files and secrets stay out of Git (`.gitignore`).
- How to explore a dataset quickly and find data quality problems before building a pipeline.

---

## Repository layout

```
nyc-mobility-lakehouse/
  data/              # downloaded files (ignored by Git)
  docs/              # learning notes, later the architecture diagram
  scripts/           # Python scripts (explore.py)
  sql/               # SQL queries (Day 3)
  requirements.txt   # Python package versions
  README.md
```

## How to run what exists so far

```bash
git clone https://github.com/Pratheeksha018/nyc-mobility-lakehouse.git
cd nyc-mobility-lakehouse
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data
curl -o data/yellow_2024-01.parquet https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet
python scripts/explore.py
```

If the download link has changed, get the January 2024 yellow taxi file from the NYC TLC "Trip Record Data" page.

## Next

- **Day 3:** the same questions in SQL with DuckDB (GROUP BY, JOIN, window functions).
- **Day 4:** S3 and IAM basics.
- **Day 5:** Athena over the file in S3, compared with the laptop results.
