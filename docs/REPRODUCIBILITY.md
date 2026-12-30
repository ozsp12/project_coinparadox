# Reproducibility and development

Python 3.11–3.13; NumPy for the analytical models, Matplotlib and Pillow for rendering, and FFmpeg for MP4 encoding.

```bash
git clone https://github.com/ozsp12/project_coinparadox.git
cd project_coinparadox
python -m pip install -e ".[render]"
python -m coinparadox.generate --output assets
python -m unittest discover -s tests -v
node --test tests/test_lab.mjs
```

The generator reproduces ten 300-dpi PNGs, the cover GIF and three H.264 videos (144 frames at 24 fps by default). Use `--figures-only` for PNGs only, or `--output generated` for a separate scratch run. A Conda environment is available in `requirements.yml`. Install only the numerical API using `python -m pip install -e .`.

The interactive companion is a static, dependency-free HTML/JavaScript application in `docs/`. Serve it locally, without a build system:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/docs/>. The GitHub Pages publication source is the `main` branch, `/docs` folder. The published article remains separate from the regenerated visual assets. The original notebook-based implementation and original figures are preserved in Git history.

The PDF is built with LaTeX from the repository after generating the figures:

```bash
cd docs
latexmk -pdf coinparadox.tex
```

GitHub Actions uses a manual trigger only. Its badge reports the most recent run, not validation of every commit.

## License

The original code, web interface and generated visualizations are available under the [MIT License](../LICENSE). The original paper and third-party publications retain their applicable publication rights and licenses.
