# Milestone Map

A saved transcript-replay inspector inspired by Seth Landsman and Richard Alterman's historical work on transcription and replay for groupware analysis. Compare milestone placements, inspect the restored state and missing suffix, replay component states and export the complete episode with evidence identifiers.

Start with episode 2889 (early calibration, late evaluation). Calibrated snapshots use 984 modeled transition-work units versus 200 under the uniform-work control, while both reconstruct identical requested states. The controls and retained cases demonstrate a navigation-shift failure, not a measured latency claim.

## Reproduce

Python 3.12 or later, standard library only. Original execution used Python 3.14.7 on macOS. No legacy toolkit, model, network service or external dataset is needed for this bounded authored study.

```sh
python3 research/check.py
python3 research/controls.py --skip-replay
python3 research/fresh_check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

The independent checker uses last-event state semantics and exhaustive milestone combinations, without importing the scorer or reusing its dynamic program. `fresh_check.py` runs two fresh studies in temporary directories, checks same-environment bytes, independently validates fresh outputs, compares their values/aggregates to the preserved originals and confirms original hashes remain unchanged. Cross-environment numerical agreement and same-environment byte replay are distinct checks.

For a separate run, use `python3 research/study.py --output /new/empty/path`, then `python3 research/check.py --results /path --report /path/check.json`. The scorer refuses to overwrite study.json. The frozen generator documents the input construction and refuses to overwrite the cohort; do not rerun it for routine reproduction.

The browser displays saved prefix states and receipt data, computes displayed differences and advances an optional controlled playback timer. It does not execute THYME/SAGE. Autoplay has pause, ends at the last request and is disabled when reduced motion is requested. Exact milestone requests require zero event applications. Full requested-state hashes are distinct from any intermediate viewed state and from the export's file checksum.

Read FINDINGS.md, PROTOCOL.md, SOURCES.md, DEVIATIONS.md, DESIGN.md, QA.md and NOTICE.md for scope and attribution. The historical paper's contradictory printed suffix inequality is explicitly interpreted using its surrounding prose, not silently presented as executed upstream code.
