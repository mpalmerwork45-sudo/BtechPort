"""Retain the original DOS observations and keys across outdoor clock changes."""
from pathlib import Path
import tempfile
from contextlib import contextmanager

# Independent schedule from 0000:01F4 and the immediate keyboard path 002D.
# The archived M2 .actions files encoded one update per four simulation ticks.
# Keep those files intact, including the keys used by historical SDL replays.
PERIOD, PER_TICK = 1100, 224


def idle_ticks(frames, phase=0):
    return (frames * PERIOD - phase + PER_TICK - 1) // PER_TICK


def timed_inputs(fixture, path):
    """Adjust just the outdoor waits in a freshly loaded reference fixture."""
    lines = path.read_text().splitlines()
    if fixture['checkpoints'][0]['mode'] != 'local-exploration':
        return lines  # Controlled shop and lounge prerequisites lack a town clock.
    previous, counter, begin, phase = 'local-exploration', 249, 0, 0
    output, remap = [], {}
    for row in fixture['checkpoints']:
        end = row['tick']
        segment = lines[begin:end]
        steps = (counter-row['loop_timer']) % 256
        now = row['mode']
        if previous == 'local-exploration' or now == 'local-exploration':
            keys = [v for v in segment if v != 'idle']
            outdoor = 0
            if previous == 'local-exploration':
                # The key that reaches the door defers its outdoor update.
                outdoor = len(keys)-int(now=='entry-confirm')
                if now=='building' and keys==['down','up','accept']:
                    outdoor = 1  # Walk outside, reach the door, accept indoors.
            if not 0 <= outdoor <= steps or len(segment)-len(keys) != 4*steps-outdoor:
                raise ValueError('Unexpected archived outdoor interval at '+row['label'])
            # Inputs update immediately and reset the fractional retrace wait.
            count = idle_ticks(steps-outdoor, phase)
            idle = ['idle']*count
            segment = idle+keys if previous=='local-exploration' else keys+idle
            phase = 0 if outdoor else (phase + count*PER_TICK) % PERIOD
        output.extend(segment)
        row['tick'] = remap[end] = len(output)
        previous, counter, begin = now, row['loop_timer'], end
    if begin != len(lines):
        raise ValueError('Unobserved trailing reference actions')
    for point in fixture.get('rng_preconditions', []):
        point['tick'] = remap[point['tick']]
    for wait in fixture.get('cutscene_waits', []):
        # Film delays are independent of outdoor time. Move only their origin.
        end = wait['trigger_tick'] + wait['idle_ticks']
        wait['trigger_tick'] = remap[end] - wait['idle_ticks']
    return output


@contextmanager
def timed_replay(fixture, source):
    with tempfile.TemporaryDirectory(prefix='btp-clock-') as folder:
        path = Path(folder)/source.name
        path.write_text(''.join(a+'\n' for a in timed_inputs(fixture,source)))
        yield path
