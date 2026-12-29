# Environment and execution

Tested on Ubuntu 24.04, Python 3.13.18, gcc 13.3.0, OpenSSL 3.0.13, PARI 2.19.1 via cypari2 2.2.9,
fpylll 0.6.4 (fplll bundled), sympy 1.14.0. `requirements.txt` pins these.

System packages: `openssl` on PATH (curve parameters are read with `openssl ecparam -name <curve>
-param_enc explicit -text`), a C compiler, and for `b163search.c` an OpenMP-capable compiler.
`pip install -r requirements.txt` builds cypari2 against a system PARI if one is present; on
Debian/Ubuntu `apt install libpari-dev pari-gp` first. fpylll wheels include fplll on Linux x86_64.

Run `tests/run_controls.sh`: it compiles the C programs, reproduces the nine known seeds, runs the
MT/RC4 and NTL self-tests, checks the lattice solver on a planted LCG, and runs the three short
Python analyses. Expected total time under five minutes on two cores.

Long runs (hours) are documented in README section 2 with their ranges; the retained JSON
results in `postprocessing/`, `sessions/` and `basepoints/results/` are the outputs of those runs
and the comparison scripts read them directly. `results/MANIFEST.md` lists each retained file,
the script and arguments that produced it, and its checksum.
