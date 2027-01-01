"""Compare uninterrupted and checkpoint routes at the first differing step."""

import hashlib
import json
from itertools import zip_longest
from pathlib import Path

from authoring_contract import AuthoringError, diagnostic, read_json
from authoring_scenarios import checkpoint_bytes
from editor_model import child


def _observations(folder, name, fields=None):
    path = folder / name
    if path.stat().st_size > 8 * 1024 * 1024:
        raise AuthoringError('routes.evidence', 'The native trace exceeds the comparison limit.')
    by_step = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        step = row.pop('step')
        if fields is not None:
            row = {key: row[key] for key in fields}
        by_step.setdefault(step, []).append(row)
    return by_step


def _evidence(report_path):
    path = Path(report_path)
    report = read_json(path)
    if not report['setup'].get('state_sha256') or not report['steps']:
        raise AuthoringError('routes.evidence', 'The route has no step state evidence. Rebuild the scenario player and check its diagnostics.')
    actions_path = path.parent / 'replay.actions'
    if actions_path.stat().st_size > 4 * 1024 * 1024:
        raise AuthoringError('routes.evidence', 'The native input log exceeds the comparison limit.')
    actions = actions_path.read_text(encoding='utf-8').splitlines()
    if len(actions) > 120000:
        raise AuthoringError('routes.evidence', 'The native input log exceeds the comparison limit.')
    events = _observations(path.parent, 'events.jsonl')
    # Combat metrics restart from a midbattle save. Compare outcomes and final
    # rounds, which have the same meaning on both sides of the save boundary.
    battles = _observations(path.parent, 'combat.jsonl', ('encounter', 'outcome', 'rounds'))
    ticks = 0
    for index, step in enumerate(report['steps'], 1):
        end = step['ticks']
        if step['step'] != index or not ticks <= end <= len(actions) or not step.get('state_sha256'):
            raise AuthoringError('routes.evidence', 'Incomplete input or state evidence for route comparison.')
        step.update(input=actions[ticks:end], events=events.pop(index, []), battles=battles.pop(index, []))
        ticks = end
    report['initial_events'] = events.pop(0, [])
    if events or battles or ticks != len(actions):
        raise AuthoringError('routes.evidence', 'Native trace records could not be matched to route steps.')
    return report


def _first_pair(before, after):
    for index, (expected, actual) in enumerate(zip_longest(before, after), 1):
        if expected != actual:
            return dict(index=index, expected=expected, actual=actual)
    return None


def _different(key, before, after):
    if key in ('input', 'events', 'battles'):
        return _first_pair(before[key], after[key])
    if before[key] == after[key]:
        return None
    result = dict(expected=before[key], actual=after[key])
    if key == 'state_sha256':
        expected, actual = before['state'], after['state']
        # Show human-readable differences alongside the exact codec hash.
        # The runner's last-combat observation lives outside persisted state.
        fields = ['event', 'location', 'phase', 'credits', 'living', 'progress', 'rng', 'objectives',
                  'flags', 'variables', 'world', 'world_at', 'party', 'units', 'tick']
        result['fields'] = {field: dict(expected=expected.get(field), actual=actual.get(field))
                            for field in fields if expected.get(field) != actual.get(field)}
    return result


def compare_evidence(full_path, segments):
    """Align evidence by scenario step, omitting added setup-save steps."""
    if not segments:
        raise AuthoringError('routes.evidence', 'Compare at least one checkpoint continuation.')
    full = _evidence(full_path)
    cursor = 0
    initial = full['setup']
    anchor = dict(state=initial['initial_state'], state_sha256=initial['state_sha256'])
    segment_name = None
    local_step = 0

    def divergence(kind, detail, row, preferred=None):
        state = row['state']
        identity = state.get('event') if state.get('phase') in ('choice', 'text', 'complete') else None
        location = None if identity else state.get('location')
        if preferred:
            identity, location = preferred.get('object_id'), preferred.get('location')
        point = f'uninterrupted step {cursor}' if cursor else 'new-game state'
        difference = diagnostic(AuthoringError('routes.diverged', f'{kind} differs at {point}.',
                                              f'$.steps[{cursor - 1}]' if cursor else '$', identity, location))
        difference.update(kind=kind, full_step=cursor, segment=segment_name, segment_step=local_step,
                          tick=state.get('tick'), difference=detail)
        return dict(status='diverged', compared_steps=cursor, first_difference=difference)

    for segment_name, report_path, step_count in segments:
        segment = _evidence(report_path)
        if any(segment[key] != full[key] for key in ('project_id', 'revision', 'runtime_sha256')):
            raise AuthoringError('routes.evidence', 'Compare evidence from the same project revision and runner.')
        start = segment['setup']
        current = dict(state=start['initial_state'], state_sha256=start['state_sha256'])
        local_step = 0
        detail = _different('state_sha256', anchor, current)
        if detail is not None:
            return divergence('Checkpoint start state' if cursor else 'Starting state', detail, current)
        detail = _first_pair(full['initial_events'] if not cursor else [], segment['initial_events'])
        if detail is not None:
            return divergence('Starting events', detail, current)
        for local_step, after in enumerate(segment['steps'][:step_count], 1):
            cursor += 1
            if cursor > len(full['steps']):
                return divergence('Reached steps', dict(expected=None, actual=cursor), after,
                                  next(iter(full['diagnostics']), None))
            before = full['steps'][cursor-1]
            for key, label in (('input', 'Ordinary input'), ('events', 'Event trace'), ('battles', 'Battle outcomes'),
                               ('state_sha256', 'Saved state'), ('ok', 'Step result')):
                detail = _different(key, before, after)
                if detail is not None:
                    preferred = next(iter(segment['diagnostics']), None) if not after['ok'] else None
                    return divergence(label, detail, after, preferred)
            anchor = before
            if not after['ok']:
                # Both executions failed the same step. Keep their original
                # assertion diagnostics and avoid reporting a passing check.
                return dict(status='incomplete', compared_steps=cursor, first_difference=None)
        if segment_name is not None:
            # The segmented setup has one extra save/reload operation. Its
            # resulting payload must still equal the uninterrupted boundary.
            if len(segment['steps']) != step_count + 1:
                raise AuthoringError('routes.evidence', 'Setup evidence is missing its saved boundary.')
            saved = segment['steps'][step_count]
            if saved['input'] or saved['events'] or saved['battles'] or not saved.get('checkpoint'):
                return divergence('Checkpoint actions', dict(expected='save and reload only', actual=saved), saved)
            detail = _different('state_sha256', anchor, saved)
            if detail is not None:
                return divergence('Checkpoint save state', detail, saved)
        elif len(segment['steps']) != step_count:
            raise AuthoringError('routes.evidence', 'The continuation did not reach all declared steps.')
    if cursor != len(full['steps']) or full['status'] != 'passed' or segment['status'] != 'passed':
        return dict(status='incomplete', compared_steps=cursor, first_difference=None)

    def saved_bytes(path, report):
        return checkpoint_bytes(child(Path(path).parent, report['result']['save']))

    expected = saved_bytes(full_path, full)
    actual = saved_bytes(report_path, segment)
    if expected != actual:
        return divergence('Final save bytes', dict(expected=hashlib.sha256(expected).hexdigest(),
                                                   actual=hashlib.sha256(actual).hexdigest()), anchor)
    return dict(status='matched', compared_steps=cursor, first_difference=None, exact_final_save=True,
                uninterrupted_ticks=full['result']['ticks'], continuation_ticks=segment['result']['ticks'],
                setup_ticks=full['result']['ticks']-segment['result']['ticks'])
