# Radiative transfer through dust

At an optical thickness of one, a direct beam retains $e^{-1}$ of its incident intensity. How much more light reaches the far side after scattering? With isotropic scattering and a single-scattering albedo of 0.65, this experiment transmits **36.86% directly** and a further **11.88% after scattering**.

![The fate of photon packets as optical thickness increases, and a comparison with exponential attenuation.](figures/transport.png)

## A numerical experiment with an exact check

The calculation follows equal-energy packets entering an infinite plane-parallel slab at normal incidence. Optical depth increases towards the far face. For each free path the code draws an exponential optical distance of mean one and projects it on the slab normal. A boundary crossing ends the history. At a collision the packet is absorbed with probability $1-\omega$. Otherwise its new direction cosine is uniform on $[-1,1]$.

| Outcome at $\tau=1$ | Packets |
|---|---:|
| Unscattered transmission | 36,856 |
| Scattered transmission | 11,885 |
| Reflection | 14,681 |
| Absorption | 36,578 |
| **Incident** | **100,000** |

Every history ends in one category. The implementation raises an error if a history remains unresolved at the event limit. No packets are silently discarded.

The unscattered fraction has expectation $p=\exp(-\tau)$ and standard error $\sqrt{p(1-p)/N}$. The error bars span two standard errors on either side of the estimate. The largest absolute standardised residual across 11 runs is 2.48. The different categories share a fixed packet total, so their uncertainties are correlated. [All fractions, seeds and residuals](results/budget.csv) are available.

## Reproduce the analysis

From the repository root, use Python 3.11–3.13 and a virtual environment. The commands below use a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python reproduce.py
```

The script writes figures to [figures](figures/) and numerical results to [results](results/). It runs offline once the dependencies are installed.

```python
from transport import slab
run = slab(tau=1.0, albedo=0.65, packets=100_000, seed=314)
assert run.packets == 100_000
print(run.fractions())  # direct, scattered forward, reflected, absorbed
```

The tests include a transparent slab, pure absorption, conservative scattering and the invariance of the direct beam with albedo. The model omits thermal re-emission, wavelength changes, anisotropic phase functions and three-dimensional density variations.

## A separate SKIRT case study

In my [Computing Methods for Astrophysics project](https://ashurawho.github.io/projects/dusty-galaxies/) at Sapienza in 2025, I used SKIRT to examine synthetic observations of a dusty galaxy. Two dust-temperature calculations in my presentation recorded the following resource use.

| Spatial grid | Elapsed time | Peak memory as recorded |
|---|---:|---:|
| Adaptive octree | 23 min 27 s | 21.6 GB |
| Cartesian | 7 h 13 min 48 s | 751 GB |

The [two records](data/skirt.csv) give Cartesian-to-octree ratios of **18.5** for elapsed time and **34.8** for peak memory. These ratios describe individual runs. The surviving records do not establish matched spatial accuracy, equal workloads or repeatability. They cannot establish an intrinsic performance advantage or a temperature error. A controlled comparison would fix the source model, packet budget, wavelength grid, hardware and convergence target.

The reproduction script recalculates those [resource ratios](results/grid_comparison.csv) and runs the independent slab experiment. Repeating the galaxy calculation itself would require the original SKIRT configuration and simulation inputs. No SKIRT source or third-party simulation files are included.

## Further reading

- [Camps & Baes (2015)](https://doi.org/10.1016/j.ascom.2014.10.004) on SKIRT architecture.
- [Camps & Baes (2020)](https://arxiv.org/abs/2003.00721) on SKIRT 9.
- [Graziani et al. (2020)](https://doi.org/10.1093/mnras/staa796) on dusty galaxies in cosmological simulations.

## Attribution

[Emanuele Anzellotti](https://ashurawho.github.io/) · [ORCID](https://orcid.org/0009-0001-3976-3801) · [Citation metadata](CITATION.cff)

This repository was prepared with AI assistance for code, tests and documentation. Cite the original research and data separately from this implementation.
