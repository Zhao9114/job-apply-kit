---
name: "job-apply-handshake"
description: "Run the user's Handshake job application session in one of three modes: quick (Quick Apply / Apply), external (Apply externally on the company site), or scout (find jobs into queue.csv). Use for /job-apply-handshake."
---

# Job Apply: Handshake

Apply to jobs on Handshake for the applicant described in `profile.md`. Targets come from `qualifications.md`. Go for volume, but every answer must be true to the applicant's real background.

**Mode** comes from the arguments: `quick`, `external` or `scout`. A number ("quick 5") is the target count. No mode given: use `quick`.
- **scout**: find jobs only, apply to none. Filter and score them, then add them to `queue.csv` (date_found, company, role, type, link, source, apply_type quick/external, posted, match, notes). Target: 20 jobs unless a number is given. Cheap: read cards only, open a posting only when the card can't tell you level or age.
- **quick**: only jobs with a Handshake "Apply" or "Quick apply" button. No tailored resume.
- **external**: only "Apply externally" jobs and two-step jobs ("Step 1: Submit Documents on Handshake" then "Step 2: External Application"). Tailored resume + cover letter on the company site.

## Setup (fast)
0. **Setup gate.** Read `profile.md`. If it is missing or still contains `SETUP_REQUIRED` (or a required field is `TODO`), stop and tell the user to run `/job-apply-setup` first. Do not guess an applicant's details.
1. Note the start time. Stop at the target count, or at `session_minutes` from settings.md.
2. Files live in the applicant's own private job repo (made from the job-apply-kit template and configured by `/job-apply-setup`). If `/home/claude/job-applications` already exists, `git pull` and work from it. Otherwise ask once for the repo (`owner/name`), call `add_repo` (access push), then clone it to `/home/claude/job-applications` as add_repo's result says (uploads to forms only work from under /home/claude). Work from that folder.
3. Read `profile.md`, `qualifications.md`, `settings.md`; check `tracker.csv` and `queue.csv` with grep rather than reading them whole. External mode also reads `answers.md`.
4. External mode only: test `python3 tools/build_resume.py resume/master.json /tmp/test.pdf`. Exit 3 means no LaTeX: use the preset PDFs in `resume/presets/` (keys listed in `settings.md`) (or `resume/original_resume.pdf`) and say so in the summary.
5. Load Chrome tools in ONE ToolSearch call: tabs_context_mcp, tabs_create_mcp, navigate, computer, find, javascript_tool, form_input, file_upload, browser_batch, get_page_text, tabs_close_mcp. Handshake is signed in. Work in your own tab.
6. Health check: take one half-size screenshot of your tab. If it fails with "Script injection timed out", the Claude extension probably isn't allowed on all sites: stop and ask the user to set the extension's site access to "On all sites" (then call tabs_context_mcp again, since the tab group may be recreated).
7. Load the seen-jobs cache: open `https://app.joinhandshake.com/job-tracker?status=applied`, run `python3 tools/seen.py start hs` and paste its output into javascript_tool. It loads cached skips from `seen.csv` (last 30 days) plus the last 30 days of Handshake applies into the browser (localStorage `hsSeen`) and returns only a count.

The repo files are the applicant's latest word and win over this skill if they disagree.

## Find jobs
- Sort by relevance, not newest (newest is mostly unrelated roles). Queries: the Searches list in `settings.md`. "Similar Jobs" under a posting is a good source; skip anything marked "Applied".
- Scan each results page by pasting `tools/hs_scan.js` into javascript_tool (external mode: set `want` to `['Apply externally']`). It skips cards that are in `hsSeen` (applied or skipped) or older than 2 weeks without opening them, and returns a summary line, then up to 10 candidates: `index|title|company|button|flags`.
- If the last line says `SWITCH QUERY`, handle any candidates and then move to the next query. After the list runs out, try variations of the role titles in `qualifications.md`, and sort by newest (`sort=posted_date_desc`). Stop the run when 3 queries in a row say SWITCH QUERY with no candidates.
- Pick 5 to 8 jobs per search before searching again.
- quick/external mode: start with `queue.csv` rows where source is Handshake and apply_type matches the mode (highest match first, still check they're open). Search only when the queue runs out.

## Filter
1. Drop anything in `tracker.csv` (same link, or same company + title, including a second posting of it: log `skipped: duplicate`).
2. Drop postings older than 14 days (external mode: keep if match 90+ and still open).
3. Always drop: senior level or 3+ years, security clearance, export control / ITAR wording, unpaid, closed. Work authorization warnings are NOT a reason to skip.
4. quick mode: apply regardless of match score or class year. external mode: score with `qualifications.md`, drop below `min_match`, drop hard stack requirements the user lacks.
5. Staffing firms: apply, note "staffing firm, watch for training fees".

## Quick mode: apply
- Use the attached Handshake profile resume.
- Answer screening questions (degree, GPA, sponsorship) from `profile.md`.
- Cover letter only if required: click Submit once and look for "Please enter a valid response" under it. Then write it from the cover letter section of `answers.md`, build it (see external step 3), name it `<Full-Name>-Cover-Letter-<Company>.pdf`, upload through the hidden "Upload new" input, wait for "Converting..." to finish, submit.
- Transcript: "Search your transcripts" and pick the saved transcript named in `profile.md`.
- A required "other document" (why us paragraph etc.): build it from `answers.md` (Why this company) and upload.
- To abandon a dialog, navigate to a new search (Escape doesn't close it).
- Confirm "Applied on <date>" before logging.
- After each apply or skip, run `tools/seen_mark.js` on the job page (`status` = `applied` or `skipped`) so later scans don't open it again.

## External mode: apply (10 minutes max each)
**Never click "Apply externally" or "Step 2" directly.** Handshake opens the company site with `window.open`, which lands outside your tab group where the tools can't see it. Instead paste `tools/hs_get_ext.js` into javascript_tool on the job page: it catches the URL (handles two-step jobs too) and returns it; then navigate your own tab to `window.__extUrl` (or the returned URL).

**Fallback browser:** if Chrome screenshots/find keep timing out on a company form even after the health check, open the form in the built-in browser (`mcp__remote-devices__Claude_Browser__*`, load with one ToolSearch on that prefix). Its find/click/form_input work, but it has no file_upload tool and isn't signed in to Google, so only use it for forms with no required upload, or ask the user to step in.

**Captcha:** if the user is present, ask them to tick it (AskUserQuestion) before queuing; the form may submit on its own once it's ticked, so check for the thank-you page first.

**Known ATS:** ADP Workforce Now asks for an email/phone verification code (an account): skip. UltiPro needs a login (Google sign-in OK on a yes, but the user must type the password).
**Blocked ATS:** Workable (`apply.workable.com`) and ClearCompany (`*.clearcompany.com`) forms never finish loading for the browser tools (every read and click times out). Check the URL after clicking "Apply externally": if it's one of these, close the tab right away and log `skipped: ATS won't load (Workable)` or `(ClearCompany)` with the real link (big companies go to `big-companies.md` instead). Same for any form whose first screenshot or page read times out twice. Before picking an external job, prefer ones whose posting or Step 2 link shows Ashby, Greenhouse or Lever.

**Two-minute rule:** if it's still unclear after ~2 minutes whether you can finish (long multi-page form, unknown required fields), log skipped and move on. Stop at 10 minutes or the same error twice (`skipped: took too long`).

1. Open the real form first (Handshake "Step 2" link or "Apply externally"; on Ashby add `/application`). Check it against the skip list below before building anything. Prefer Ashby, Greenhouse, Lever over Workday/Oracle/UltiPro.
2. **Resume:** match below 90: upload the closest preset from `resume/presets/` (pick by key), no build. Match 90+: copy the closest preset's json to `resumes/<Company>_<Role>/selection.json`, adjust `skills_first` and bullet order for the posting, run `python3 tools/build_resume.py resume/master.json resumes/<Company>_<Role>/<Full_Name>_Resume.pdf resumes/<Company>_<Role>/selection.json`. Exit 2 = drop the weakest bullet. Exit 1 = bad id or LaTeX error. Never add anything not in master.json.
3. **Cover letter** (whenever the form accepts one): assemble from the cover letter body in `answers.md` (fill the blanks, pick the matching paragraph 2), save as `cover-letters/<Company>_<Role>/letter.json` (format: `tools/example_letter.json`), run `python3 tools/build_cover_letter.py resume/master.json <that letter.json> cover-letters/<Company>_<Role>/<Full_Name>_Cover_Letter.pdf`. Exit 2 = trim. For 90+ matches, tailor the letter harder to the posting, same voice. No .docx.
4. **Fill:** on Ashby, Greenhouse or Lever, first paste the contents of `tools/fill_form.js` into javascript_tool. It fills the standard text fields and returns what it filled and which required fields it missed. Then do dropdowns, radios, uploads and the missed fields from `profile.md`. Transcript upload: `resume/transcript.pdf`. Custom questions: use `answers.md` first, then master.json and profile.md. Short, friendly, true.
5. **Submit** (submit_mode auto), confirm the success page or message. Ashby often sends no email; the on-page message counts.
6. If it was a two-step job, mark it Applied on Handshake too.

## Form rules (both modes)
- Sponsorship, work authorization details, salary, demographics, start dates, relocation, years of experience: follow `profile.md` exactly.
- Follow the Writing style section of `profile.md` in everything written (answers, letters).
- Eightfold-style sites (for example careers.qualcomm.com): Google sign-in is a cross-origin popup the browser tools can't drive. Ask the user to sign in themselves, then continue. Their dropdowns often open only on the second click or after typing a filter; click the listed option and read each option's full text before choosing (for veteran status pick the plain "I am not a veteran" style option, not "identify as a veteran, just not a protected veteran").
- Arbitration agreements, background-check authorizations and "I consent" boxes: never tick without the user's explicit yes in chat for that application. Fill everything else first, then ask once.
- Questions with no honest match (for example "is your graduation at least 3 months after the internship ends") get the true answer from `profile.md`, even if it fails a screen; mention it in the summary.
- `python3 tools/seen.py save` reads stdin: always pipe the dump or a line into it (or `</dev/null`), never run it bare or it hangs.

## Skip or queue
**Big companies** (defined in `qualifications.md`: named big tech / top AI and finance, or Fortune 500 / 10,000+ employees with a known brand; not IT services or staffing firms): if any blocker below stops the auto-apply, don't skip. Add a row to `big-companies.md` (date found, company, role, type, link, why it needs the user, posted, status `to apply`) and log `queued: big company, <reason>` in tracker.csv. If a big company can be auto-applied, just apply. Everyone else gets `skipped: <reason>`. **Expiry:** `big-companies.md` has no backlog. At the start of every run, run `python3 tools/prune_big.py`: it deletes every row whose Date found (the day it was added to the list, not the job's post date) is more than 7 days old, applied or not.
- SSN: enter nothing, `queued: SSN`, flag it. Never store it.
- CAPTCHA: `queued: captcha`.
- Login/new account (Workday, iCIMS, Taleo...): continue if already signed in. "Sign in with Google": ask the user in chat ("OK to sign in to <company> with Google?") and use the application email from `profile.md` on a yes, else skip. No Google option: skip and add to the accounts list. Never type or store passwords.
- Background/credit check e-signature or WOTC: `queued: needs user`.
- Required question the files don't answer: skip (big company: big-companies.md) and list the exact question.
- Voice/video required, "don't use AI" essays: skip (big company: big-companies.md).
- Missing document: skip, name it. Fee or bank details: `skipped: suspicious`.
- Data-sharing consent: OK to accept.

## Log and finish
- Log the real link `https://app.joinhandshake.com/jobs/<id>` (id from the tab URL), never a bare `/jobs/`.
- Append rows to `tracker.csv` in batches of 3 to 5: date, company, role, type, link, source (Handshake), posted, match, resume_file (preset path is fine), cover_letter_file, status, minutes, notes. Remove each handled job from `queue.csv`. Only write to `tracker.csv`, `queue.csv`, `big-companies.md`, `seen.csv` (via seen.py), `resumes/`, `cover-letters/` (and README.md via the stats script). `replies.csv` is filled by the daily Gmail reply check; `update_stats.py` renders it plus Mermaid charts into the README.
- At the end: if you only touched a few jobs, skip seen_dump.js and pipe a line like `hs,<date>,skipped: <ids> hs,<date>,applied: <ids>` straight into `python3 tools/seen.py save`. Otherwise paste `tools/seen_dump.js` into javascript_tool (if it ends with MORE, rerun with START 80, 160...) and pipe all output into `python3 tools/seen.py save`. This merges the run's new entries into `seen.csv` and drops anything older than 30 days. Then `python3 tools/update_stats.py`, then `git add -A && git commit -m "Handshake <mode> run <date>: <n> submitted" && git -c push.negotiate=true push`. If push is rejected, `git pull --rebase` and push again.
- Summary: submitted (company, role, match), big companies added to big-companies.md, queued (link + reason), skipped counts by reason, unanswered questions, accounts list, fallback resume used or not. Suggest a new chat for the next run.
- Keep reads light: find elements instead of full page text, half-size screenshots only to check dialogs or confirm.