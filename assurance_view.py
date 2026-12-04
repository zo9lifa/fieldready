"""Server-rendered mission rehearsal views."""
from html import escape
from urllib.parse import urlencode

from assurance import DRILLS, PROFILES, checks_for, drill_for, evaluate, profile_for, recovery_plan, rehearse


def options(values, current):
    return ''.join(f'<option value="{escape(key)}"{" selected" if key == current else ""}>{escape(value[0])}</option>'
                   for key, value in values.items())


def control_rows(profile, selected):
    rows = []
    for check in checks_for(profile):
        checked = ' checked' if check.key in selected else ''
        priority = 'Critical' if check.critical else 'Recommended'
        rows.append(f'<label class="control"><input type="checkbox" name="item" value="{escape(check.key)}"{checked}>'
                    f'<span>{escape(check.label)}<small>{priority}</small></span></label>')
    return ''.join(rows)


def action_rows(result):
    if not recovery_plan(result):
        return '<p>No unverified controls in this rehearsal.</p>'
    return '<ol class="actions">' + ''.join(f'<li><strong>{escape(label)}</strong><p>{escape(action)}</p></li>'
                                            for label, action in recovery_plan(result)) + '</ol>'


def briefing_url(profile, drill, selected):
    allowed = [check.key for check in checks_for(profile) if check.key in selected]
    return '/assurance/brief?' + urlencode({'profile': profile, 'drill': drill, 'item': allowed}, doseq=True)


def assurance_page(profile, selected, drill):
    profile, drill = profile_for(profile), drill_for(drill)
    baseline = evaluate(profile, selected)
    result = rehearse(profile, selected, drill)
    profile_options, drill_options = options(PROFILES, profile), options(DRILLS, drill)
    rows, actions = control_rows(profile, selected), action_rows(result)
    link = escape(briefing_url(profile, drill, selected), quote=True)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>FieldReady / Mission Assurance</title>
<link rel="stylesheet" href="/assets/fieldready.css"></head><body><a class="skip" href="#content">Skip to content</a>
<main id="content" class="console"><header class="console-header"><strong>FIELDREADY / ASSURANCE</strong><span>SIMULATION MODE</span></header>
<nav><a href="/">Equipment checklist</a></nav><h1>Stop before<br>failure.</h1>
<p>Rehearse departure controls, introduce simulated faults, and identify the corrective actions needed before the next review.</p>
<div class="console-grid"><section><h2>01 / Mission configuration</h2><form action="/assurance" method="get">
<label class="select-label">Environment<select name="profile">{profile_options}</select></label>
<fieldset><legend>Verified controls</legend>{rows}</fieldset>
<label class="select-label">Failure rehearsal<select name="drill">{drill_options}</select></label>
<button type="submit">Run assurance review</button></form></section>
<div><section><h2>02 / Digital Andon</h2><div class="status status-{result.status.split()[0].lower()}" role="status">{result.status}</div>
<p>Baseline: {baseline.status} · Simulated: {result.status}</p><p>{len(result.verified)}/{len(checks_for(profile))} controls verified after fault injection.</p>
<progress aria-label="Verified controls" value="{len(result.verified)}" max="{len(checks_for(profile))}"></progress></section>
<section><h2>03 / Corrective action queue</h2>{actions}<a class="brief-link" href="{link}">Download rehearsal briefing</a></section></div></div>
<footer>Educational simulation. No real telemetry, emergency dispatch or certification of expedition safety. Do not enter personal or sensitive information.</footer></main></body></html>'''
