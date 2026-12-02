---
name: "job-apply-linkedin"
description: "Run the user's LinkedIn job application session in one of three modes: easy (Easy Apply), external (company site), or scout (find jobs into queue.csv). Use for /job-apply-linkedin."
---

# Job Apply: LinkedIn

Apply to LinkedIn jobs for the applicant described in `profile.md`. Targets come from `qualifications.md`. Every answer must be true to the applicant's real background.

**Mode** comes from the arguments: `easy`, `external` or `scout`. A number ("easy 5") is the target count. No mode given: use `easy`.
- **scout**: find jobs only, apply to none. Filter and score them, then add them to `queue.csv` (date_found, company, role, type, link, source, apply_type easy/external, posted, match, notes). Target: 20 jobs unless a number is given. Cheap: read the results list as text, open a posting only when the card can't tell you level or age.
- **easy**: only Easy Apply jobs, applied inside LinkedIn. Cap: 15 per session (or the cap in settings.md).
- **external**: only non-Easy-Apply jobs. Click Apply, follow it to the company's careers page, apply there with a tailored resume and cover letter.

LinkedIn's terms ban automation and the user's account matters, so keep it light in both modes: a handful of searches, normal pace.

## Setup (fast)
0. **Setup gate.** Read `profile.md`. If it is missing or still contains `SETUP_REQUIRED` (or a required field is `TODO`), stop and tell the user to run `/job-apply-setup` first. Do not guess an applicant's details.
1. Note the start time. Stop at the target count or `session_minutes` from settings.md.
2. Files live in the applicant's own private job repo (made from the job-apply-kit template and configured by `/job-apply-setup`). If `/home/claude/job-applications` already exists, `git pull` and work from it. Otherwise ask once for the repo (`owner/name`), call `add_repo` (access push), then clone it to `/home/claude/job-applications` as add_repo's result says (uploads to forms only work from under /home/claude). Work from that folder.
3. Read `profile.md`, `qualifications.md`, `settings.md`; check `tracker.csv` and `queue.csv` with grep rather than reading them whole. External mode also reads `answers.md`. Test `python3 tools/build_resume.py resume/master.json /tmp/test.pdf`; exit 3 = no LaTeX, use the preset PDFs in `resume/presets/` (keys listed in `settings.md`) and say so.
4. Load Chrome tools in ONE ToolSearch call: tabs_context_mcp, tabs_create_mcp, navigate, computer, find, javascript_tool, form_input, file_upload, browser_batch, get_page_text, tabs_close_mcp. LinkedIn is signed in. Work in your own tab.
5. Load the seen-jobs cache: on any LinkedIn page, run `python3 tools/seen.py start li` and paste its output into javascript_tool. It loads LinkedIn skips from `seen.csv` and LinkedIn jobs from `tracker.csv` (last 30 days) into the browser (localStorage `liSeen`) and returns only a count.

The repo files are the applicant's latest word and win over this skill if they disagree.

## Find jobs
- Search URL with past week (`f_TPR=r604800`). easy mode: add `f_AL=true` (Easy Apply only). external mode: leave it off and pick postings whose button says "Apply" (not "Easy Apply"). Location order: see `settings.md`.
- Searches: the Searches list in `settings.md`.
- On each results page, paste `tools/li_scan.js` into javascript_tool instead of reading the page. It reads only the cards (no clicks), skips cards marked "Applied", cards in `liSeen` and postings 2+ weeks old, and returns a summary line, then up to 10 candidates: `index|title|company location`. Pick 5 to 8 from it, then search again.
- If the summary says `SWITCH QUERY`, handle any candidates, then move to the next search. After the list runs out, try variations of the role titles in `qualifications.md`. Stop when 3 searches in a row say SWITCH QUERY with no candidates.
- easy/external mode: start with `queue.csv` rows where source is LinkedIn and apply_type matches the mode (highest match first, still check they're open). Search only when the queue runs out.

## Filter
1. Drop anything in `tracker.csv` (same link, or same company + title; a second posting of it is `skipped: duplicate`). Same company already applied this session: skip.
2. Drop: older than 14 days, senior level or 3+ years, security clearance, export control / ITAR wording, unpaid, closed, required graduation window that excludes the applicant's graduation date, location rules the user can't meet ("must already live within driving distance").
3. easy mode: apply regardless of match score, except clear non-target roles (marketing, sales) and hard stack requirements the user lacks ("2+ years Java Spring MVC required"). Still note a match score from `qualifications.md`. external mode: score with `qualifications.md` and drop below `min_match`; also drop hard stack requirements the user lacks. Highest match first, preferring Ashby, Greenhouse, Lever over Workday/Oracle/UltiPro.
4. Staffing/recruiting firms: apply, note "staffing firm, watch for training fees".

## Easy mode: apply
1. Read the posting briefly (stack, keywords).
2. **Resume:** if the form lets you upload, use the closest preset from `resume/presets/` (pick by key). Match 90+: copy that preset's json to `resumes/<Company>_<Role>/selection.json`, adjust `skills_first` and bullet order, run `python3 tools/build_resume.py resume/master.json resumes/<Company>_<Role>/<Full_Name>_Resume.pdf resumes/<Company>_<Role>/selection.json` (exit 2 = drop a bullet, exit 1 = fix id). Otherwise use the resume saved on LinkedIn. Never add anything not in master.json.
3. **Cover letter:** only if the form has a cover letter field. Assemble from the cover letter body in `answers.md`, save `cover-letters/<Company>_<Role>/letter.json` (format: `tools/example_letter.json`), run `python3 tools/build_cover_letter.py resume/master.json <letter.json> cover-letters/<Company>_<Role>/<Full_Name>_Cover_Letter.pdf`. For 90+ matches, tailor the letter harder to the posting, same voice. Don't build one when there's no field.
4. **Answer every page from `profile.md`.** LinkedIn prefills answers: check each one before Next ("completed a Bachelor's": use the Education section of `profile.md`). Years of experience: "Work only" column when the question says work/professional/industry, else "Total". Sponsorship: follow the sponsorship table in `profile.md` exactly, by what the question names. Work auth type/duration/STEM extension, salary (median if no range), demographics: `profile.md`. Custom text: short, friendly, true, per Writing style in `profile.md`.
5. **Click safely:** multi-page dialogs shift buttons, so take a fresh half-size screenshot before every click in the dialog and never reuse old coordinates.
6. Easy Apply sends from the LinkedIn account email; that's expected.
7. Submit and confirm "Application sent" before logging. 10 minutes max per job.
8. After each apply or skip, run `tools/seen_mark.js` on the job page (`status` = `applied` or `skipped`) so later scans skip it.

## External mode: apply (10 minutes max each)
**Blocked ATS:** Workable (`apply.workable.com`) and ClearCompany (`*.clearcompany.com`) forms never finish loading for the browser tools. If the apply link lands on one, close the tab and log `skipped: ATS won't load (Workable)` or `(ClearCompany)` with the link (big companies go to `big-companies.md`). Same for any form whose first screenshot or page read times out twice.

**Two-minute rule:** if after ~2 minutes it's still unclear whether you can finish (long multi-page form, unknown required fields), log skipped and move on. Stop at 10 minutes or the same error twice (`skipped: took too long`).

1. Click Apply on LinkedIn and open the company form in a new tab (on Ashby add `/application`). Check it against the skip list below before building anything.
2. **Resume:** always tailored (same selection.json and build steps as easy mode step 2).
3. **Cover letter:** whenever the form accepts one (same build steps as easy mode step 3). No .docx.
4. **Fill:** on Ashby, Greenhouse or Lever, first paste the contents of `tools/fill_form.js` into javascript_tool (fills standard text fields with the application email from `profile.md`, not the LinkedIn email, and returns missed required fields). Then do dropdowns, radios, uploads and missed fields from `profile.md`. Transcript upload: `resume/transcript.pdf`. How did you hear: LinkedIn. Custom questions: `answers.md` first. Same answer rules as easy mode step 4.
5. **Code sample requests:** use the Code sample entry in `answers.md`.
6. Submit (submit_mode auto) and confirm the success page or message. Ashby often sends no email; the on-page message counts. Close the company tab, then run `tools/seen_mark.js` on the LinkedIn job page (`status` = `applied` or `skipped`).

## Skip or queue
**Big companies** (defined in `qualifications.md`: named big tech / top AI and finance, or Fortune 500 / 10,000+ employees with a known brand; not IT services or staffing firms): if anything below stops the auto-apply, add a row to `big-companies.md` (date found, company, role, type, link, why it needs the user, posted, status `to apply`) and log `queued: big company, <reason>` instead of skipping. If it can be auto-applied, just apply. **Expiry:** `big-companies.md` has no backlog. At the start of every run, run `python3 tools/prune_big.py`: it deletes every row whose Date found (the day it was added to the list, not the job's post date) is more than 7 days old, applied or not.

If a question can't be answered truthfully from the files, discard the draft and skip (big companies go to big-companies.md), listing the exact question in the summary.
- Background check / drug screen consent: `queued: needs user` (leave the draft saved).
- SSN: enter nothing, `queued: SSN`. Never store it. CAPTCHA: `queued: captcha`.
- Fee or bank details: `skipped: suspicious`.
- External mode, login or new account (Workday, iCIMS, Taleo...): continue if already signed in. "Sign in with Google": ask the user in chat ("OK to sign in to <company> with Google?") and use the application email from `profile.md` on a yes, else skip. No Google option: skip and add the site to the accounts list. Never type or store passwords.
- External mode: voice/video required or "don't use AI" essays: skip (big company: big-companies.md). Missing document: skip and name it. Data-sharing consent: OK to accept.

## Log and finish
- Log the real link `https://www.linkedin.com/jobs/view/<id>` (id from `currentJobId` in the tab URL).
- Append rows to `tracker.csv` in batches of 3 to 5: date, company, role, type, link, source (LinkedIn), posted, match, resume_file (preset path is fine), cover_letter_file, status, minutes, notes. Remove each handled job from `queue.csv`. Only write to `tracker.csv`, `queue.csv`, `big-companies.md`, `seen.csv` (via seen.py), `resumes/`, `cover-letters/` (and README.md via the stats script).
- At the end: paste `tools/seen_dump.js` on a LinkedIn page (if it ends with MORE, rerun with START 80, 160...) and pipe all output into `python3 tools/seen.py save` (merges new entries, drops anything older than 30 days). Then `python3 tools/update_stats.py`, then `git add -A && git commit -m "LinkedIn <mode> run <date>: <n> submitted" && git -c push.negotiate=true push`. If push is rejected, `git pull --rebase` and push again.
- Summary: submitted (company, role, match), queued (link + reason), skipped counts by reason, unanswered questions, accounts list (external mode), fallback resume used or not. Suggest a new chat for the next run.
- Keep reads light: find elements instead of full page text, half-size screenshots only to check dialogs or confirm.