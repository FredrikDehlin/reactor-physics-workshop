# Reactor physics, one neutron at a time

**From neutron populations to dpa**: hands-on session, SNF Winter School 2027, Åre (Tue 26 Jan 2027).
Presenter: Fredrik Dehlin.

In one hour you build a tiny Monte Carlo neutron transport code, find the critical size of a slab reactor,
and connect the neutron spectrum to radiation damage (dpa) in steel.

## ▶ Open the notebook

**https://fredrikdehlin.github.io/reactor-physics-workshop/**

Python runs inside your browser: nothing to install, no account needed. The first load may take a minute
(about 30 MB to download; after that the browser has it cached and the notebook keeps working if the wifi drops).
Use a recent Chrome, Firefox, Edge or Safari, and open the link once before the session to check it loads.

## Backup: run it another way

If the site does not load, download the notebook and data:

**[Download notebook + data (zip)](https://fredrikdehlin.github.io/reactor-physics-workshop/reactor-physics-workshop.zip)**

Unzip it, keeping the `data/` folder next to the notebook, then either:

- **In the browser, without this site:** open the public JupyterLite demo at https://jupyterlite.github.io/demo/lab/,
  upload the notebook, make a folder called `data` and upload the three CSV files into it.
- **On your own computer:**
  ```
  pip install numpy matplotlib jupyterlab
  jupyter lab reactor_physics_one_neutron_at_a_time.ipynb
  ```

---

## For the presenter / maintainers

| Path | What it is |
|---|---|
| `build_notebook.py` | **Source of truth** for the notebook. Edit here, never the `.ipynb`. |
| `content/` | What students see on the site: the generated notebook and `data/*.csv`. |
| `data/make_placeholder_data.py` | Generates the **placeholder** CSVs in `content/data/`. |
| `solutions/` | Presenter notebook with answers filled in (generated, git-ignored, not deployed). |
| `requirements.txt` | JupyterLite build: Pyodide kernel and ipywidgets only. |

```
pip install numpy matplotlib
python build_notebook.py              # regenerate content/reactor_physics_one_neutron_at_a_time.ipynb
python build_notebook.py --solutions  # presenter version -> solutions/
python build_notebook.py --test       # run every cell with solutions substituted
```

### Things to mention in the session

- **Short error messages:** the first cell makes every error show as one line (plus a hint when a `None` is
  left over) instead of a full Python traceback. For stretch tasks, or anyone who wants the full traceback with
  line numbers: set `SHORT_ERRORS = False` in the first cell and re-run it.
- **Step 1, CDF inversion:** solving ξ = 1 − e^(−Σt·d) gives d = −ln(1 − ξ)/Σt. Students who keep the `1 − ξ`
  are right too, but their numbers will differ slightly from yours. The solution uses the short form −ln(ξ)/Σt.
- **Play with the number of samples:** in the Step 1 histogram cell (`range(10_000)`) and the Step 2 collision cell
  (`events = [collide() for _ in range(10_000)]`, printed against the `theory` row), try 100, 1 000, 100 000.
  The histogram and the fractions converge to theory, with a statistical error ∝ 1/√N (Step 1: about ±0.4 cm on
  the 4 cm mean at N = 100, ±0.04 cm at N = 10 000). This is the core Monte Carlo trade-off: 100× more neutrons
  for 10× better precision, the same reason the *k* estimate in Step 3 carries an error bar.
  Changing N shifts the random-number sequence, so later results will no longer match yours exactly.
- **Steps 1 and 2 are the same method:** continuous inverse CDF for the flight distance, discrete (staircase)
  inverse CDF for the collision outcome.

### Download size and bad wifi

Measured 2026-12-06, cold cache, full run of the notebook:

| What | From | Size |
|---|---|---|
| JupyterLite app + notebook + data | this site (GitHub Pages) | ~7 MB |
| Python (Pyodide), numpy, matplotlib | cdn.jsdelivr.net | ~23 MB |
| ipywidgets (Step 3 slider only) | pypi.org | ~0.2 MB |

Once loaded, everything works offline: re-running cells, restarting the kernel and reloading the page (tested by
cutting the network after the first full run). The first load needs internet, hence the prep note
*"open the link once before the session"*. If PyPI is blocked on the venue network, only the optional slider fails;
it falls back to a message pointing to the sweep.

Every push to `main` runs `--test`, checks that the committed notebook matches `build_notebook.py`, builds the
JupyterLite site and deploys it to GitHub Pages.

> ⚠️ The three CSV files in `content/data/` are **illustrative placeholders, not evaluated nuclear data**.
> Replace before the school:
> - `fast_spectrum.csv`, `thermal_spectrum.csv`: Serpent/OpenMC tallies or published benchmark spectra (e.g. a generic LFR and a PWR).
> - `fe_dpa_xs.csv`: NRT displacement cross section for Fe from NJOY/HEATR (MT444) or a published IAEA/NEA tabulation.
>
> Format `E_low_eV,E_high_eV,value`, same group structure for all three. With the placeholders the fast/thermal dpa
> ratio is ~4 at equal total flux; re-check the Step 4 text after swapping the data.
