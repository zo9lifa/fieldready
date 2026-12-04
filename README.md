# FieldReady — independent Toyota challenge project

A mobile-friendly expedition equipment checklist, inspired by the official Explorer subject (Nuit de l'Info 2026). This is a separate educational prototype, not a life-safety tool. No runtime third-party dependencies, no account or sensor needed. Checklist state is carried in the URL; no sensitive data should be entered.

## Run on Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:8000 . Use Ctrl+C to stop. Python 3.12 or 3.13 recommended.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=. --cov-report=term --cov-report=xml:coverage.xml
```

## Toyota registration (must be performed by your team)

1. Create an empty public GitHub repository `fieldready` under your account. Initialize locally and push (commands below).
2. Import the repository at https://sonarcloud.io/login using its owner's GitHub account. Record the exact organization and project keys. Configure CI-based analysis (disable automatic analysis if enabled). Verify that your plan supports PR analysis; otherwise consult Toyota organizers for a compliant pre-merge gate.
3. At https://sonarcloud.io/account/access-tokens generate a token. In GitHub Settings > Secrets and variables > Actions create secret `SONAR_TOKEN`. Create repository variables `SONAR_ORGANIZATION` and `SONAR_PROJECT_KEY` with exact keys. Never share the token.
4. Register at https://github.com/Haingue/nuitdelinfo2026/issues/new?template=inscription.yml with team name, repo URL, organization key. Copy the generated workflow verbatim into `.github/workflows/` with the prescribed filename. No placeholder official workflow is supplied because only the organizers can generate your identity fingerprint.
5. Push that official workflow to main. Check GitHub Actions and SonarCloud. Confirm successful scan and that the leaderboard identifies your team: https://haingue.github.io/nuitdelinfo2026/ .
6. Open a test pull request from a same-repository branch. Check that the included **Pre-merge quality / tests** job executes, imports coverage and waits for the actual SonarCloud gate. Correct configuration if necessary. In GitHub Settings > Branches or Rulesets protect main: require pull requests, require this exact check (select the observed check name), require up-to-date branches, disable bypass including admins, prohibit force pushes and deletion. Do not require a main-only job as a PR check. If SonarCloud PR analysis is unavailable, contact organizers before proceeding; branch protection is mandatory.
7. Work through real feature/fix/test commits and PRs. At least 20 commits must count during the challenge window. Do not backdate or manufacture empty commits. Prefer merge commits over squash merges, and verify the official scoreboard counts them. Keep all source code in scope.
8. End with a successful completed official scan before the deadline; verify the actual leaderboard and gate. Do not assume local coverage equals SonarCloud coverage.

## Initial Git push (replace OWNER)

```powershell
git init -b main
git add .
git commit -m "feat: initialize FieldReady checklist prototype"
git remote add origin https://github.com/OWNER/fieldready.git
git push -u origin main
```

## Genuine improvement backlog

Implement in small tested increments rather than artificial commits: equipment condition fields; radio charge; spare power status; water inventory; trip duration; missing item explanations; category grouping; keyboard navigation audit; high contrast mode; responsive layout refinements; print stylesheet; checklist export; invalid input tests; duplicate input tests; HTTP error tests; integration checks; accessibility review; configuration validation; dependency audit fixes; maintainability refactor; documentation; final regression fixes. Only commit actual changes. Prioritize gate recovery over new features. Confirm with organizers that a separate app addressing the Explorer subject is eligible for your team's registration.

## Verification and limitations

Local tests were run in Python 3.13: 15 passed; app.py statement coverage 97%; combined test and app coverage 98.48%. The official SonarCloud gate, dependency audit, registration, public repo, branch protection, commit history and leaderboard have not been executed or confirmed. The proposed independent pre-merge workflow requires your credentials and actual project configuration. No claim of a Toyota score is made. The local WSGI server is for development only.

Official rules: https://github.com/Haingue/nuitdelinfo2026


## Mission Assurance Lab

Open `/assurance` from the original checklist. Choose an environment, verify controls, and rehearse a communication, power, navigation or compound failure. The Digital Andon shows the baseline and simulated state and lists corrective actions in priority order. Download a plain-text briefing or print the page for an offline record. All scenarios are educational, stateless simulations; no safety certification, live sensors, real rescue dispatch or personal data is involved. No new runtime package is required.

The separate pre-merge workflow pins upstream actions and requires the actual registered SonarCloud gate. The Toyota-generated identity workflow must remain unchanged. The branch protection setting is a GitHub administrator responsibility: require the observed `FieldReady quality gate` check, require PRs and disable bypass. Do not bypass a failing gate.
