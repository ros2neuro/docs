function simulate_evaluation
%SIMULATE_EVALUATION  Redoes in MATLAB a recorded evaluation of ros2neuro (QDA decoder) and compares the outcome of every trial with the recorded one.
%
%   simulate_evaluation                 % replays the GDF that is next to this file
%
%   From the GDF only the signal and the events are used. Chain: Laplacian -> band-pass -> Welch PSD -> QDA -> exponential integrator -> thresholds,
%   with the r2n_* functions of ../../matlab, the parameters of config/ and the model of model/. For every trial the first threshold touched after
%   CFeedback is searched over the WHOLE timeout (not stopped at the recorded outcome); Timeout if none. Two figures (PNG in runs/): the whole
%   run and every trial, both divided into fixation, cue, continuous feedback and outcome, with the reset of the integrator at CFeedback.
%   Needs BIOSIG (BIOSIG_PATH, default ~/Local/Matlab/biosig) and the Signal Processing Toolbox.

here = fileparts(mfilename('fullpath')); cfg = fullfile(here, 'config');
bio = getenv('BIOSIG_PATH'); if isempty(bio), bio = fullfile(getenv('HOME'), 'Local', 'Matlab', 'biosig'); end
addpath(fullfile(here, '..', '..', 'matlab'), fullfile(bio, 't200_FileAccess'), fullfile(bio, 't210_Events'), fullfile(bio, 't250_ArtifactPreProcessingQualityControl'));
found = dir(fullfile(here, '*.gdf'));
if numel(found) ~= 1, error('simulate_evaluation: put one GDF of an evaluation next to this file (found %d in %s)', numel(found), here); end
gdf_file = fullfile(here, found.name);

%% parameters (config/): one temporary yaml per node section, because the nodes repeat the same keys
yml = [fileread(fullfile(cfg, 'psd_pipeline.yaml')) newline '/end:']; sec = struct();
for nm = {'filters_lap', 'filters_band', 'welch'}
    sec.(nm{1}) = [tempname '.yaml']; fid = fopen(sec.(nm{1}), 'w'); fwrite(fid, regexp(yml, ['/' nm{1} ':[^\n]*\n.*?(?=\n/)'], 'match', 'once')); fclose(fid);
end
layout = fullfile(cfg, 'layout.yaml'); integ = fullfile(cfg, 'integrator_exponential.yaml');
classes = r2n_yaml_value(layout, 'classes'); thresholds = r2n_yaml_value(layout, 'thresholds'); K = numel(classes);
timeout = r2n_yaml_value(fullfile(cfg, 'protocol.yaml'), 'duration.timeout') / 1000;
alpha = r2n_yaml_value(integ, 'integrator.params.alpha');
boom = r2n_yaml_value(fullfile(cfg, 'protocol.yaml'), 'duration.boom') / 1000;
if ~endsWith(r2n_yaml_value(integ, 'integrator.type'), 'Exponential') || r2n_yaml_value(integ, 'integrator.rejection') >= 0 || r2n_yaml_value(integ, 'integrator.reset_event') ~= 781
    error('simulate_evaluation: only the exponential integrator with rejection off and reset on CFeedback (781) is simulated');
end

%% the GDF: signal (the EEG channels of the acquisition, by label) and events
[s, h] = sload(gdf_file); fs = h.SampleRate;
hop = round(fs / r2n_yaml_value(fullfile(cfg, 'acquisition.yaml'), 'acquisition.framerate'));        % samples per frame
labels = regexp(fileread(fullfile(cfg, 'acquisition.yaml')), 'acquisition\.sensors\.eeg\.labels:\s*\[([^\]]*)\]', 'tokens', 'once');   % a list of names
labels = strtrim(strsplit(labels{1}, ','));
[found, chan] = ismember(labels, strtrim(cellstr(h.Label))'); if ~all(found), error('simulate_evaluation: channels missing in the GDF'); end
x = single(s(:, chan)); typ = double(h.EVENT.TYP); pos = double(h.EVENT.POS) - 1; dur = double(h.EVENT.DUR);                    % pos: 0-based sample; BIOSIG turns the "+Off" (id + 32768) into dur

%% filters -> Welch -> QDA, one prediction per frame
y = r2n_laplacian(x, r2n_yaml_value(sec.filters_lap, 'filters.laplacian.layout'));
for nm = {'hp', 'lp'}
    kind = 'low'; if strcmp(r2n_yaml_value(sec.filters_band, ['filters.' nm{1} '.type']), 'highpass'), kind = 'high'; end
    y = r2n_butterworth(y, kind, r2n_yaml_value(sec.filters_band, ['filters.' nm{1} '.order']), r2n_yaml_value(sec.filters_band, ['filters.' nm{1} '.cutoff']), fs);
end
wy = @(key) r2n_yaml_value(sec.welch, ['processing.params.' key]);
w = struct('fs', wy('samplerate'), 'length', wy('wlength'), 'overlap', wy('overlap'), 'window', wy('wtype'), 'freqs', str2num(wy('frequencies'))); %#ok<ST2NM>
buffer = wy('buffer'); nframes = floor(size(y, 1) / hop); first = ceil(buffer / hop);
f = dir(fullfile(here, 'model', '*.r2nd')); model = r2n_qda_read(fullfile(f(1).folder, f(1).name));
[found, order] = ismember(classes, str2double(model.classes)); if ~all(found), error('simulate_evaluation: the classes of the model are not the ones of layout.yaml'); end
prob = nan(nframes, K, 'single');
for k = first:nframes
    p = r2n_qda_predict(model, single(reshape(r2n_welch(double(y(k*hop - buffer + 1:k*hop, :)), w), 1, [])));
    prob(k, :) = p(order);
end
for nm = fieldnames(sec)', delete(sec.(nm{1})); end

%% integrator: reset at every CFeedback (first frame stamped after the event); control normalizes the values
cfi = find(typ == 781); resets = floor(pos(cfi)' / hop) + 2;
v = double(r2n_integrator_exponential(prob, alpha, resets, first, hop, fs)); v = v ./ sum(v, 2);
t = (0:nframes-1)' * hop / fs;                                          % time of a frame: its header stamp, from the first one

%% outcome of every trial
name = containers.Map({897, 898, 899}, {'Hit', 'Miss', 'Timeout'});
fprintf('\n%s\n  trial cue | MATLAB    at [s]  value | GDF       at [s] | GDF - MATLAB [ms]\n', gdf_file);
n = numel(cfi); trial = struct('tcf', {}, 'tout', {}, 'out', {}, 'cue', {}, 'cross', {}, 'start', {}, 'phases', {}); agree = 0;
for i = 1:n
    c = cfi(i); cue = typ(find(ismember(typ(1:c), classes), 1, 'last'));
    o = c + find(ismember(typ(c+1:end), [897 898 899]), 1); if isempty(o), n = i - 1; break, end
    tcf = pos(c) / fs; tout = pos(o) / fs; cross = 0;
    for k = resets(i):min(nframes, find(t <= tcf + timeout, 1, 'last'))
        win = r2n_threshold_winner(thresholds, v(k, :)); if win, cross = k; break, end
    end
    if cross, mine = 897 + (classes(win) ~= cue); tm = t(cross); value = v(cross, win); else, mine = 899; tm = tcf + timeout; value = max(v(k, :)); end
    agree = agree + (mine == typ(o));
    fprintf('  %5d %d | %-7s %8.3f  %.4f | %-7s %8.3f | %+8.1f\n', i, cue, name(mine), tm, value, name(typ(o)), tout, 1000 * (tout - tm));
    % the phases, from the events the manager and control wrote: each one lasts from its event to its "+Off"
    fix = find(typ(1:c) == 786, 1, 'last'); cued = find(typ(1:c) == cue, 1, 'last'); start = find(typ(1:c) == 1, 1, 'last');
    phases = [pos(fix), pos(fix) + dur(fix); pos(cued), pos(cued) + dur(cued)] / fs;
    phases = [phases; tcf, tout; tout, tout + dur(o) / fs];                      % fixation, cue, continuous feedback, outcome
    if dur(o) == 0, phases(4, 2) = tout + boom; end                              % the file closed before the end of the last outcome
    trial(i) = struct('tcf', tcf, 'tout', tout, 'out', typ(o), 'cue', cue, 'cross', cross, 'start', pos(start)/fs, 'phases', phases);
end
fprintf('  same outcome: %d of %d trials\n', agree, n);

%% figures: the whole run, and every trial from its Start to the end of its outcome
runs = fullfile(here, 'runs'); if ~isfolder(runs), mkdir(runs); end
cc = lines(K); outcome = containers.Map({897, 898, 899}, {[0.75 1 0.75], [1 0.75 0.75], [0.78 0.78 0.78]});
base = [0.91 0.86 0.96; 1 0.94 0.70; 0.86 0.93 0.98];                          % fixation, cue, continuous feedback
legend_names = {'fixation', 'cue', 'continuous feedback', 'outcome: Hit', 'outcome: Miss', 'outcome: Timeout'};
legend_colors = [base; outcome(897); outcome(898); outcome(899)];
% the integrator publishes its reset state (1/K) when it receives CFeedback: that point is added to the curves
tp = t; vp = v;
for i = n:-1:1
    a = find(tp < trial(i).tcf, 1, 'last');
    tp = [tp(1:a); trial(i).tcf; tp(a+1:end)]; vp = [vp(1:a, :); ones(1, K) / K; vp(a+1:end, :)];
end

fig = figure('Name', 'whole run', 'Position', [50 50 max(1800, 110 * n) 500]); ax = axes(fig); hold on; ylim([0 1]); xlim([0 t(end)]);
for i = 1:n
    shade(trial(i).phases, [base; outcome(trial(i).out)], 0);
    text(mean([trial(i).phases(1, 1), trial(i).phases(4, 2)]), 0.98, sprintf('%d %s\ncue %d', i, name(trial(i).out), trial(i).cue), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'top', 'FontSize', 7);
end
h = gobjects(1, K); for j = 1:K, h(j) = plot(tp, vp(:, j), 'Color', cc(j, :)); yline(thresholds(j), '--', 'Color', cc(j, :)); end
for j = 1:6, h(K + j) = patch(nan, nan, legend_colors(j, :), 'EdgeColor', 'none'); end
legend(h, [compose('class %d', classes), legend_names], 'Location', 'southoutside', 'Orientation', 'horizontal');
xlabel('time (s)'); ylabel('integrated probability'); title('MATLAB (curves): the whole run, divided as recorded online'); ax.Layer = 'top';
exportgraphics(fig, fullfile(runs, 'simulation_whole.png'), 'Resolution', 110);

fig = figure('Name', 'trials', 'Position', [80 80 1800 250 * ceil(n / 4) + 100]);
tl = tiledlayout(ceil(n / 4), 4, 'TileSpacing', 'compact', 'Padding', 'compact');
for i = 1:n
    nexttile; hold on; a = trial(i).tcf; b = trial(i).phases(4, 2); s = tp >= trial(i).start & tp <= b;
    shade(trial(i).phases, [base; outcome(trial(i).out)], a);
    h = gobjects(1, K);
    for j = 1:K
        h(j) = plot(tp(s) - a, vp(s, j), '.-', 'Color', cc(j, :));
        plot([0 trial(i).tout - a], [thresholds(j) thresholds(j)], '--', 'Color', cc(j, :));       % it counts only here
    end
    xline(0, 'k'); xline(trial(i).tout - a, 'r', 'LineWidth', 1.2);
    if trial(i).cross, plot(t(trial(i).cross) - a, max(v(trial(i).cross, :)), 'ko', 'MarkerFaceColor', 'y'); end
    ylim([0 1]); xlim([trial(i).start - a, b - a]); set(gca, 'Layer', 'top'); title(sprintf('%d: cue %d, %s', i, trial(i).cue, name(trial(i).out)));
    if i == 1
        for j = 1:6, h(K + j) = patch(nan, nan, legend_colors(j, :), 'EdgeColor', 'none'); end
        key = legend(h, [compose('class %d', classes), legend_names], 'Orientation', 'horizontal'); key.Layout.Tile = 'south';
    end
end
title(tl, 'black line = CFeedback (integrator reset), red line = outcome written online, yellow dot = threshold crossing in MATLAB');
xlabel(tl, 'time from CFeedback (s)'); ylabel(tl, 'integrated probability');
exportgraphics(fig, fullfile(runs, 'simulation_trials.png'), 'Resolution', 110);
end

function shade(phases, colors, zero)
% one coloured band per phase of a trial, with a line where it begins
for p = 1:size(phases, 1)
    x = phases(p, :) - zero;
    patch(x([1 2 2 1]), [0 0 1 1], colors(p, :), 'EdgeColor', 'none');
    plot(x([1 1]), [0 1], 'Color', [0.5 0.5 0.5], 'LineWidth', 0.5);
end
end
