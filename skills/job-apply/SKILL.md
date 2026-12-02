---
name: "job-apply"
description: "Run the user's job application session from job boards (Ashby, Greenhouse, Lever web search) and the Simplify GitHub lists; for Handshake or LinkedIn use /job-apply-handshake or /job-apply-linkedin. Use for /job-apply."
---

# Job Apply

Run one job application session for the applicant described in `profile.md`. The goal is high volume of quality applications: send as many as possible in the time available, each one accurate and true to the applicant's real background. Companies filter on their end, so lean toward applying. Every application goes out under the user's name, so never trade accuracy for volume.

**Targets:** see `qualifications.md`.

**Scope:** this skill now covers web search on job boards (Ashby, Greenhouse, Lever) and the Simplify GitHub lists. For Handshake use `/job-apply-handshake`, for LinkedIn use `/job-apply-linkedin`; skip those two sources here.

## The job repo

Files live in the applicant's own private job repo (made from the job-apply-kit template and configured by `/job-apply-setup`). If `/home/claude/job-applications` already exists, `git pull` and work from it. Otherwise ask once for the repo (`owner/name`), call `add_repo` (access push), then clone it to `/home/claude/job-applications` as add_repo's result says (uploads to forms only work from under /home/claude). Work from that folder. Also in the repo: `answers.md` (answer bank and cover letter body), `queue.csv` (jobs found by scout runs), `resume/presets/` (the preset PDFs and keys are listed under Resume presets in `settings.md`), `tools/fill_form.js` (fills standard fields on Ashby/Greenhouse/Lever), `tools/update_stats.py` (README stats).

| File | What it's for |
|---|---|
| `profile.md` | Contact info, links, education, GPA, work authorization and sponsorship rules, demographic answers, standard answers |
| `qualifications.md` | Target roles, strongest areas, the match scoring guide, skip rules |
| `settings.md` | submit_mode, time limits, job age limit, min_match, and sources with search terms |
| `resume/master.json` | Every true fact for the resume. Tailored resumes can only pick from it. |
| `resume/example_selection.json` | Example of a resume selection |
| `tools/build_resume.py` | Builds a one-page LaTeX resume PDF (plus .tex) |
| `tools/build_cover_letter.py` | Builds a one-page LaTeX cover letter PDF (plus .tex) with the same header |
| `tools/example_letter.json` | Example of a cover letter input |
| `resume/original_resume.pdf` | Fallback if LaTeX isn't available |
| `tracker.csv` | Every job handled so far |
| `resumes/`, `cover-letters/` | Output for each application |

Read `profile.md`, `qualifications.md`, `settings.md` and `tracker.csv` before starting. Follow them over this skill if they disagree, since they're the applicant's latest word. If a TODO field in `profile.md` is required by a form, queue that application instead of guessing.

## Setup

0. **Setup gate.** Read `profile.md`. If it is missing or still contains `SETUP_REQUIRED` (or a required field is `TODO`), stop and tell the user to run `/job-apply-setup` first. Do not guess an applicant's details.
1. **Start the clock.** Get the current time and note it as the session start.
2. **Open the browser.** Load the Claude in Chrome skill and its tools in one go, and check the open tabs. Handshake and LinkedIn are already open and signed in, so use those tabs. Open new tabs for company sites.
3. **Check the builders.** In the cloned repo, test once with `python3 tools/build_resume.py resume/master.json /tmp/test.pdf`. If it exits 3 (no LaTeX), use the preset PDFs in `resume/presets/` (keys listed in `settings.md`) for every application this session and say so in the summary.

**Cheaper paths:** resumes for matches below 90 use the closest preset in `resume/presets/` with no build; only 90+ get a tailored build starting from that preset's json. Cover letters and custom answers start from `answers.md`. On Ashby, Greenhouse and Lever, paste `tools/fill_form.js` into javascript_tool before filling the rest by hand.

## Keep usage low

Run about 30 minutes per chat, then start a new chat for the next run, since a long chat makes every step cost more. Reading web pages is the biggest cost in a run, so read as little as each step needs:
- **Search pages:** read the results list as text once, then pick 5 to 8 jobs from it before searching again. Don't re-read the whole results page after every application.
- **Postings and forms:** prefer finding specific elements (the Apply button, the required fields) over reading the whole page as text. Read full text only for a posting you'll tailor a resume for, or a form you're about to fill.
- **Screenshots:** take them at half size, and only to check a dialog or confirm a submission. After submitting, look for the "Applied on" banner instead of taking a full screenshot.
- **Tool loading:** load every browser tool you need in one call at the start.
- **Logging:** write tracker rows in batches of 3 to 5, not one call per job.

## Step 1: Find jobs

Use the sources in `settings.md`, in order:
- **Handshake:** search inside the open app with the listed searches and filters.
- **LinkedIn:** search inside the open app, a handful of searches per run, at a normal human pace (filters: past week; location order per `settings.md`). Add `f_AL=true` to the search URL to show only Easy Apply jobs. LinkedIn's terms ban automation and the user's account matters, so keep it light.
  - **Easy Apply is allowed**, up to about 15 per session (or the cap in `settings.md`). Use the resume already saved on LinkedIn unless the form lets you upload one, then upload the tailored resume. Answer screening questions from `profile.md`; for years of experience use the table in `profile.md` ("Work only" column when the question says work, professional or industry, otherwise "Total"). LinkedIn prefills answers (for example it pre-selects Yes on "completed a Bachelor's"), so check every prefilled answer on each page against `profile.md` before Next. Easy Apply sends from the LinkedIn account email ; that's expected, don't change it. Multi-page forms can jump ahead or put Submit where Back was, so take a fresh screenshot before every click in the dialog and never click from an old screenshot's coordinates. If a question can't be answered truthfully from the files, discard the draft and skip the job. Confirm the "Application sent" message before logging.
  - **Non-Easy-Apply jobs:** click Apply, follow it to the company's careers page, and handle it as an external job (Step 3).
- **Web search:** search company job boards for fresh postings matching the target roles. Search Ashby (`site:jobs.ashbyhq.com`), Greenhouse (`site:job-boards.greenhouse.io`) and Lever (`site:jobs.lever.co`) first, since their forms need no account and take about 4 minutes. Many results are last cycle's (Summer 2026) postings, so check the term and posted date before opening one.
- **Handshake searches that work:** sort by relevance, not newest. Use the Searches list in `settings.md`. The "Similar Jobs" list under a posting is a quick source too, but skip anything already marked "Applied".
- **GitHub lists:** read the Simplify repos in `settings.md` and take postings added in the last 14 days.
- **Gmail alerts:** only if Gmail is connected.

For each job, note the title, company, link, source and posted date.

**Skip handled jobs before opening them.** Check each result's link (and company + title) with one `grep -F -f` against `tracker.csv` before opening anything, and drop matches without visiting them. If more than about 60% of a search's results are already in the tracker or older than 14 days, or fewer than 3 are left, change the query (another role title, another board, a different `site:` filter or term) instead of paging deeper. Stop a source when 3 queries in a row come back mostly handled.

## Step 2: Filter and score

1. Drop anything already in `tracker.csv` (same link, or same company plus title). Applying twice looks careless. This includes a second posting with the same company and title but a different link or location (log `skipped: duplicate`).
2. Drop postings older than `max_job_age_days` (14), unless the match is 90+ and the posting is still open.
3. Apply the skip rules in `qualifications.md` (security clearance required, senior level, unpaid, and so on). Treat export-control or ITAR wording ("must be a U.S. citizen, lawful permanent resident, or protected individual") the same as a clearance requirement: log `skipped: export control`. Skip postings that list a hard stack requirement the user doesn't have ("must have .NET and Angular experience"). Work authorization wording ("US work authorization required", "no sponsorship", Handshake's "work authorization does not match" warning) is NOT a reason to skip. Only a security clearance requirement is.
4. **Quick Apply exception (Handshake Quick Apply and LinkedIn Easy Apply):** if the job has an in-app apply (Handshake "Apply" or "Quick apply", not "Apply externally"; or LinkedIn Easy Apply), apply regardless of match score or class year. Ignore Handshake's school year and work authorization warnings. Still drop senior-level, clearance-required, closed, or too-old postings.
5. Score the rest from 0 to 100 with the guide in `qualifications.md`. Drop anything below `min_match`.
6. Log skipped jobs in the tracker with a one-line reason, so the user can see if the rules are too strict.

**Queue order:** Handshake Quick Applies and LinkedIn Easy Applies first, since they're 1 to 2 minutes each. Then external jobs, highest match first, preferring Ashby, Greenhouse, Lever and Tally over Workday, Oracle and UltiPro. Aim for a mix of the job types in `qualifications.md` in every session, not just one kind.

**Staffing firms** (firms that place engineers at client sites): apply normally, and note "staffing firm, watch for training fees" in the tracker.

**Skip, don't queue.** If an application can't be finished in the run, log `skipped: <reason>` and move on. Big companies are the exception (defined in `qualifications.md`: named big tech / top AI and finance, or Fortune 500 / 10,000+ employees with a known brand; not IT services or staffing firms): if one can't be auto-applied for any reason, add a row to `big-companies.md` (date found, company, role, type, link, why it needs the user, posted, status `to apply`) and log `queued: big company, <reason>`. **Expiry:** `big-companies.md` has no backlog. At the start of every run, run `python3 tools/prune_big.py`: it deletes every row whose Date found (the day it was added to the list, not the job's post date) is more than 7 days old, applied or not.

## Step 3: Apply (one job at a time, 10 minutes max)

**Blocked ATS:** skip Workable (`apply.workable.com`) and ClearCompany (`*.clearcompany.com`) postings without opening them: their forms never finish loading for the browser tools. Log `skipped: ATS won't load` with the link (big companies go to `big-companies.md`). Same for any form whose first screenshot or page read times out twice.

Note the time when you start each application. **Two-minute rule:** if within about 2 minutes it's still unclear whether you can finish it (unknown required fields, a long multi-page form, an employer note like "set aside 15 to 20 minutes"), log it as queued or skipped with the reason and move on. Once you've committed, stop at `max_minutes_per_app` (10) or after the same error twice, and log `skipped: took too long` with where it got stuck. One stuck form shouldn't eat the session.

Put each application's files in `resumes/<Company>_<Role>/` and `cover-letters/<Company>_<Role>/`, using short names with no spaces.

**Handshake Quick Apply shortcut:** use the current Handshake profile resume that is already attached. Don't build a tailored resume. Write a tailored cover letter (step 3) only if the form marks it required; to tell, click Submit Application once and check for "Please enter a valid response" under the cover letter field. Upload the letter through the hidden "Upload new" file input, named `<Full-Name>-Cover-Letter-<Company>.pdf`, wait for "Converting..." to finish, then submit. Confirm "Applied on <date>" shows before logging.

Handshake labels Quick Applies as either "Apply" or "Quick apply". "Apply externally" means an external job. Don't treat a posting with only an "Apply" button as unknown: it's a Quick Apply.

**Scanning Handshake results fast:** the job cards are `a[aria-label]` elements inside `[role=button]` wrappers (`[...document.querySelectorAll('a[aria-label]')].filter(a=>a.closest('[role=button]'))`). Click each card's `a`, then wait until the detail pane's `main h1` matches the card title before reading the apply button, or you'll read the previous job's button. Read the visible `main button` with text `Quick apply`, `Apply` or `Apply externally`, and the "Posted ... ago" text, then pick the Quick Applies. Right after a page load the card list can briefly be empty, so wait a second and retry. JS output that includes URLs or job ids can get blocked, so return titles and button text only. If a Quick Apply dialog needs to be abandoned, navigate to a new search: Escape doesn't close it. Handshake Quick Apply sends from the Handshake account email; that's expected.

**Emails:** Quick Apply (Handshake) and Easy Apply (LinkedIn) use the account email. Every external form gets the application email from `profile.md`. Ashby employers often send no confirmation email, so the on-page success message counts; Greenhouse usually sends one, sometimes hours later. Some Quick Applies have screening questions (degree, GPA over 3.0, and so on): answer them from `profile.md`.

**Transcript requests:** on Handshake, open "Search your transcripts" and pick the saved the saved transcript named in `profile.md`. On external forms, upload `resume/transcript.pdf` (unofficial transcript).

**Two-step Handshake jobs** ("Step 1: Submit Documents on Handshake" then "Step 2: External Application") are not Quick Applies. Treat them as external jobs.

**External jobs: open the application form before building anything.** Use the link from Handshake's "Step 2: External Application", LinkedIn's Apply button, or the posting's own Apply button (on Ashby, add `/application` to the job URL). Links from web search are often last year's posting. Read the whole form and check it against the queue list below. If it hits a blocker, skip it right away (queue only big-name companies).

1. **Read the posting** for what it asks for: stack, responsibilities, keywords.
2. **Tailor the resume** (skip for Handshake Quick Apply). Write `selection.json` in the resume folder (see `resume/example_selection.json` and the top of `tools/build_resume.py`):
   - `summary`: the closest key from `master.json` summaries, or a custom `{"text": ...}` of 2 lines max, built only from facts already in `master.json`
   - `experience`: for each job, the 2 or 3 most relevant bullets, best first. All jobs stay on the resume.
   - `projects`: the 2 or 3 most relevant projects and bullets
   - `skills_first`: the posting's keywords that the user actually has, so they lead each skill line

   Then run `python3 tools/build_resume.py resume/master.json resumes/<Company>_<Role>/<Full_Name>_Resume.pdf resumes/<Company>_<Role>/selection.json`.
   - Exit 2 means it's too long: drop the weakest bullet or project and run it again.
   - Exit 1 means a bad id or a LaTeX error: fix it and rerun.

   Never add a skill, number or claim that isn't in `master.json`. Tailoring means picking and ordering true things. A made-up line can come up in an interview and sink the offer.
3. **Cover letter:**
   - **Handshake Quick Apply:** only if it's required.
   - **Everything else:** whenever the form accepts one.
   - Write it from the cover letter section of `answers.md`, in the applicant's voice. Don't ask the user anything mid-run.
   - Save the text as `letter.json` in the cover letter folder, then run `python3 tools/build_cover_letter.py resume/master.json cover-letters/<Company>_<Role>/letter.json cover-letters/<Company>_<Role>/<Full_Name>_Cover_Letter.pdf`. Exit 2 means trim and rerun.
   - Upload the PDF. Skip the .docx during runs, since it isn't needed and costs time.
4. **Fill the form** from `profile.md`. Upload the tailored resume. If a Handshake Quick Apply only uses the profile resume, that's fine, so don't fight it.
   - **Sponsorship:** follow the sponsorship table in `profile.md` exactly, by what the question names.
   - **Demographics, salary, start dates, relocation:** use `profile.md`.
   - **Custom questions:** write the answer from `master.json` and `profile.md` in the applicant's voice (see Writing style in `profile.md`). Answers must be true. If one can't be answered truthfully from the files, skip the job and list the question in the summary.
5. **Submit.**
   - `submit_mode: auto`: submit, then check that a confirmation page or message appeared before logging it as submitted.
   - `submit_mode: review`: stop before the submit button and log `ready for review`.
6. **Log a row** in `tracker.csv`: date, company, role, type, link, source, posted, match, resume_file, cover_letter_file, status, minutes, notes.
7. **Check the session clock.** If `session_minutes` (60) have passed, go to "End of session".

## When to skip and queue for the user

Log it and move on to the next job:
- **SSN requested:** enter nothing. Log `queued: SSN` and flag it in the summary. Never write an SSN to any file.
- **CAPTCHA:** log `queued: captcha`.
- **Data-sharing consent** ("share my data with other group companies to be considered for other roles"): OK to accept, per `profile.md`.
- **Login or new account needed (Workday, UltiPro, iCIMS, Taleo, SuccessFactors and similar):** if Chrome is already signed in to that site, continue. If the site offers "Sign in with Google", the user wants it used with the application email from `profile.md`: ask in chat right before each one ("OK to sign in to <company> with Google?") and go ahead on a yes; with no answer, skip the job. If there's no Google option, skip the job and add the site to the **accounts list** in the summary so the user can make the account. Never type, make up or store passwords, even if the user offers one.
- **Document not in the folder required:** skip the job and name the document in the summary.
- **E-signature that authorizes a background or credit check, or a tax credit assessment (WOTC) on a partner site:** these are legal consents and often ask for an SSN. Log `queued: needs user` and name which one.
- **Essay that says "please don't use AI":** skip the job (`skipped: no-AI essay`).
- **Code sample requests:** pick a project from `master.json`, link the GitHub from `profile.md`, and explain it in 3 to 4 plain sentences using only facts from `master.json`.
- **A required question profile.md doesn't answer truthfully:** don't guess. Skip the job and list the exact question in the summary so the user can add it to `profile.md`. (Yes/no background questions about things not in `master.json` are answered No, per `profile.md`.)
- **Required field is still TODO in profile.md:** skip the job (`skipped: needs <field>`). Salary: follow `profile.md` (posting's range, or a typical average when none is listed).
- **Video required (Loom, recorded intro, etc.):** skip the job, unless it's a big company, then add it to `big-companies.md` with the link and deadline.
- **Payment, fee, or bank details requested:** log `skipped: suspicious`. Real employers don't charge you to apply.

## End of session

When the session time is up, or no matching jobs are left:
1. Finish the application you're on, but don't start a new one.
2. Post a short summary:
   - Submitted: count, plus company, role and match for each
   - Queued for the user: link and reason for each
   - Skipped: counts by reason
   - Any SSN flags, any source that didn't work, and whether the fallback resume was used
   If a push notification tool is available, also send a one-line version.
3. If matching jobs are still left, suggest starting the next run in a new chat (cheaper than continuing a long one). Continue in this chat only if the user asks, and restart the session clock.
4. Include the **accounts list**: every site that needed an account with no Google sign-in, with the job link, so the user can make those accounts in one sitting.
5. Save: `python3 tools/update_stats.py`, then `git add -A && git commit -m "Job board run <date>: <n> submitted" && git -c push.negotiate=true push`. If push is rejected, `git pull --rebase` and push again.

## Ground rules

- Only write to `tracker.csv`, `queue.csv`, `big-companies.md`, `resumes/`, `cover-letters/` (and README.md via the stats script). The other files are the user's source of truth, and new facts go into `master.json` only when the user says so.
- Never store an SSN, passwords, or full card or account numbers.