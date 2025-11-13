# Members
Hamees Ehsaan     23K-0651
Kasahn Hamid      23K-0747
Noman Ahmed Khan  23K-0647

# Note
Closest pairs is not buggy it shows fewer points each time showing how the points are 
reduce in each recursive call

# Divide & Conquer Algorithm Visualizer

Interactive Streamlit app that visualizes two classic divide-and-conquer algorithms:

* **Closest Pair of Points** — visual step-by-step divide-and-conquer solution with stable Plotly visualizations (no unwanted zoom/scroll).
* **Integer Multiplication (Karatsuba)** — recursive breakdown and combine steps shown as a stable node layout.

This repo is designed for teaching, demos, and exploration. The UI is intentionally stable: axis ranges and node positions are computed once (or deterministically) so the graph doesn’t jump, zoom, or behave unexpectedly while stepping through algorithm states.

---

## Features

* Step-through visualization with Prev / Next buttons and a slider for quick navigation.
* Stable, reproducible layouts:

  * Closest Pair uses global fixed x/y ranges computed from the input file.
  * Karatsuba nodes get deterministic positions so the tree doesn’t wiggle between steps.
* Detailed textual step info (depth, description, current best pair/result).
* Simple input data files under `data/` to try different sizes.
* Utility to generate sample input data: `utils/data_generator.py`.

---

## Quick demo (local)

1. Install dependencies:

```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows PowerShell

pip install -r requirements.txt
# or if you don't have requirements.txt:
# pip install streamlit plotly
```

2. Generate sample input files (optional):

```bash
python utils/data_generator.py
```

3. Run the app:

```bash
streamlit run app.py
```

4. In the browser, choose an algorithm from the sidebar, pick a data file, press **Run Algorithm**, then step through the visualization.

---

## Project structure

```
divide_and_conquer_app/
├── app.py                          # Streamlit app
├── README.md
├── requirements.txt
├── algorithms/
│   ├── __init__.py
│   ├── closest_pair.py             # Closest pair algorithm + step logging
│   └── integer_multiplication.py   # Karatsuba algorithm + step logging
├── utils/
│   ├── __init__.py
│   ├── data_generator.py           # create sample data files
│   └── file_loader.py              # safe loaders for points & integers
└── data/
    ├── closest_pair/               # sample points files (points_1.txt, ...)
    └── integer_multiplication/     # sample nums files (nums_1.txt, ...)
```

---

## File formats

### Closest pair data

Text file where each line is one point:
`<x> <y>`
Example:

```
123.45 678.90
10.0 20.5
```

### Karatsuba (integer multiplication) data

Text file containing two integer lines (digits only):

```
3141592653589793
2718281828459045
```

---

## How the visualizations remain stable

* **Closest Pair**

  * On run, the app computes the global min/max X and Y of the full dataset and locks axis ranges to those values for all steps. This prevents automatic rescaling when different subsets are shown.
  * Plotly is configured to remove zoom/auto-scale controls and to disable scroll-zoom.

* **Karatsuba**

  * Each recursion step is assigned a deterministic `(depth, pos)` index. A small layout routine converts those indices to fixed `(x, y)` coordinates so nodes do not jump between renders.
  * Node sizes and spacings are fixed to avoid overlap.

---

## Customization tips

* To change point or node sizes, edit marker sizes in `app.py` `visualize_closest_pair_step` and `visualize_karatsuba_step`.
* To change colors, update `marker.color` or `line.color` within trace definitions.
* To enable zooming temporarily, remove or modify the `PLOTLY_CONFIG` object in `app.py`.

---

## Troubleshooting

* **Blank page / no files listed**

  * Make sure `data/closest_pair` and `data/integer_multiplication` exist and contain `.txt` files.
  * Run `python utils/data_generator.py` to create sample files.

* **Integers not loading**

  * Data loader requires two non-empty lines containing digits only. No stray characters or empty lines between them.

* **Very large inputs slow or crash**

  * Large point counts in Closest Pair or very long integers in Karatsuba will increase compute time. Use smaller sample files for interactive demonstration.

* **Plotly toolbar still appears**

  * Some browser/Streamlit versions may render a minimal toolbar. The app removes zoom buttons and disables scrollZoom via Plotly config; if you still see toolbar items, confirm `config=PLOTLY_CONFIG` is passed to `st.plotly_chart`.

---

## Development notes

* Code is intentionally structured so each algorithm returns a stable list of *steps*, where each step is a plain dataclass (or dict-like) with:

  * `points`, `current_subset`, `strip_points`, `best_pair`, `best_distance`, `depth`, `description` (Closest Pair).
  * `x`, `y`, `high_x`, `low_x`, `high_y`, `low_y`, `z0`, `z1`, `z2`, `result`, `depth`, `description`, `pos` (Karatsuba).

* This separation (algorithm logic vs visualization) allows you to:

  * Replace visualization (e.g., use D3) without touching algorithm internals.
  * Unit-test algorithm steps independently from UI rendering.

---

## Extending the app

* Add more divide-and-conquer algorithms (e.g., merge sort visualizer, selection algorithms). Implement step logging similarly to the existing modules and plug into `app.py`.
* Add an animation "play" mode: use `streamlit_autorefresh` or a client-side timer to step through frames automatically while preserving fixed axis/layout logic.

---

## Requirements

Please check requirements.txt

## License

Include your preferred license. Example (MIT) text can be added here — tell me if you want it included.

