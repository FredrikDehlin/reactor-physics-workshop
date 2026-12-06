"""Builds the workshop notebook from the cell list below. This file is the source of truth:
edit here, then regenerate. Do not hand-edit the .ipynb.

Fill-in cells contain `# >>> YOUR CODE` markers; the matching solution is shown in a
collapsible <details> block underneath, so nobody gets stuck.

  python build_notebook.py              -> content/reactor_physics_one_neutron_at_a_time.ipynb (student version, deployed)
  python build_notebook.py --solutions  -> solutions/reactor_physics_one_neutron_at_a_time_SOLUTIONS.ipynb (presenter, not deployed)
  python build_notebook.py --test       runs all code with solutions substituted (from content/, like the students)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "content")
NB_NAME = "reactor_physics_one_neutron_at_a_time"

CELLS = []
def md(s): CELLS.append(("markdown", s.strip("\n")))
def code(s, solution=None): CELLS.append(("code", s.strip("\n"), solution))

# ---------------------------------------------------------------- intro
md(r"""
# Reactor physics, one neutron at a time
### From neutron populations to dpa — hands-on session, SNF Winter School 2027

In one hour you will build a tiny **Monte Carlo neutron transport code**, use it to find out what makes a
reactor **critical**, and finally connect the neutron **spectrum** to **radiation damage (dpa)** in steel.

**How this works**
- Python runs **inside your browser**: nothing to install. The first cell can take up to a minute the first time while Python loads.
- **Run a cell:** click in it and press **Shift + Enter** (runs it and jumps to the next cell), or click **▶** in the toolbar.
  *Ctrl + Enter* also runs it but stays put. `[*]` next to a cell means it is still running.
- Run the cells **in order, from the top**: later cells use what earlier cells defined.
- Lines marked `# >>> YOUR CODE` contain a `None`: **replace the `None`** with your code (don't add a new line). Stuck? Open the *Solution* box below the cell and copy it.
- **Start over** if things get weird: *Kernel → Restart Kernel and Clear Outputs of All Cells*, then run from the top again.
- Work in pairs: one person types, one person thinks. Swap at each step.
- Your edits are kept in this browser only. To keep a copy: *File → Download*.

| Step | What you do | Time |
|---|---|---|
| 1 | How far does a neutron fly? | 10 min |
| 2 | What happens when it collides? | 15 min |
| 3 | Generations, *k* and critical size | 15 min |
| 4 | From flux to dpa | 15 min |
""")

code(r"""
import sys
import numpy as np
import matplotlib.pyplot as plt
rng = np.random.default_rng(seed=2027)   # random number generator: rng.random() gives a number in [0, 1)

# ---- Error-handling machinery: you don't need to read this. --------------------------------
# It shows any error as one short line instead of a long Python traceback.
# Want the full Python traceback (e.g. to debug a stretch task)? Set SHORT_ERRORS = False and re-run this cell.
SHORT_ERRORS = True

def short_errors(shell, etype, evalue, tb, tb_offset=None):
    plt.close("all")                     # don't show a half-drawn plot
    print(f"❌ {etype.__name__}: {evalue}", file=sys.stderr)
    if "None" in str(evalue):
        print("👉 Probably a None still to replace on a '# >>> YOUR CODE' line (or copy the Solution box).", file=sys.stderr)

get_ipython().set_custom_exc((Exception,) if SHORT_ERRORS else (), short_errors if SHORT_ERRORS else None)
# ---------------------------------------------------------------------------------------------

print("Ready!")
""")

# ---------------------------------------------------------------- step 1
md(r"""
## Step 1 — How far does a neutron fly?

A neutron travelling through matter has a constant probability per cm of colliding: the **total macroscopic
cross section** $\Sigma_t$ (unit: 1/cm). The distance to the next collision follows an exponential distribution

$$p(d) = \Sigma_t\, e^{-\Sigma_t d} \qquad \text{(the PDF: probability density function)}.$$

**The Monte Carlo question:** a computer only gives us *uniform* random numbers $\xi \in [0,1)$.
How do we turn $\xi$ into a distance that follows $p(d)$?

**Answer: invert the CDF.** The cumulative distribution function

$$F(d) = \int_0^d p(d')\,dd' = 1 - e^{-\Sigma_t d}$$

is the probability that the neutron has collided *before* reaching $d$. It climbs from 0 to 1.
Put $\xi$ on the vertical axis, go across to the curve, and read off $d$ below: that $d$ is your sample.
Where the PDF is high, the CDF is steep, so a wide band of $\xi$ values lands on a short range of $d$:
those distances get picked often. Run the cell to see it.
""")

code(r"""
Sigma_t = 0.25    # 1/cm  -> mean free path 1/Sigma_t = 4 cm

d_plot = np.linspace(0, 20, 200)
pdf = Sigma_t * np.exp(-Sigma_t * d_plot)
cdf = 1 - np.exp(-Sigma_t * d_plot)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.plot(d_plot, pdf)
ax1.set_title(r"PDF  $p(d) = \Sigma_t e^{-\Sigma_t d}$"); ax1.set_xlabel("d [cm]")
ax2.plot(d_plot, cdf)
ax2.set_title(r"CDF  $F(d) = 1 - e^{-\Sigma_t d}$"); ax2.set_xlabel("d [cm]"); ax2.set_ylabel(r"$\xi$")
for k, xi in enumerate([0.2, 0.5, 0.9]):     # three example random numbers
    d = np.interp(xi, cdf, d_plot)           # read the curve backwards: the d where F(d) = xi
    ax2.annotate("", xy=(d, xi), xytext=(0, xi), arrowprops=dict(arrowstyle="->", color="C3"))
    ax2.annotate("", xy=(d, 0), xytext=(d, xi), arrowprops=dict(arrowstyle="->", color="C3"))
    ax2.text(19.5, 0.05 + 0.1 * k, rf"$\xi$ = {xi}  ->  d = {d:.1f} cm", ha="right", color="C3")
plt.show()
""")

md(r"""
**Your turn.** On paper first (1 minute): solve $\xi = 1 - e^{-\Sigma_t d}$ for $d$.

Tip: $1-\xi$ is just as uniformly random as $\xi$ itself, so you may replace $1-\xi$ by $\xi$.
That gives the short form every Monte Carlo code uses. Then write it in the code and check it against the theory curve.
""")

code(r"""
def sample_distance(Sigma_t):
    xi = rng.random()
    d = None    # >>> YOUR CODE: replace None with the flight distance
    return d

distances = np.array([sample_distance(Sigma_t) for _ in range(10_000)])
d_plot = np.linspace(0, 30, 200)
plt.hist(distances, bins=60, range=(0, 30), density=True, alpha=0.6, label="sampled")
plt.plot(d_plot, Sigma_t * np.exp(-Sigma_t * d_plot), "k", label=r"$\Sigma_t e^{-\Sigma_t d}$")
plt.xlabel("distance to next collision [cm]"); plt.ylabel("probability density"); plt.legend()
plt.title(f"mean = {distances.mean():.2f} cm  (theory: {1/Sigma_t:.2f} cm)")
plt.show()
""", solution="""    d = -np.log(xi) / Sigma_t    # from xi = 1 - exp(-Sigma_t d):  d = -ln(1 - xi) / Sigma_t, then 1 - xi -> xi""")

md(r"""
**Look at one neutron.** Below, a neutron starts in the middle of a slab and scatters around until it leaves.
In 1-D we only track the position $x$; each flight goes in a random direction $\mu = \cos\theta \in [-1, 1]$.
Run the cell a few times.
""")

code(r"""
def random_walk(thickness, Sigma_t, max_steps=200):
    x, xs = thickness / 2, [thickness / 2]
    for _ in range(max_steps):
        mu = 2 * rng.random() - 1          # isotropic direction
        x += mu * sample_distance(Sigma_t)
        xs.append(x)
        if x < 0 or x > thickness:
            break
    return np.array(xs)

T = 20.0
path = random_walk(T, Sigma_t)
plt.plot(path, np.arange(len(path)), "o-", ms=3)
plt.axvspan(0, T, color="orange", alpha=0.15, label="slab")
plt.xlabel("x [cm]"); plt.ylabel("collision number"); plt.legend()
plt.title(f"{len(path)-1} flights before leaving the slab"); plt.show()
""")

# ---------------------------------------------------------------- step 2
md(r"""
## Step 2 — What happens at a collision?

At each collision the neutron does **one** of three things, with probabilities given by the ratio of cross sections:

| Event | Probability | What happens |
|---|---|---|
| scatter | $\Sigma_s/\Sigma_t$ | new random direction, keeps flying |
| fission | $\Sigma_f/\Sigma_t$ | neutron is absorbed, $\nu \approx 2.5$ new neutrons are born |
| capture | $\Sigma_c/\Sigma_t$ | neutron is absorbed, nothing more |

**Same trick as Step 1, now for a *discrete* choice.** Stack the three probabilities next to each other on $[0,1)$.
The running sum (0.88, then 0.96, then 1.00) is the CDF of this choice, a staircase instead of a smooth curve.
Draw $\xi$: whichever box it lands in is what happens. Big boxes catch $\xi$ often, small ones rarely. Run the cell to see it.

*(These are made-up one-group cross sections for a small, fast-ish reactor material. Real codes use thousands of energy points per nuclide.)*
""")

code(r"""
Sigma_s, Sigma_f, Sigma_c = 0.220, 0.020, 0.010   # 1/cm
Sigma_t = Sigma_s + Sigma_f + Sigma_c
nu = 2.5                                          # neutrons per fission

fig, ax = plt.subplots(figsize=(10, 2.2))
left = 0
for name, Sigma, color in [("scatter", Sigma_s, "C0"), ("fission", Sigma_f, "C3"), ("capture", Sigma_c, "C2")]:
    p = Sigma / Sigma_t                           # width of the box = probability of the event
    ax.barh(0, p, left=left, color=color, edgecolor="k", height=0.6)
    if name == "scatter":
        ax.text(left + p / 2, 0, f"{name} {p:.2f}", ha="center", va="center", color="white")
    else:                                         # small boxes: label underneath
        ax.text(left + p, -0.65 if name == "fission" else -1.15, f"{name} {p:.2f}", ha="right", color=color)
    left += p
for xi in [0.40, 0.93]:                           # two example random numbers
    ax.annotate(rf"$\xi$ = {xi}", xy=(xi, 0.3), xytext=(xi, 1.3), ha="center", arrowprops=dict(arrowstyle="->"))
ax.set_xlim(0, 1); ax.set_ylim(-1.4, 1.8); ax.set_yticks([]); ax.set_xlabel(r"$\xi$")
plt.show()
""")

md(r"""
**Your turn: fill in the two conditions.** Which box did $\xi$ land in? Compare $\xi$ with the box edges
$\Sigma_s/\Sigma_t$ and $(\Sigma_s+\Sigma_f)/\Sigma_t$.
""")

code(r"""
def collide():
    xi = rng.random()
    # >>> YOUR CODE: replace the two None's below with conditions on xi and the cross sections
    if None:
        return "scatter"
    elif None:
        return "fission"
    else:
        return "capture"

events = [collide() for _ in range(10_000)]
for e in ["scatter", "fission", "capture"]:
    print(f"{e:8s}: {events.count(e)/len(events):.3f}")
print(f"theory  : {Sigma_s/Sigma_t:.3f}, {Sigma_f/Sigma_t:.3f}, {Sigma_c/Sigma_t:.3f}")
""", solution="""    if xi < Sigma_s / Sigma_t:
        return "scatter"
    elif xi < (Sigma_s + Sigma_f) / Sigma_t:
        return "fission\"""")

md(r"""
**Put it together: the life of a neutron.** This function follows one neutron from birth until it leaks out,
is captured, or causes fission. It is *only* `sample_distance` + `collide` + bookkeeping. Read it, then run it.
""")

code(r"""
def follow_neutron(x, thickness):
    # Track one neutron. Returns (fate, position, number_of_new_neutrons).
    while True:
        mu = 2 * rng.random() - 1
        x = x + mu * sample_distance(Sigma_t)
        if x < 0 or x > thickness:
            return "leak", x, 0
        event = collide()
        if event == "fission":
            n_new = int(nu + rng.random())     # 2 or 3, averaging to nu
            return "fission", x, n_new
        if event == "capture":
            return "capture", x, 0
        # scatter: loop again with a new direction

def fates(thickness, n=2000):
    out = [follow_neutron(thickness / 2, thickness)[0] for _ in range(n)]
    return {f: out.count(f) / n for f in ["leak", "capture", "fission"]}

for T in [5, 20, 80]:
    f = fates(T)
    print(f"T = {T:3d} cm   leak {f['leak']:.2f}   capture {f['capture']:.2f}   fission {f['fission']:.2f}")
""")

md(r"""
🤔 **Think:** why does leakage drop so much with thickness? What would happen with a reflector around the slab?
""")

# ---------------------------------------------------------------- step 3
md(r"""
## Step 3 — Generations and *k*

Start $N$ neutrons, follow each one, and collect the new neutrons born in fission (the **fission bank**).
Those become the next generation. The **multiplication factor** is simply

$$k = \frac{\text{neutrons in generation } n+1}{\text{neutrons in generation } n}.$$

$k<1$: the population dies out (subcritical). $k=1$: critical. $k>1$: it grows (supercritical).
The first few generations are skipped while the neutron distribution settles. **Fill in one line: the estimate of *k*.**
""")

code(r"""
def run_k(thickness, n_per_gen=500, n_gen=25, n_skip=5):
    source = rng.uniform(0, thickness, n_per_gen)       # first guess: neutrons spread evenly
    k_history = []
    for g in range(n_gen):
        bank = []
        for x0 in source:
            fate, x, n_new = follow_neutron(x0, thickness)
            bank += [x] * n_new
        k_gen = None    # >>> YOUR CODE: replace None with the estimate of k for this generation
        k_history.append(k_gen)
        if len(bank) == 0:
            break
        source = rng.choice(bank, n_per_gen)            # resample to keep N constant
    k_active = np.array(k_history[n_skip:])
    return k_active.mean(), k_active.std() / np.sqrt(len(k_active)), k_history

k, dk, hist = run_k(20.0)
plt.plot(hist, "o-"); plt.axhline(1, color="k", ls="--")
plt.xlabel("generation"); plt.ylabel("k"); plt.title(f"T = 20 cm:  k = {k:.3f} ± {dk:.3f}"); plt.show()
""", solution="        k_gen = len(bank) / len(source)")

md(r"""
**Find the critical size.** Run the sweep below (takes ~30 s). Where does $k$ cross 1?
Bonus: in an infinite slab nothing leaks, so $k_\infty = \nu\Sigma_f/(\Sigma_f+\Sigma_c)$. Does your curve approach it?
""")

code(r"""
thicknesses = [5, 10, 15, 20, 30, 45, 60]
ks, dks = [], []
for T in thicknesses:
    k, dk, _ = run_k(T, n_per_gen=300, n_gen=20)
    ks.append(k); dks.append(dk)
    print(f"T = {T:3d} cm   k = {k:.3f} ± {dk:.3f}")

k_inf = nu * Sigma_f / (Sigma_f + Sigma_c)
plt.errorbar(thicknesses, ks, yerr=dks, fmt="o-", capsize=3, label="Monte Carlo")
plt.axhline(1, color="k", ls="--", label="critical")
plt.axhline(k_inf, color="r", ls=":", label=r"$k_\infty$")
plt.xlabel("slab thickness [cm]"); plt.ylabel("k"); plt.legend(); plt.show()
""")

md(r"""
*Optional, if widgets are available:* drag the slider and watch *k* respond.
""")

code(r"""
%pip install -q ipywidgets
try:
    from ipywidgets import interact, FloatSlider
    @interact(thickness=FloatSlider(min=5, max=60, step=1, value=20, continuous_update=False))
    def k_slider(thickness):
        k, dk, _ = run_k(thickness, n_per_gen=300, n_gen=15)
        print(f"T = {thickness:.0f} cm  ->  k = {k:.3f} ± {dk:.3f}   ({'super' if k > 1 else 'sub'}critical)")
except ImportError:
    print("Widgets not available here - use the sweep above instead.")
""")

# ---------------------------------------------------------------- step 4
md(r"""
## Step 4 — From flux to dpa

Your toy code had one energy group. Real reactors have neutrons from ~0.01 eV to ~20 MeV, and the **shape of the
spectrum** decides how much damage they do. Fast neutrons knock iron atoms out of their lattice sites much more
efficiently than slow ones.

The damage rate in **displacements per atom per second** is a reaction rate like any other:

$$\frac{\text{dpa}}{\text{s}} = \int \phi(E)\, \sigma_d(E)\, dE \;\approx\; \sum_g \phi_g\, \sigma_{d,g}$$

where $\phi_g$ is the flux in energy group $g$ (n/cm²/s) and $\sigma_{d,g}$ is the **displacement cross section** of iron.
$\sigma_d$ comes from the damage energy of the recoiling atom and the NRT model, $N_d = 0.8\,T_{dam}/(2E_d)$ with $E_d \approx 40$ eV.

Below we load a **fast (lead-cooled)** and a **thermal (water-cooled)** spectrum, normalised to the *same total flux*.
""")

code(r"""
def load(name):
    d = np.loadtxt(f"data/{name}", delimiter=",", skiprows=1)
    return d[:, 0], d[:, 1], d[:, 2]

E_lo, E_hi, phi_fast = load("fast_spectrum.csv")
_, _, phi_th = load("thermal_spectrum.csv")
_, _, sigma_d = load("fe_dpa_xs.csv")          # barn
E_mid = np.sqrt(E_lo * E_hi)
du = np.log(E_hi / E_lo)

total_flux = 1e15                               # n/cm2/s, same for both reactors
phi_fast = phi_fast / phi_fast.sum() * total_flux
phi_th = phi_th / phi_th.sum() * total_flux

fig, ax1 = plt.subplots()
ax1.semilogx(E_mid, phi_fast / du, label="fast (LFR-like)")
ax1.semilogx(E_mid, phi_th / du, label="thermal (LWR-like)")
ax1.set_xlabel("neutron energy [eV]"); ax1.set_ylabel("flux per unit lethargy"); ax1.legend(loc="upper left")
ax2 = ax1.twinx(); ax2.loglog(E_mid, sigma_d, "k:", label=r"$\sigma_d$ Fe"); ax2.set_ylabel(r"$\sigma_d$ [barn]")
ax2.legend(loc="upper right"); plt.show()
""")

md(r"""
**Fill in the dpa rate.** Remember: 1 barn = $10^{-24}$ cm².
""")

code(r"""
def dpa_rate(phi, sigma_d_barn):
    return None    # >>> YOUR CODE: replace None with the sum of flux x displacement cross section (in cm2)

seconds_per_year = 3.156e7
for name, phi in [("fast", phi_fast), ("thermal", phi_th)]:
    r = dpa_rate(phi, sigma_d)
    print(f"{name:8s}: {r:.2e} dpa/s  ->  {r*seconds_per_year:5.1f} dpa per full-power year")
print(f"ratio fast/thermal at the same total flux: {dpa_rate(phi_fast, sigma_d)/dpa_rate(phi_th, sigma_d):.1f}")
""", solution="    return np.sum(phi * sigma_d_barn * 1e-24)")

md(r"""
🤔 **Think:**
- Same total flux, very different damage. Which energy range contributes most? (Try plotting `phi_fast * sigma_d`.)
- Fluence alone is not a damage measure. That is why materials people quote **dpa**, and why spectrum matters when you
  compare irradiations in different reactors.
- NRT dpa is known to *overestimate* surviving defects at high recoil energy; the newer **arc-dpa** model adds a
  defect-survival efficiency. How would that change the ratio?

---
### Stretch tasks
1. **Reflector:** add a non-fissile region around the slab ($\Sigma_f = 0$). How much smaller is the critical size?
2. **Two energy groups:** give neutrons a "fast" and a "thermal" set of cross sections; fission makes fast neutrons, scattering can slow them down.
3. **Sensitivity:** how does the dpa rate change if the displacement threshold $E_d$ is 25 eV instead of 40 eV? (Hint: $\sigma_d \propto 1/E_d$ in NRT.)
4. **Diffusion:** compare your critical size with one-group diffusion theory, $B^2 = (k_\infty - 1)/L^2$.
""")

# ---------------------------------------------------------------- build
def to_nb(cells, solutions=False):
    out = []
    for c in cells:
        if c[0] == "markdown":
            out.append({"cell_type": "markdown", "metadata": {}, "source": c[1].splitlines(True)})
        else:
            src = substitute(c[1], c[2]) if (solutions and c[2]) else c[1]
            out.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                        "outputs": [], "source": src.splitlines(True)})
            if c[2] and not solutions:
                sol = ("<details><summary><b>💡 Solution</b> (click to open)</summary>\n\n"
                       "```python\n" + c[2] + "\n```\n</details>")
                out.append({"cell_type": "markdown", "metadata": {}, "source": sol.splitlines(True)})
    return {"cells": out, "metadata": {
        "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
        "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}

def substitute(src, sol):
    """Replace the YOUR CODE placeholder with the solution (for --test and --solutions).
    Inline marker (`d = None  # >>> YOUR CODE ...`): that one line is replaced.
    Marker on its own line (Step 2): the marker and the 4 if/elif lines below it are replaced."""
    lines, out = src.splitlines(), []
    i = 0
    while i < len(lines):
        if "# >>> YOUR CODE" in lines[i]:
            out.extend(sol.splitlines())
            inline = not lines[i].strip().startswith("#")
            i += 1 if inline else 5
            continue
        out.append(lines[i]); i += 1
    return "\n".join(out)

def write(nb, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"notebook written: {os.path.relpath(path, HERE)}")

if __name__ == "__main__":
    if "--test" in sys.argv:
        import time, warnings
        import matplotlib; matplotlib.use("Agg")
        warnings.filterwarnings("ignore", message="FigureCanvasAgg is non-interactive")
        os.chdir(CONTENT)                      # data/ is read relative to the notebook, as in JupyterLite
        class _NoIPython:                      # the first cell calls get_ipython(); plain Python has no IPython
            def set_custom_exc(self, *args): pass
        g = {"get_ipython": _NoIPython}
        for c in CELLS:
            if c[0] == "code":
                src = substitute(c[1], c[2]) if c[2] else c[1]
                src = "\n".join(l for l in src.splitlines() if not l.startswith("%"))   # %pip etc. are IPython-only
                t0 = time.time()
                exec(compile(src, "<cell>", "exec"), g)
                print(f"   [{time.time() - t0:.1f} s]")
        print("ALL CELLS RAN OK")
    elif "--solutions" in sys.argv:
        write(to_nb(CELLS, solutions=True), os.path.join(HERE, "solutions", NB_NAME + "_SOLUTIONS.ipynb"))
    else:
        write(to_nb(CELLS), os.path.join(CONTENT, NB_NAME + ".ipynb"))
