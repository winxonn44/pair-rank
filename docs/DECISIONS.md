# Decisions

One row per decision: date, choice, why, what was measured.

| Date | Decision | Why |
|---|---|---|
| 2026-11-05 | Repo `pair-rank`; Python package `pairrank` | Package names can't contain hyphens |
| 2026-11-05 | No data from real people; every experiment uses simulated users | Only simulated users have a known true ranking; everything runs on one machine |
| 2026-11-05 | A/B test also run through the app with simulated HTTP traffic | Tests assignment, logging and SQL end to end, which an offline simulation can't |
| 2026-11-05 | Angular front end | Beli's stack |
| 2026-11-05 | Django 5.2 LTS + Django REST Framework | Supported to April 2028; no version chasing |
| 2026-11-05 | One repo for the app and the analysis | The app imports the evaluated strategies; one CI proves they match |
| 2026-11-05 | Positions stored, scores computed on read | No stored score can drift out of sync |
| 2026-11-05 | Contiguous integer positions, not fractional keys | Lists are small; SQL analytics stay simple |
| 2026-11-05 | Render web service + Neon Postgres; Angular served by Django/WhiteNoise | One origin (no CORS, simpler CSRF); free tiers to be verified at A3 |
| 2026-11-05 | Guest users, no accounts | No passwords to store |
| 2026-11-05 | Postgres in all backend tests (no SQLite) | Deferred constraints and row locks differ on SQLite |
| 2026-11-05 | Q4 experiments resample a bank of simulated users | 2,000 full experiments in plain Python would take hours; simulated users are i.i.d. |
| 2026-11-09 | Looker Studio or Tableau Public for the dashboard, from a CSV of SQL results (replaces Metabase) | The DS posting names Tableau and Looker; a CSV needs no cloud-reachable database |
| 2026-11-09 | SQL is primary for metrics and required before applying; pandas checks it; pandas and matplotlib build every table and figure | Puts the tools the postings name to real use |
| 2026-11-05 | Free-text places + a hand-typed LA seed list | No external API or data license needed |
| 2026-11-06 | Python 3.14 for everything (3.13 also in CI) | A0 wheel check on the M4 (macOS 26.2, Python 3.14.6): every pinned package installed from wheels (numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, matplotlib 3.11.2, statsmodels 0.15.0, django 5.2.19, djangorestframework 3.18.3, psycopg 3.3.8 with the binary implementation, gunicorn 26.2.0, whitenoise 6.12.0, httpx 0.28.1); `django.setup()` with DRF raised no DeprecationWarning. No fallback to 3.13 needed |
| 2026-11-06 | Strategy state is the transcript (list size, answers, seed); strategies recompute everything else | Round-trips through JSON exactly, so the app can store it as-is and replay is trivial; recomputation costs O(questions) per step, negligible |
| 2026-11-06 | Two independent exact oracles for binary insertion (branch walk + answer-pattern loop) | An oracle that shares code with the thing it checks proves nothing; they agree to 1e-15 |
| 2026-11-09 | Bisection and `verify` budget 4⌈log₂(n + 1)⌉ questions, not the design doc's 2⌈log₂(n + 1)⌉ | 2L = 12 at n = 49 barely clears the 10.6-question information floor, so the budget, not the stopping rule, would decide accuracy. Measured max over the grid: 28 for bisection and 30 for `verify`, both at n = 99 |
| 2026-11-09 | Bisection asks where the posterior split is closest to 50/50 | "First position past half" got stuck and misplaced with no noise; found by the ε = 0 test (RESULTS.md) |
| 2026-11-09 | Q1 calibrates BT temperature on differences of i.i.d. N(0, 1) utilities | Q1's lists use those utilities; only the ratio of utility gaps to T matters |
| 2026-11-09 | App default strategy: Bayesian bisection (δ = 0.1), behind a one-line setting | Lowest error in Q1 and Q4 under constant and BT noise. Costs about twice the questions; a real product would likely loosen the stopping rule (δ = 0.3: 0.65 positions in 8.3 questions at n = 49) and should test it |
| 2026-11-09 | Q4 tests bisection as well as the pre-registered `verify` | Q1 showed bisection is what you'd ship; the original `verify` arm stays in the results |
| 2026-11-09 | Power checks scale the effect with a treated fraction | The full effect needs only a handful of users, where the normal approximation isn't meaningful; real experiments hunt for small effects |
| 2026-11-09 | Per-user error rate capped at 0.49 in the mixed-user bank | Beta(2, 18) has a rare tail above 0.5, where the noise model is undefined; at least one of the 50,000 users hit it |
| 2026-11-09 | `RankList.owner` and `Place.created_by` point at Django's user table; a guest is a user row with no password | Keeps "one browser = one guest" without a second identity table; seeded places have no creator, so `created_by` is nullable |
| 2026-11-09 | Allowed values (status, answer, tier), trimmed names and "done means it has a result" are also database checks | The SQL analysis reads these tables directly, and simulated faulty clients shouldn't be able to write a state the funnel can't count |
| 2026-11-09 | `DATABASE_URL` parsed by a 12-line function, tested | One format to support; not worth a dependency |
| 2026-11-09 | Backend tests have their own `backend/pytest.ini`; mypy strict stays on `src/pairrank` | The simulation suite must keep running without Django (macOS CI job). Strict typing the Django layer would need django-stubs, not added |
| 2026-11-09 | A guest is created inside `POST /api/lists/`, not in middleware as first planned | It runs after throttling and an explicit CSRF check, so a rejected request never creates a row. Every other write needs an existing guest |
| 2026-11-09 | Added `GET /api/lists/` (a sixth endpoint) and an optional `city` (default Los Angeles) | A new browser needs a CSRF cookie before its first POST, and a reloaded page needs to find its lists; places are unique per city |
| 2026-11-09 | Added `Insertion.tier` (migration 0002) | A tier chosen at the start has to survive until the entry is written at the finish |
| 2026-11-09 | Tier is stored and returned as a label only; the score is always the percentile mapping | Q2 measured tiers but the app doesn't yet ask for one, and mixed tiered and untiered lists have no defined score. Open product decision |
| 2026-11-09 | An insertion that gets `list_changed` is closed as abandoned | It can never finish, and an open row forever would distort the funnel |
| 2026-11-09 | Query bounds, counting the session and user lookups: answering a question 6, the finishing answer 10, reading a list 4 | The design doc's "reading a list ≤ 3" left out those two lookups. The tests require the same count at n = 10 and n = 50, which is what catches an N+1 |
| 2026-11-09 | 240 requests per minute per IP; an empty `API_THROTTLE_RATE` turns it off | Well above a person's pace; local simulated traffic (A5) needs it off. The counter is per worker process, which is close enough for a demo |
| 2026-11-09 | Simulated sessions load into a separate `pairrank_sim` database, with true positions in a `sim_truth` table | The app's schema has no notion of a true position, and shouldn't. The loader refuses to rebuild any database not named for simulation |
| 2026-11-09 | pandas checks SQL using the rows generated in memory, not rows read back from Postgres | Reading from the database would hide a lost row or a bad load. Four bugs planted in the SQL were all caught (RESULTS.md) |
| 2026-11-09 | S4's simulated users quit with a 1% chance at each question | Same assumption as Q4's guardrail, so the funnel has something to measure. Not a measurement of real behavior |
| 2026-11-09 | A completed insertion "contradicts itself" when its highest "worse" position is at or past its lowest "better" | The exact logical meaning of the answers. Reported, but not used as a quality metric: it rises with questions asked, and binary search is 0% by construction |
| 2026-11-06 | Build backend hatchling; plain `venv` + pip, versions pinned with `==` in `pyproject.toml` | `uv` isn't installed and isn't needed at this size |
| 2026-11-10 | Angular 21.2 (CLI 21.2.29), not the current 22 | Angular 22 needs Node 24.15 or newer and this machine has 24.5.0. Moving to 22 is a small upgrade once Node is updated |
| 2026-11-10 | Vitest with jsdom for frontend tests, which is what the CLI's default runner uses in Angular 21 | No browser needed in CI. The frontend job runs Prettier, ESLint, tests and a production build |
| 2026-11-10 | `frontend/package-lock.json` was generated with npm 11.21.2 | npm 11.5.1 crashes while resolving this dependency tree (`reading 'edgesOut'`). `npm ci` from the lockfile works on 11.5.1; adding a package needs a newer npm |
| 2026-11-10 | WhiteNoise serves the Angular build from the site root; Django falls back to `index.html` for page paths only | One origin means no CORS, and Angular only sends the CSRF header to its own origin. `/api`, `/static` and paths with a file extension stay real 404s |
| 2026-11-10 | The page doesn't ask for a tier | A tier is only a label in the API today, so a "liked" place could score 0.0. It comes back when tiers change the score |
| 2026-11-10 | The Better and Worse buttons look identical | Styling one of them could nudge the answer the app is trying to measure |
| 2026-11-10 | Scripted headless Chrome ranked 10 places from an empty list before A3 was called done | It found a bug the unit tests couldn't: follow-up questions omit `insertion_id`, and the hand-written type said otherwise. The type now makes the compiler require it. Generated types are planned for A5 |
| 2026-11-10 | Reloading during a question drops that question; the insertion stays open on the server | There is no endpoint to resume one yet, and the place can simply be added again. An open row counts as unfinished in funnel queries |
| 2026-11-20 | Render free web service + Neon free Postgres, terms checked today | Render free: spins down after 15 minutes without traffic and takes about a minute to wake; 750 instance hours per workspace per month; no pre-deploy command; ephemeral filesystem; may restart at any time. Render's own free Postgres is deleted 30 days after creation (plus a 14-day grace period), so the database is Neon's: 100 compute-hours and 1 GB per project per month, suspended after 5 idle minutes (can't be turned off on Free), and no data is deleted at a limit |
| 2026-11-20 | Migrations run in the start command | Free instances can't run Render's pre-deploy command. `migrate` is a no-op when nothing changed |
| 2026-11-20 | No health-check path; Django keeps one database connection per request (`CONN_MAX_AGE` 0) | A health check that touched the database, or an idle worker holding a connection, could keep Neon from suspending and use up the free compute hours |
| 2026-11-20 | Neon's direct connection string, not the pooled one | Two gunicorn workers need few connections, and the direct endpoint avoids transaction-pooling caveats with row locks |
| 2026-11-20 | Production settings: HTTPS redirect behind Render's proxy, Secure cookies, 1-day HSTS, `X-Frame-Options: DENY`, `manage.py check --deploy` in CI | The deploy check found the missing clickjacking header. WhiteNoise answers before middleware, so its files get the header from a WhiteNoise hook. HSTS for subdomains and preload are left to the owner of onrender.com |
| 2026-11-20 | Built Angular files are cached for a year; `index.html` for 60 s | Their names change with their content, so a new build is picked up within a minute |
| 2026-11-20 | `API_NUM_PROXIES=1` for throttling, provisional | Behind a proxy every request comes from the proxy's address. The access log records `X-Forwarded-For` so the real number of proxies can be checked on the first deploy |
