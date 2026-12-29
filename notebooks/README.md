# Computational notebooks

- [Main notebook](code_coin_paradox_aristotle_wheel_paradox.ipynb): reader-facing companion, reproducing the analytical examples, figures and animations.
- [Figure scripts](figure_scripts/): individual notebooks retained for provenance.
- [Prototypes](prototypes/): preliminary computational experiments.

Configure the environment from the repository root using `requirements.yml` (Conda, followed by `python -m pip install -e .`) or `python -m pip install -r requirements.txt` (pip). The output directory is resolved relative to the repository root when available, and otherwise relative to the current working directory. The original mathematical routines remain unchanged; generated visual assets are kept separate from the publication figures.
