"""Generate PLACEHOLDER data files for Step 4 (dpa) of the workshop notebook.

These are illustrative shapes only, NOT evaluated nuclear data:
  - fast_spectrum.csv     : LFR-like fast spectrum (log-normal in lethargy around ~200 keV)
  - thermal_spectrum.csv  : LWR-like spectrum (Maxwellian + 1/E slowing down + fission tail)
  - fe_dpa_xs.csv         : rough displacement cross section of iron (NRT-like), in barn

Replace before the school with:
  - spectra tallied with Serpent/OpenMC (or taken from a published LFR/LWR benchmark)
  - sigma_d for Fe from NJOY/HEATR (MT444 damage energy -> NRT) or a published IAEA/NEA table

Writes to content/data/ (shown to students). Each spectrum file: columns E_low_eV, E_high_eV, flux (arbitrary units, group-integrated).
"""
import os
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "content", "data")

edges = np.logspace(-5, np.log10(2e7), 201)          # eV, 200 log-spaced groups
E_mid = np.sqrt(edges[:-1] * edges[1:])
du = np.log(edges[1:] / edges[:-1])                    # lethargy width of each group

# --- fast (LFR-like): flux per unit lethargy peaked near 200 keV
phi_u_fast = np.exp(-0.5 * ((np.log(E_mid) - np.log(2e5)) / 1.3) ** 2)
phi_u_fast += 1e-4                                     # tiny low-energy tail
flux_fast = phi_u_fast * du

# --- thermal (LWR-like): Maxwellian + 1/E + fission (Watt-like) per unit lethargy
kT = 0.0253
maxw = (E_mid / kT) ** 2 * np.exp(-E_mid / kT)
maxw /= maxw.max()
slowing = 0.15 * (1 / (1 + (0.2 / E_mid) ** 4)) * (1 / (1 + (E_mid / 1e6) ** 2))
fission = 0.25 * (E_mid / 1e6) ** 1.5 * np.exp(-E_mid / 1.0e6)
phi_u_th = maxw + slowing + fission
flux_th = phi_u_th * du

# --- rough Fe displacement cross section (barn)
tab_E = np.array([1e3, 1e4, 1e5, 1e6, 1e7, 2e7])
tab_s = np.array([30., 120., 350., 1100., 2500., 3000.])
sig = np.zeros_like(E_mid)
hi = E_mid >= 1e3
sig[hi] = np.exp(np.interp(np.log(E_mid[hi]), np.log(tab_E), np.log(tab_s)))
lo = ~hi
sig[lo] = 30. * (E_mid[lo] / 1e3) ** 1.0                # elastic recoil falls off fast
sig += 5.0 * np.sqrt(kT / E_mid) * (E_mid < 1e5)       # (n,gamma) recoil, ~1/v

def save(name, col, header):
    np.savetxt(os.path.join(OUT, name), np.column_stack([edges[:-1], edges[1:], col]),
               delimiter=",", header=header, comments="", fmt="%.6e")

if __name__ == "__main__":
    save("fast_spectrum.csv", flux_fast, "E_low_eV,E_high_eV,flux")
    save("thermal_spectrum.csv", flux_th, "E_low_eV,E_high_eV,flux")
    save("fe_dpa_xs.csv", sig, "E_low_eV,E_high_eV,sigma_d_barn")
    print("PLACEHOLDER data written. Replace before use!")
