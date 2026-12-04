import pytest

from assurance import checks_for, profile_for, PROFILES


@pytest.mark.parametrize('profile,key', [('polar', 'shelter'), ('desert', 'reserve'), ('mountain', 'route')])
def test_profiles_have_specific_control(profile, key):
    checks = checks_for(profile)
    assert len(checks) == 6
    assert checks[-1].key == key
    assert len({check.key for check in checks}) == len(checks)


def test_unknown_profile_defaults_to_polar():
    assert profile_for('unknown') == 'polar'
    assert checks_for('unknown') == checks_for('polar')


from assurance import evaluate


def test_stop_on_missing_critical_controls():
    result = evaluate('polar', ['briefing'])
    assert result.status == 'STOP'
    assert len(result.blockers) == 5


def test_review_on_missing_noncritical_control():
    result = evaluate('polar', [c.key for c in checks_for('polar') if c.critical])
    assert result.status == 'REVIEW'
    assert len(result.recommendations) == 1


def test_complete_requires_every_control():
    result = evaluate('polar', [c.key for c in checks_for('polar')])
    assert result.status == 'CHECKS COMPLETE'


def test_duplicate_and_unknown_checks_do_not_inflate_completion():
    assert len(evaluate('polar', ['radio', 'radio', 'unknown']).verified) == 1
