# Step-By-Step System Equation Solver ✨

By Armando Rodriguez Ramos

Solve 2-variable linear equation systems step-by-step using **three classic methods** and export the full reasoning either to the terminal or to a PDF report.

Perfect for:
- 📚 Studying algebra and checking your work
- 🧠 Understanding each transformation (not just the final answer)
- 🧾 Generating clean, printable solution reports

---

## 🚀 What This Project Can Do

This project takes two linear equations (with variables `x` and `y`) and solves them using:

- 🔁 **Substitution**
- ⚖️ **Equalization**
- ➖ **Reduction / Elimination**

For every method, it logs the process in a human-readable sequence of steps and shows the final solution pair.

You can output results as:
- 💻 **Terminal text** (`cmd`)
- 📄 **PDF document** (`pdf`, generated with LaTeX)

Supported languages for logs:
- 🇪🇸 **Spanish** (`es`, default)
- 🇬🇧 **English** (`en`)

---

## 🧩 Highlights

- ✅ Parses equations from CLI input (e.g. `2x+5y=5`)
- ✅ Supports variable-first strategy (`x` or `y`)
- ✅ Uses exact fractional arithmetic for precise transformations
- ✅ Applies all three methods in one run
- ✅ Handles systems with **no solution** and **infinite solutions**
- ✅ Produces detailed educational logs for each operation
- ✅ Works with either quick terminal output or polished PDF export

---

## 📦 Requirements

- Python **3.13+**
- `uv` (recommended) for running tasks
- LaTeX installation (only required for PDF output)

Project dependency:
- `pylatex`

---

## ⚡ Quick Start

### 1) Clone and enter the project

```bash
git clone <your-repo-url>
cd eqsolve
```

### 2) Create environment and install dependencies

Using `uv`:

```bash
uv sync
```

If you prefer `pip`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

---

## ▶️ Usage

Run the solver module directly:

```bash
uv run -m src.main [equation1] [equation2] [options]
```

### Positional arguments

- `equation1` (optional): first equation
- `equation2` (optional): second equation

Defaults if omitted:
- `2x+5y=5`
- `7y-36=3x`

### Options

- `-v`, `--variable` → variable to isolate or work first (`x` or `y`, default: `x`)
- `-o`, `--output` → output mode (`cmd` or `pdf`, default: `pdf`)
- `-l`, `--language` → output language (`es` for Spanish, `en` for English, default: `es`)

---

## 🧪 Examples

### Print full solving process in terminal

```bash
uv run -m src.main "2x+5y=5" "7y-36=3x" --output cmd --variable x
```

### Print steps in English

```bash
uv run -m src.main "2x+5y=5" "7y-36=3x" --output cmd --language en
```

### Generate a PDF report

```bash
uv run -m src.main "2x+5y=5" "7y-36=3x" --output pdf --variable y
```

### Generate a PDF report in English

```bash
uv run -m src.main "2x+5y=5" "7y-36=3x" --output pdf --language en
```

This generates a PDF file named:
- `result.pdf`

---

## 📚 Pre-built Examples

The `/examples` folder contains **15 pre-built example cases**, each showcasing different equation systems and their solutions in both formats:

- `examples/example01/` through `examples/example15/`
  - `solution.pdf` — PDF report with step-by-step solving
  - `solution.log` — Terminal output with detailed steps

Browse these examples to see regular, no-solution, and infinite-solution systems.

---

## 🛠️ Makefile Commands

The project includes handy commands:

```bash
make format              # Format code with ruff
make check               # Lint checks with ruff
make type-check          # Type checks with ty
make test                # Run tests
make clean               # Remove caches and bytecode
make run-cmd             # Run default solver with terminal output
make run-pdf             # Run default solver with PDF output
make generate-snapshots  # Regenerate snapshot test files
make generate-examples   # Regenerate examples/example01..example15
make all                 # format + check + type-check + test + clean
```

---

## 🧠 How It Works (High-Level)

Without going deep into internals, the flow is:

1. Parse the 2 equations from CLI input.
2. Build expression/term objects.
3. Execute three solving strategies in sequence:
   - substitution
   - equalization
   - reduction
4. Log every major algebra step.
5. Emit output to terminal or generate PDF.

---

## 📁 Source Project Structure

```text
src/
  main.py                 # CLI entry point
  components/             # Equation, expression, and term models
  methods/                # Substitution, equalization, reduction
  logger/                 # Terminal and LaTeX loggers
  utils/                  # Numeric evaluation helpers
tests/                    # Unit + snapshot tests
examples/                 # example01..example12 outputs
```

---

## 🎯 Best Use Cases

- Learning/teaching algebraic solving methods
- Verifying manual solutions
- Creating clear step-by-step handouts
- Comparing methods on the same system

---

## ⚠️ Notes

- Designed for **2-equation linear systems** with variables `x` and `y`.
- PDF output needs a working LaTeX toolchain on your machine.
- Input equations should be valid linear expressions around `=`.
- Both terminal and PDF step-by-step logs are currently only in Spanish.

---

## 🤝 Contributing

Improvements are welcome.

Ideas you can contribute:
- Better input validation and user feedback
- More equation formats (exponents, roots, etc.)
- Additional solving methods
- Alternative output formats

---

## 🧾 License

This project is licensed under the MIT License.
See [LICENSE](LICENSE) for full details.

---

Built to make algebra solving transparent, educational, and reproducible. 🧮💡
