# Qualifications and Match Rules

(`/job-apply-setup` fills the TODO parts. Edit any time.)

## Target roles
- TODO (job types: internship, new grad, full-time; role families: software engineering, full-stack, frontend, backend, mobile, data, ML, ...)

## Strongest areas (weight these highest when matching)
- TODO

## Experience summary
- TODO (short list of jobs, internships, research, hackathons; full details live in resume/master.json)

## Match scoring guide (0 to 100)
- 90+: core stack match and the role level fits, a strong company or team
- 70 to 89: most of the stack matches, or a general role with no hard stack requirements
- 50 to 69: some overlap, but the role leans toward something not done before
- Below 50: poor fit

## Skip rules
- Posted more than `max_job_age_days` ago (see settings.md), unless the match is 90+ and it's still accepting applications
- Requires US citizenship, a green card, or a security clearance (also export-control / ITAR wording)
- Senior level or 3+ years of required experience (new grad roles asking for 0 to 2 years are fine)
- Requires a PhD or a Master's (TODO: change if the applicant has one)
- Unpaid roles, commission-only roles, or postings that ask for money
- Locations: TODO (for example "anywhere in the US plus remote")
- TODO: any other hard no from the applicant

## Big companies (apply by hand list)
A company counts as "big" if any of these is true:
1. Named big tech or top AI / finance: Google (Alphabet), Meta, Amazon (AWS), Apple, Netflix, Microsoft, Nvidia, Tesla, OpenAI, Anthropic, Salesforce, Adobe, Oracle, IBM, Intel, AMD, Qualcomm, Cisco, LinkedIn, Uber, Airbnb, Stripe, Databricks, Snowflake, Palantir, Coinbase, Spotify, Shopify, ServiceNow, Workday, PayPal, Intuit, DoorDash, Bloomberg, Jane Street, Citadel, Two Sigma, Hudson River Trading.
2. Fortune 500, or 10,000+ employees on the Handshake or LinkedIn employer card, AND a known product, tech, finance or consumer brand (for example Capital One, JPMorgan, Texas Instruments).
Not big for this rule, even if huge: IT services, outsourcing and staffing firms (TCS, Infosys, Wipro, Cognizant, Capgemini and similar).

If a big company's application can't be finished automatically for any reason (account or login wall, Workday / Taleo / iCIMS, CAPTCHA, a form that won't load, an unanswered required question, voice/video, "don't use AI" essay, assessment first), don't skip it: add a row to `big-companies.md` and log it in tracker.csv as `queued: big company, <reason>`. If it can be auto-applied, apply normally. Rows in `big-companies.md` expire: any row whose Date found (the day it was added, not the job's post date) is more than 7 days old is deleted, applied or not, by `python3 tools/prune_big.py` at the start of every run. No backlog. Skip rules still apply first.

## Niche questions
- A required question that profile.md and master.json don't answer (for example "are you a first-generation professional?"): skip the job, unless it's a big company (see above), then add it to `big-companies.md` and list the question.
