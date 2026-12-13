# Diagram and walkthrough sources

The SVGs in `docs/media/` are generated; edit these files, not the SVGs directly.

- `kit.py`: shared style (dark grid, light rounded panels with colored borders, pill labels, flat icons, dashed flowing arrows, and moving dots). Animations are pure CSS, so they play inside an `<img>` on GitHub.
- `diagrams.py`: the four standalone architecture diagrams (`how-it-works.svg`, `inspect-scout.svg`, `afterstate.svg`, `flightrec.svg`).
- `walkthrough.py`: the full looping walkthrough composed of scenes and all four diagrams. `facts.json` holds the metrics shown in the "Measured, Not Promised" scene, sourced from `results/v1.0.0/metrics.json`.

```bash
cd docs/media/src
python3 diagrams.py ..
python3 walkthrough.py ../walkthrough.svg facts.json
```
