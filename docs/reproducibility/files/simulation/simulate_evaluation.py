#!/usr/bin/env python3
"""Redoes in Python a recorded evaluation of ros2neuro (deep-learning decoder) and compares the outcome of every trial with the recorded one.

    python3 simulate_evaluation.py        # replays the GDF that is next to this script; run it in the container (torch, braindecode, mne)

From the GDF only the signal and the events are used. Chain: band-pass -> window of the last samples -> network -> exponential integrator ->
thresholds, with the r2n_* functions of ../../python, the parameters of config/ and the model of model/. For every trial the first threshold
touched after CFeedback is searched over the WHOLE timeout (not stopped at the recorded outcome); Timeout if none. Two figures (PNG in runs/):
the whole run and every trial, both divided into fixation, cue, continuous feedback and outcome, with the reset of the integrator at CFeedback.
"""
import glob
import os
import sys

import matplotlib
if not os.environ.get('DISPLAY'):
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mne
import numpy as np
import yaml
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'python'))
from r2n_braindecode_load import r2n_braindecode_load
from r2n_braindecode_predict import r2n_braindecode_predict
from r2n_butterworth import r2n_butterworth
from r2n_integrator_exponential import r2n_integrator_exponential
from r2n_threshold_winner import r2n_threshold_winner

CODES = {'LEFT_HAND': 769, 'RIGHT_HAND': 770, 'BOTH_FEET': 771, 'BOTH_HANDS': 773, 'REST': 783}
NAMES = {897: 'Hit', 898: 'Miss', 899: 'Timeout'}
COLORS = {897: '#bfffbf', 898: '#ffbfbf', 899: '#c8c8c8'}
FIXATION, CUE, FEEDBACK = '#e8dcf5', '#fff0b3', '#dcecfb'
LEGEND = [('fixation', FIXATION), ('cue', CUE), ('continuous feedback', FEEDBACK), ('outcome: Hit', COLORS[897]),
          ('outcome: Miss', COLORS[898]), ('outcome: Timeout', COLORS[899])]


def params(file, node):
    with open(os.path.join(HERE, 'config', file)) as f:
        return yaml.safe_load(f)[node]['ros__parameters']


def main():
    found = glob.glob(os.path.join(HERE, '*.gdf'))
    if len(found) != 1:
        sys.exit('put one GDF of an evaluation next to this script (found %d in %s)' % (len(found), HERE))
    gdf = found[0]

    # ---- parameters (config/)
    layout = params('layout.yaml', '/**')
    classes, thresholds = layout['classes'], layout['thresholds']
    acq = params('acquisition.yaml', '/acquisition')
    chain = params('pipeline.yaml', '/filters')
    window = params('pipeline.yaml', '/buffer')['processing.params.buffer']
    integ = params('integrator_exponential.yaml', '/integrator')
    timeout = params('protocol.yaml', '/control')['duration.timeout'] / 1000
    boom = params('protocol.yaml', '/manager')['duration.boom'] / 1000
    if (not integ['integrator.type'].endswith('Exponential') or integ['integrator.rejection'] >= 0
            or integ['integrator.reset_event'] != 781):
        sys.exit('only the exponential integrator with rejection off and reset on CFeedback (781) is simulated')

    # ---- the GDF: signal (the EEG channels of the acquisition, by label) and events
    rec = mne.io.read_raw_gdf(gdf, preload=True, verbose='error')
    fs = rec.info['sfreq']
    hop = int(round(fs / acq['acquisition.framerate']))                          # samples per frame
    labels = acq['acquisition.sensors.eeg.labels']
    scale = np.array(rec._raw_extras[0]['units'])[[rec.ch_names.index(c) for c in labels]]     # the factor mne applied (1 when it keeps uV)
    x = (rec.get_data(picks=labels).T / scale).astype(np.float32)                # back to the values of the file: uV, as ros2neuro
    typ = np.array([int(a['description']) for a in rec.annotations])
    pos = np.array([int(round(a['onset'] * fs)) for a in rec.annotations])       # 0-based sample of every event

    # ---- band-pass -> window -> network, one prediction per frame
    for name in chain['filters.chain']:
        kind = 'high' if chain['filters.%s.type' % name] == 'highpass' else 'low'
        x = r2n_butterworth(x, kind, chain['filters.%s.order' % name], chain['filters.%s.cutoff' % name], fs)[0]
    model = r2n_braindecode_load(os.path.join(HERE, 'model'))
    fields = [CODES.get(f, f) for f in model['fields']]
    order = [fields.index(c) for c in classes]
    nframes, first = len(x) // hop, -(-window // hop) - 1                        # first: 0-based frame of the first full window
    prob = np.full((nframes, len(classes)), np.nan, np.float32)
    frames = np.arange(first, nframes)
    for i in range(0, len(frames), 256):
        batch = frames[i:i + 256]
        windows = np.stack([x[(k + 1) * hop - window:(k + 1) * hop] for k in batch])
        prob[batch] = r2n_braindecode_predict(model, windows, labels)[:, order]

    # ---- integrator: reset at every CFeedback (first frame stamped after the event); control normalizes the values
    cfs = np.where(typ == 781)[0]
    resets = [pos[c] // hop + 1 for c in cfs]
    v, _ = r2n_integrator_exponential(prob, integ['integrator.params.alpha'], resets, first)
    v = v / v.sum(axis=1, keepdims=True)
    t = np.arange(nframes) * hop / fs                                            # time of a frame: its header stamp, from the first one

    # ---- outcome of every trial
    print('\n%s\n  trial cue | Python    at [s]  value | GDF       at [s] | GDF - Python [ms]' % gdf)
    trials, agree = [], 0
    for i, (c, reset) in enumerate(zip(cfs, resets)):
        cue = [e for e in typ[:c] if e in classes][-1]
        after = [j for j in range(c + 1, len(typ)) if typ[j] in NAMES]
        if not after:
            break
        out, tcf, tout = typ[after[0]], pos[c] / fs, pos[after[0]] / fs
        cross, win, last = -1, -1, reset
        for k in range(reset, nframes):
            if t[k] > tcf + timeout:
                break
            last, win = k, r2n_threshold_winner(thresholds, v[k])
            if win >= 0:
                cross = k
                break
        if cross >= 0:
            mine, tm, value = 897 + int(classes[win] != cue), t[cross], v[cross, win]
        else:
            mine, tm, value = 899, tcf + timeout, v[last].max()
        agree += int(mine == out)
        print('  %5d %d | %-7s %8.3f  %.4f | %-7s %8.3f | %+8.1f' % (i + 1, cue, NAMES[mine], tm, value, NAMES[out], tout, 1000 * (tout - tm)))
        # the phases, from the events the manager and control wrote; each one ends with its "+Off" (id + 32768)
        def off(j, otherwise):
            return next((pos[m] / fs for m in range(j + 1, len(typ)) if typ[m] == typ[j] + 32768), otherwise)

        def last_before(code):
            return max(m for m in range(c) if typ[m] == code)

        fix, cued, start = last_before(786), last_before(cue), last_before(1)
        phases = [(pos[fix] / fs, off(fix, pos[cued] / fs), FIXATION), (pos[cued] / fs, off(cued, tcf), CUE),
                  (tcf, tout, FEEDBACK), (tout, off(after[0], tout + boom), COLORS[out])]
        trials.append((tcf, tout, out, cue, cross, pos[start] / fs, phases))
    print('  same outcome: %d of %d trials' % (agree, len(trials)))

    # ---- figures: the whole run, and every trial from its Start to the end of its outcome
    runs = os.path.join(HERE, 'runs')
    os.makedirs(runs, exist_ok=True)
    # the integrator publishes its reset state (1/K) when it receives CFeedback: that point is added to the curves
    tp, vp = t, v
    for tcf in reversed([trial[0] for trial in trials]):
        i = np.searchsorted(tp, tcf)
        tp, vp = np.insert(tp, i, tcf), np.insert(vp, i, 1 / len(classes), axis=0)
    legend = [Patch(color=color, label=label) for label, color in LEGEND]

    def shade(ax, phases, zero):
        for a, b, color in phases:
            ax.axvspan(a - zero, b - zero, color=color, lw=0, zorder=0)
            ax.axvline(a - zero, color='#808080', lw=0.5, zorder=1)

    fig, ax = plt.subplots(figsize=(max(18, 1.1 * len(trials)), 5))
    for i, (tcf, tout, out, cue, _, _, phases) in enumerate(trials):
        shade(ax, phases, 0)
        ax.text((phases[0][0] + phases[-1][1]) / 2, 0.98, '%d %s\ncue %d' % (i + 1, NAMES[out], cue), ha='center', va='top', fontsize=7)
    curves = [ax.plot(tp, vp[:, j], color='C%d' % j, lw=0.8, label='class %d' % c)[0] for j, c in enumerate(classes)]
    for j in range(len(classes)):
        ax.axhline(thresholds[j], color='C%d' % j, ls='--', lw=0.8)
    ax.set(ylim=(0, 1), xlim=(0, t[-1]), xlabel='time (s)', ylabel='integrated probability',
           title='Python (curves): the whole run, divided as recorded online')
    ax.legend(handles=curves + legend, loc='upper center', bbox_to_anchor=(0.5, -0.12), ncol=8, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(runs, 'simulation_whole.png'), dpi=100)

    rows = (len(trials) + 3) // 4
    fig, axes = plt.subplots(rows, 4, figsize=(20, 2.6 * rows), squeeze=False)
    for ax in axes.flat[len(trials):]:
        ax.axis('off')
    for i, (ax, (tcf, tout, out, cue, cross, start, phases)) in enumerate(zip(axes.flat, trials)):
        end = phases[-1][1]
        s = (tp >= start) & (tp <= end)
        shade(ax, phases, tcf)
        for j in range(len(classes)):
            ax.plot(tp[s] - tcf, vp[s, j], '.-', color='C%d' % j, ms=3, label='class %d' % classes[j])
            ax.plot([0, tout - tcf], [thresholds[j]] * 2, color='C%d' % j, ls='--', lw=1)   # it counts only here
        ax.axvline(0, color='black', lw=1)
        ax.axvline(tout - tcf, color='r', lw=1.2)
        if cross >= 0:
            ax.plot(t[cross] - tcf, v[cross].max(), 'ko', mfc='yellow')
        ax.set(ylim=(0, 1), xlim=(start - tcf, end - tcf), title='%d: cue %d, %s' % (i + 1, cue, NAMES[out]))
    fig.suptitle('black line = CFeedback (integrator reset), red line = outcome written online, yellow dot = threshold crossing in Python; '
                 'x: time from CFeedback (s)')
    fig.legend(handles=axes.flat[0].get_legend_handles_labels()[0] + legend, loc='lower center', ncol=8)
    fig.tight_layout(rect=(0, 0.3 / (2.6 * rows) * 1.2, 1, 1))
    fig.savefig(os.path.join(runs, 'simulation_trials.png'), dpi=100)
    plt.show()


if __name__ == '__main__':
    main()
