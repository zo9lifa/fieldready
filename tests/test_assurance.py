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
