---
name: "job-apply-setup"
description: "One-time configure phase for the job-apply kit: interviews the new user, builds their profile, resume facts, answer bank, settings and resume presets in their own private repo. Use for /job-apply-setup, and whenever profile.md still says SETUP_REQUIRED."
---

# Job Apply: Setup (configure phase)

This kit applies to jobs for whoever owns it. Nothing about the applicant is built in: this skill gathers every fact from the user, writes it into **their own private repo**, and only then do `/job-apply-handshake`, `/job-apply-linkedin` and `/job-apply` work. Run it once per person, and again whenever something changes (new resume, new target roles).

**Truth rule:** write only what the user tells you or what is in their resume. Never invent a skill, number, employer, date or answer. A field you don't know stays `TODO`; the other skills queue jobs that need it instead of guessing.

**Privacy rule:** the user's details live only in their private repo. Never put them in the skill files, in a public repo, or in a message to anyone else. Never store an SSN, password, or card or bank numbers, even if offered.

## Step 1: Get the repo
1. Ask the user (AskUserQuestion or plain text) for their repo as `owner/name`. It must be a **private** repo they created from the job-apply-kit template ("Use this template", visibility Private). If they don't have one yet, tell them to create it first and wait.
2. If `/home/claude/job-applications` already exists, `git pull` and work there. Otherwise call `add_repo` (access push), then clone it to `/home/claude/job-applications` as the result says (form uploads only work from under /home/claude).
3. Read `profile.md`. If it has no `SETUP_REQUIRED` line, setup was done before: ask whether they want to update something specific and only redo that part.
4. Check `which pdflatex`. If missing, say resume builds will fall back to the preset PDFs and keep going.

## Step 2: Interview (4 rounds, short)
Use AskUserQuestion for choices and plain questions for free text. Skip anything the resume already answers, and confirm instead of re-asking. Keep each round to one message.

**Round A: who and where.** Legal name (first, last, preferred), application email, the email their Handshake/LinkedIn accounts use, phone, home address (city/state/zip), LinkedIn, GitHub, portfolio (or none).

**Round B: school and work authorization.** School, degree, start, expected graduation, GPA, honors, current employer or school, Handshake transcript name (or none). Authorized to work in the US? Do they ever need sponsorship, and if so which visa types (F-1/OPT/CPT/STEM OPT, H-1B, other)? Turn it into an explicit rule for the three cases in `profile.md` (question names F-1/OPT/CPT; names only H-1B; names no visa type). Only write rules the user stated.

**Round C: what they want.** Job types (internship, new grad, full-time), role families, graduation or start dates, locations (willing to relocate? remote?), must-avoid things, salary answer rule, earliest start date, internship window. Searches to run (propose 6 to 8 from their roles, user confirms). Whether to answer demographic questions (default: decline all; if they choose to answer, record exactly what they say). Writing rules for answers (for example banned punctuation or tone). Are Handshake and LinkedIn signed in on Chrome? Is the Claude Chrome extension allowed on all sites?

**Round D: safety defaults.** Set `submit_mode: review` (stop before the final submit button) for the first runs. Tell them they can change it to `auto` in `settings.md` after they trust the output.

## Step 3: Resume facts
1. Ask them to attach their current resume (PDF or docx) and, optionally, a transcript. Read it with the right skill/tool.
2. Build `resume/master.json` from it (copy the structure of the placeholder file): `name`, `contact`, `summaries` (one per preset, 1 to 2 sentences, built only from facts below), `education`, `experience` (each with an `id`, and bullets with `id`, `tags`, `text`), `projects` (same shape), `skills` (groups of lists). Keep wording close to their resume. Ask for anything that looks missing (metrics, dates) but never make up numbers.
3. Show them a short summary of what you extracted and let them correct it. Save `resume/original_resume.pdf` (their resume) as the fallback, and `resume/transcript.pdf` if they gave one.
4. Presets: pick 2 to 4 role families from their targets (for example fullstack, frontend, mobile, data, backend). For each, write `resume/presets/<key>.json` (a selection: summary key, best bullets per job, projects, `skills_first`; format in `resume/example_selection.json` and the top of `tools/build_resume.py`), then build `python3 tools/build_resume.py resume/master.json resume/presets/<Full_Name>_Resume_<key>.pdf resume/presets/<key>.json`. Exit 2 means too long: drop the weakest bullet. Fix until all build to one page. Record the keys and file names under "Resume presets" in `settings.md`.
5. If LaTeX is missing, skip the builds, tell the user, and use their original resume everywhere.

## Step 4: Write the files
Replace every `TODO` the user answered; leave `TODO` for what they didn't. Do not touch the structure, since the other skills read these sections by name.
- `profile.md`: from rounds A to C. Delete the `SETUP_REQUIRED` line only at the very end (Step 6). The years-of-experience table comes from their resume (ask when unclear); the Writing style section from round C.
- `profile.json` (for the form filler): keys `first,last,full,preferred,email,phone,linkedin,github,portfolio,city,location,zip,school,degree,major,gpa,grad,company` (see `profile.example.json`). Then run `python3 tools/make_fill_form.py`.
- `qualifications.md`: target roles, strongest areas, experience summary (short, from master.json), skip rules adjusted to their situation (for example drop the Master's/PhD rule if they have one), locations.
- `settings.md`: location order, searches, resume presets, `submit_mode: review`. Update the Simplify list URL year if their target year differs.
- `answers.md`: draft each section (why this company bridges per role family, why you, AI tools, challenge, teamwork, code sample, cover letter body) from their real projects and jobs in master.json, in their voice and writing rules. **Show the drafts and get the user's OK on each answer** before saving, because these get sent under their name.
- `contact` in `resume/master.json` must match `profile.md`.
- `README.md`: replace the title and intro paragraph with "# Job Applications" plus one line saying it's their private search repo. Keep the BIG and STATS marker comments.

## Step 5: Dry run
1. `python3 tools/build_cover_letter.py resume/master.json tools/example_letter.json /tmp/letter_test.pdf` and `python3 tools/update_stats.py` must both work.
2. Tell the user how to try it safely:
   - `/job-apply-handshake scout 5` (finds jobs only, applies to nothing), then
   - `/job-apply-handshake external 2` in review mode (stops before the submit button).
3. Remind them to start each run in a fresh chat, keep Chrome open and signed in, and that LinkedIn's terms ban automation, so keep LinkedIn runs light.

## Step 6: Finish
Remove the `SETUP_REQUIRED` line from `profile.md`, then `git add -A && git commit -m "Configure job-apply kit" && git push` (if rejected: `git pull --rebase`, push again). Summarize in a few lines: what was filled, what is still `TODO` (with why it matters), submit_mode, and the exact first command to run.
