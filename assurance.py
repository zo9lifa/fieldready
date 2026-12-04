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
