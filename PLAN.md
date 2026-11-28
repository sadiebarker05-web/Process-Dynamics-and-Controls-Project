# Process Dynamics and Control Project – Planning Document

## Purpose
Self-contained interactive HTML teaching page that demonstrates cascade control on a linear transfer-function model of two tanks in series. Users toggle cascade on/off, apply an inlet-flow disturbance, and see why the secondary loop improves disturbance rejection. All plots are properly labelled, every variable is identifiable, and sidebar controls update every plot in real time. Additional process diagrams explain the system.

**Visual requirement (added):** Include a clear visual (block diagram or animated schematic) that shows how the control process works, especially the difference between single-loop and cascade.

## Locked decisions & defaults used
- Model: linear transfer functions (user choice).
- Audience & style: undergraduate chemical engineering students who know Python; textbook/Distill.pub look; KaTeX math; Plotly; journal-formal register; symbols defined before first use.
- Tabs (user + PDF alignment):
  1. Interactive / App – diagrams, live graphs, conceptual explanations.
  2. Python – full step-by-step readable code that runs live with the sidebar inputs (Pyodide).
  3. Formula ↔ Code – side-by-side matching of key equations to the corresponding Python lines.
- Validation: comparison against a second independent method + on-page self-test with stated tolerances.
- Implementation: Python reference only via Pyodide (live runs kept reasonable); no Rust/WGSL unless later measured need.
- Publishing: commit source + built standalone HTML to `sadiebarker05-web/Process-Dynamics-and-Controls-Project`; serve the page from `gh-pages` at `https://sadiebarker05-web.github.io/Process-Dynamics-and-Controls-Project/`.
- Extra requirements: all plots labelled with quantity, symbol and unit; variables identifiable; user-manipulable parameters reflected on plots; additional explanatory diagrams.

## Assumptions
- Non-interacting (or weakly interacting) tanks treated with standard first-order transfer functions.
- Primary controlled variable = level of tank 2; secondary = level (or related) of tank 1.
- Disturbance = step change in inlet flow to tank 1.
- Simple PI or PID controllers (parameters adjustable).
- No unrequested extras (no extra criteria, benchmark tabs, “see also”, etc.).
- Theory content derives only what the page actually computes.

## Proposed file layout (aligned with PDF)
```
Process-Dynamics-and-Controls-Project/
├── python/                  # reference module, step-by-step cells, runner, pytest
├── web/                     # HTML template, CSS, Theory Markdown, app.js
├── build.py                 # generates dist/standalone.html (inlines Plotly, KaTeX, etc.)
├── notebook/                # optional generated marimo notebook
├── dist/                    # built page (committed)
└── README.md
```
Page will be one self-contained HTML file with fixed sidebar, metric cards, sticky table-of-contents on long tabs, and responsive design (no horizontal scroll at 390 px).

## Verification checklist (before handover)
- pytest of the Python reference against an independent method.
- On-page self-test with tolerances.
- Whole-range input sweep.
- Headless browser check (tabs render, live Python works, no console errors, mobile width).
- Visual inspection of screenshots (labels, diagrams, no overlaps).
- Confirm published bytes match the build.
- List any defaults used and anything left unverified.

## Status
Linear model implemented in `python/two_tanks_cascade.py` with basic validation.
Next: step-by-step cells + interactive HTML page with diagrams and labelled Plotly graphs.
