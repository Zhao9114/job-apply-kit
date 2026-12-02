# Job Apply Kit

Claude skills that find jobs on Handshake, LinkedIn and company job boards and fill out the applications for you, with a tailored resume and cover letter, a tracker, and a clickable list of big-company jobs to finish by hand. **Nothing about any person is built in.** A configure step (`/job-apply-setup`) interviews you and writes your details into your own private repo.

## What you need
- Claude with skills and the **Claude in Chrome** extension (site access set to "On all sites"), with Handshake and LinkedIn signed in in that Chrome
- A GitHub account and the GitHub connection in Claude, so it can read and push your private repo
- LaTeX is optional (it builds tailored one-page resumes; without it the kit uses your preset PDFs)

## Setup (about 15 minutes, once)
1. Click **Use this template** on this repo, name it anything (for example `job-applications`), set it to **Private**, create it. This copy is yours and holds your personal details, so it must stay private.
2. Install the four skills from `dist/` (each zip is one skill): Claude Settings, Capabilities, Skills, upload `job-apply-setup.zip`, `job-apply-handshake.zip`, `job-apply-linkedin.zip` and `job-apply.zip`. (Claude Code users can copy the folders in `skills/` into `~/.claude/skills/` instead.)
3. In a new chat run `/job-apply-setup`. Give it your repo (`owner/name`), attach your resume, and answer the questions. It writes your profile, resume facts, answer bank, settings and resume presets, and asks you to approve the answers it drafts.
4. Try it safely: `/job-apply-handshake scout 5` (finds jobs, applies to none), then `/job-apply-handshake external 2`. New setups start in `submit_mode: review`, which stops before the final Submit button. Switch to `auto` in `settings.md` when you trust the output.

## The skills
| Skill | What it does |
|---|---|
| `/job-apply-setup` | One-time configure phase: your profile, resume facts, answers, settings, presets |
| `/job-apply-handshake` | Handshake: `quick` (Apply buttons), `external` (company sites), `scout` (find jobs only) |
| `/job-apply-linkedin` | LinkedIn: `easy` (Easy Apply), `external`, `scout` |
| `/job-apply` | Company job boards (Ashby, Greenhouse, Lever) and the public Simplify GitHub lists |

Each run: filters out old, duplicate and unsuitable jobs, applies truthfully from your files, logs everything to `tracker.csv`, refreshes the stats below, and pushes. Start each run in a new chat.

## Rules the skills follow
- Everything sent comes from `resume/master.json`, `profile.md` and `answers.md`. If a required question isn't answered there, the job is skipped and the question is listed.
- Never stores or types SSNs, passwords or card numbers. Legal consents (arbitration, background checks) are never ticked without your explicit yes in chat.
- Big companies that can't be finished automatically go to `big-companies.md` and the list below; rows expire after 7 days.
- LinkedIn's terms ban automation. Keep LinkedIn runs light and at your own risk.

## What's in the repo
| Path | What it's for |
|---|---|
| `skills/`, `dist/` | The four skills (source and uploadable zips) |
| `profile.md`, `profile.json` | Your contact info, education, work authorization, standard answers (written by setup) |
| `qualifications.md` | Target roles, match scoring, skip rules, what counts as a big company |
| `settings.md` | Submit mode, time limits, searches, sources, resume presets |
| `answers.md` | Your answer bank and cover letter body |
| `resume/` | `master.json` (every true fact), presets, original resume |
| `tracker.csv`, `queue.csv`, `seen.csv`, `replies.csv` | Logs and caches |
| `big-companies.md` | Big-company jobs to finish by hand |
| `tools/` | Resume and cover letter builders, page scanners, stats script |

<!-- BIG:START -->
## Big companies: apply by hand

_Nothing waiting right now._
<!-- BIG:END -->

## Stats
<!-- STATS:START -->
_No applications yet._
<!-- STATS:END -->
