# Settings for the job-apply skills

(`/job-apply-setup` fills this in. Edit any value by hand any time; these files win over the skills.)

- submit_mode: review          # review = stop before the final submit button and log "ready for review"; auto = submit for real
- session_minutes: 60          # stop and summarize after this long
- max_minutes_per_app: 10      # move on if one application takes longer than this
- max_job_age_days: 14         # older postings only if match is 90+
- min_match: 70                # skip jobs scoring below this
- tailor_resume: yes           # build a tailored resume when match is 90+ (otherwise use the closest preset)
- cover_letters: every application that accepts one, except Handshake Quick Apply (only when required)
- easy_apply_cap: 15           # LinkedIn Easy Apply per session

## Resume presets
(one line per preset: key, role family, PDF file in resume/presets/. Setup fills this.)
- TODO

## Location order (LinkedIn and search filters)
- TODO (for example: "Home metro first, then United States")

## Searches
Handshake and LinkedIn queries, in order (Setup fills these from your target roles; the skills try variations after the list runs out):
- TODO

## Sources (in order)
1. Handshake (open in Chrome, signed in). Filters: posted in the last 2 weeks, internship or full-time.
2. LinkedIn (open in Chrome, signed in). Search inside the app only, a handful of searches per run at a normal pace. Easy Apply allowed up to the cap above; other jobs go to the company's own site.
3. Web search for postings on company job boards (Greenhouse, Lever, Ashby), for example `software engineer intern site:boards.greenhouse.io`.
4. GitHub lists (public): https://github.com/SimplifyJobs/Summer2027-Internships (Software Engineering section) and https://github.com/SimplifyJobs/New-Grad-Positions. Change the year in the first URL to match your search.
5. Gmail job alert emails, if Gmail is connected.
