"""Deterministic expedition rehearsal. No sensor or safety certification."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    key: str
    label: str
    critical: bool
    action: str


COMMON = (
    Check('radio', 'Primary communication verified', True, 'Verify contact with base before departure.'),
    Check('navigation', 'Offline route available', True, 'Load and verify the planned route.'),
    Check('power', 'Backup energy verified', True, 'Verify a separate backup power source.'),
    Check('water', 'Supply inventory verified', True, 'Review the supply plan with the team.'),
    Check('briefing', 'Team briefing complete', False, 'Share mission objectives and check-in plan.'),
)
PROFILES = {
    'polar': ('Polar traverse', Check('shelter', 'Emergency shelter verified', True, 'Inspect the shelter against the mission plan.')),
    'desert': ('Desert traverse', Check('reserve', 'Reserve supplies verified', True, 'Review the reserve allocation with the team.')),
    'mountain': ('Mountain survey', Check('route', 'Alternative route reviewed', True, 'Review the alternative route with base.')),
}


def profile_for(key):
    """Select an allowlisted profile, falling back to polar rehearsal."""
    return key if key in PROFILES else 'polar'


def checks_for(profile):
    return COMMON + (PROFILES[profile_for(profile)][1],)


@dataclass(frozen=True)
class Assessment:
    verified: tuple
    blockers: tuple
    recommendations: tuple

    @property
    def status(self):
        if self.blockers:
            return 'STOP'
        if self.recommendations:
            return 'REVIEW'
        return 'CHECKS COMPLETE'


def evaluate(profile, selected):
    """Apply a rehearsal-only stop rule; unchecked critical controls block readiness."""
    checks = checks_for(profile)
    chosen = set(selected)
    verified = tuple(check for check in checks if check.key in chosen)
    missing = tuple(check for check in checks if check.key not in chosen)
    return Assessment(verified, tuple(c for c in missing if c.critical),
                      tuple(c for c in missing if not c.critical))


DRILLS = {
    'normal': ('No injected failure', ()),
    'comms': ('Primary communication unavailable', ('radio',)),
    'energy': ('Backup power unavailable', ('power',)),
    'navigation': ('Offline navigation unavailable', ('navigation',)),
    'compound': ('Communication and backup power unavailable', ('radio', 'power')),
}


def drill_for(key):
    return key if key in DRILLS else 'normal'


def rehearse(profile, selected, drill):
    """Remove failed controls in a simulated incident without mutating the input."""
    failures = DRILLS[drill_for(drill)][1]
    return evaluate(profile, set(selected).difference(failures))


def recovery_plan(result):
    """Return critical corrections before optional recommendations."""
    return tuple((check.label, check.action) for check in result.blockers + result.recommendations)


def briefing(profile, selected, drill):
    """Create a portable, deterministic rehearsal record with explicit simulation status."""
    profile, drill = profile_for(profile), drill_for(drill)
    before, after = evaluate(profile, selected), rehearse(profile, selected, drill)
    lines = ['FIELDREADY / REHEARSAL BRIEFING', 'EDUCATIONAL SIMULATION ONLY',
             f'Profile: {PROFILES[profile][0]}', f'Injected failure: {DRILLS[drill][0]}',
             f'Baseline: {before.status}', f'After rehearsal: {after.status}',
             f'Verified controls: {len(after.verified)}/{len(checks_for(profile))}', '', 'Corrective actions:']
    lines.extend(f'- {label}: {action}' for label, action in recovery_plan(after))
    return '\n'.join(lines) + '\n'
