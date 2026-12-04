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


from assurance import drill_for, rehearse


@pytest.mark.parametrize('drill,count', [('normal', 0), ('comms', 1), ('energy', 1), ('navigation', 1), ('compound', 2)])
def test_drill_removes_only_simulated_failed_controls(drill, count):
    selected = [c.key for c in checks_for('polar')]
    result = rehearse('polar', selected, drill)
    assert len(result.blockers) == count
    assert len(selected) == 6


def test_unknown_drill_is_normal():
    assert drill_for('bad') == 'normal'


from assurance import recovery_plan


def test_recovery_plan_prioritizes_critical_checks():
    plan = recovery_plan(evaluate('polar', []))
    assert plan[0][0] == 'Primary communication verified'
    assert plan[-1][0] == 'Team briefing complete'
    assert all(action for _, action in plan)


def test_complete_assessment_has_no_recovery_actions():
    assert recovery_plan(evaluate('polar', [c.key for c in checks_for('polar')])) == ()


from assurance import briefing


def test_briefing_records_before_and_after_without_untrusted_values():
    result = briefing('polar', [c.key for c in checks_for('polar')] + ['<script>'], 'compound')
    assert 'Baseline: CHECKS COMPLETE' in result
    assert 'After rehearsal: STOP' in result
    assert 'EDUCATIONAL SIMULATION ONLY' in result
    assert '<script>' not in result
