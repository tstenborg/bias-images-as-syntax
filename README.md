# BIAS (Bias Images As Syntax): An AI Co-designed Esolang with Python and TypeScript Interpreters

[![super-linter](../../actions/workflows/super-linter.yml/badge.svg)](../../actions/workflows/super-linter.yml)

This repository holds digital resources associated with the article "BIAS (Bias
Images As Syntax): An AI Co-designed Esolang with Python and TypeScript
Interpreters" [[1](#references)]. That article describes a new programming
language, BIAS, which encodes programs as astronomical CCD bias frames. BIAS
can be used for general-purpose programming but was primarily developed as an
exercise in AI co-design and experimental programming.

---

<figure>
  <img src="assets/bias-tiny-adder.svg" alt="30 by 15 greyscale image of a BIAS tiny-adder program computing 100.0 + 17.0." width="100%">
  <figcaption>Figure 1. In BIAS, images are programs. This 30 by 15 greyscale program computes 100.0 + 17.0.</figcaption>
</figure>

---

## Table of Contents

- [Key Files](#key-files)
- [Software Requirements](#software-requirements)
- [Getting Started](#getting-started)
- [Quality Assurance](#quality-assurance)
- [Acknowledgements](#acknowledgements)
- [References](#references)
- [Citation](#citation)
- [License](#license)

## Key Files

### BIAS Specification

| File                           | Notes                                                      |
| :----------------------------- | :--------------------------------------------------------- |
| `spec/bias-execution-model.md` | [BIAS execution model](spec/bias-execution-model.md).      |
| `spec/bias-file-format.md`     | [BIAS file format](spec/bias-file-format.md).              |
| `spec/bias-language-spec.md`   | [BIAS language specification](spec/bias-language-spec.md). |

### BIAS Implementation

| File                  | Notes                               |
| :-------------------- | :---------------------------------- |
| `src/python/*.py`     | [Python code](src/python/).         |
| `src/typescript/*.ts` | [TypeScript code](src/typescript/). |

### BIAS Examples

| File                               | Notes                                      |
| :--------------------------------- | :----------------------------------------- |
| `examples/array-manipulator.fits`  | [In dev.] Array manipulation tester.       |
| `examples/conditional-tester.fits` | [In dev.] Conditional operations tester.   |
| `examples/looper.fits`             | [In dev.] Looping tester.                  |
| `examples/n-body-simulation.fits`  | [In dev.] Solar System _N_-body simulator. |
| `examples/table-reader.fits`       | [In dev.] Table reading tester.            |
| `examples/tiny-adder.fits`         | Adds two numbers.                          |

## Software Requirements

The Python interpreter is the canonical BIAS interpreter. The TypeScript
interpreter is a complementary interpreter, especially well-suited to
browser-based visualisation.

Software requirements are segregated into Python and TypeScript sections. Users
may elect to ensure support for both interpreters, but support for only one is
strictly necessary.

### Python Requirements

| Software                                                       | Notes                                                                                                                                                                                                                                                                                                                                    |
| :------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python                                                         | [Available here](https://www.python.org/). Free.                                                                                                                                                                                                                                                                                         |
| pip<br>&nbsp;                                                  | [Available here](https://pip.pypa.io/en/stable/). Free.<br>&nbsp;&nbsp;&nbsp;Often bundled with Python.                                                                                                                                                                                                                                  |
| Python Launcher (`py`)<br>&nbsp;<br>&nbsp;<br>&nbsp;<br>&nbsp; | Optional. Free.<br>&nbsp;&nbsp;&nbsp;Arch Linux: Get with `yay -S python-launcher`<br>&nbsp;&nbsp;&nbsp;Fedora: Get with `sudo dnf install python-launcher`<br>&nbsp;&nbsp;&nbsp;Linux/Unix (general): Use [crates.io](https://crates.io/crates/python-launcher/) or Homebrew.<br>&nbsp;&nbsp;&nbsp;macOS, Windows: Bundled with Python. |

### Python Configuration

A known compatible operating environment comprises Python at the version
specified in `.python-version`, and the packages at the versions specified in
`requirements.txt`. It's recommended a Python virtual environment be created,
then the dependencies installed. Steps vary by Python development environment
and operating system, but some common options are given below.

<details>
<summary>Option 1: Python Launcher, Python and Visual Studio Code (Windows)</summary>

<!-- jscpd:ignore-start -->

<br>

From the Visual Studio Code terminal, at the repository root, create a virtual
environment:

    py -m venv .venv

(Optional) Alternatively, if you have more than one Python installation, you
can create a version-specific virtual environment. E.g., for Python 3.14.x:

    py -3.14 -m venv .venv

Once a Python virtual environment has been created, it should be linked to
Visual Studio Code.

1. Press `Ctrl + Shift + P` to open the Visual Studio Code Command Palette.

2. Type or select **Python: Select Interpreter**.

3. Select the newly created virtual environment from the drop-down list.

Lastly, from the Visual Studio Code terminal, install the dependencies:

    python -m pip install -r requirements.txt

<!-- jscpd:ignore-end -->

</details>

<details>
<summary>Option 2: Python Launcher and Python (Linux)</summary>

<!-- jscpd:ignore-start -->

<br>

From a command line, at the repository root, create a virtual environment:

    py -m venv .venv

(Optional) Alternatively, if you have more than one Python installation, you
can create a version-specific virtual environment. E.g., for Python 3.14.x:

    py -3.14 -m venv .venv

Next, activate the virtual environment:

    source .venv/bin/activate

Lastly, install the dependencies:

    python -m pip install -r requirements.txt

<!-- jscpd:ignore-end -->

</details>

<details>
<summary>Option 3: Python Launcher and Python (Windows)</summary>

<!-- jscpd:ignore-start -->

<br>

From a command line, at the repository root, create a virtual environment:

    py -m venv .venv

(Optional) Alternatively, if you have more than one Python installation, you
can create a version-specific virtual environment. E.g., for Python 3.14.x:

    py -3.14 -m venv .venv

Next, activate the virtual environment.

Windows (Command Prompt):

    .venv\Scripts\activate.bat

Windows (PowerShell):

    .venv\Scripts\Activate.ps1

Lastly, install the dependencies:

    python -m pip install -r requirements.txt

<!-- jscpd:ignore-end -->

</details>

<details>
<summary>Option 4: Python (Linux, macOS)</summary>

<br>

From a command line, at the repository root, create a virtual environment:

    python3 -m venv .venv

(Optional) Alternatively, if you have more than one Python installation, you
can create a version-specific virtual environment. E.g., for Python 3.14.x:

    python3.14 -m venv .venv

Next, activate the virtual environment:

    source .venv/bin/activate

Lastly, install the dependencies:

    python -m pip install -r requirements.txt

</details>

<details>
<summary>Option 5: Python (Windows)</summary>

<br>

From a command line, at the repository root, create a virtual environment:

    python -m venv .venv

(Optional) Alternatively, if you have more than one Python installation, you
can create a version-specific virtual environment. E.g., for Python 3.14.x
installed in `C:\Users\<YourUsername>\AppData\Local\Programs\Python\Python314\python.exe`:

    "C:\Users\<YourUsername>\AppData\Local\Programs\Python\Python314\python.exe" -m venv .venv

Next, activate the virtual environment.

Windows (Command Prompt):

    .venv\Scripts\activate.bat

Windows (PowerShell):

    .venv\Scripts\Activate.ps1

Lastly, install the dependencies:

    python -m pip install -r requirements.txt

</details>

### TypeScript Requirements

| Software             | Notes                                                                                                    |
| :------------------- | :------------------------------------------------------------------------------------------------------- |
| Node.js              | [Available here](https://nodejs.org/). Free.                                                             |
| npm<br>&nbsp;        | Package manager. Free.<br>&nbsp;&nbsp;&nbsp;Typically bundled with Node.js.                              |
| TypeScript<br>&nbsp; | [Available here](https://www.typescriptlang.org/). Free.<br>&nbsp;&nbsp;&nbsp;Can be installed with npm. |

### TypeScript Configuration

A known compatible operating environment comprises TypeScript with the
dependencies at the versions specified in the `package.json` Node.js/npm
project file. Installing the project dependencies on a per-project basis via
npm is recommended. From a command prompt, at the repository root, install
TypeScript and the other project dependencies using:

    npm install

The TypeScript version installed can be verified via:

    npx tsc --version

The TypeScript BIAS interpreter can then be compiled, using configuration
settings in `tsconfig.json`, via:

    npx tsc

## Getting Started

To begin the canonical Python BIAS interpreter, the script `bs_interpreter.py`
should be run with Python. Please specify an input BIAS program in FITS file
format. E.g.,:

    python src/python/bs_interpreter.py examples/tiny-adder.fits

> [!NOTE]
> The Python BIAS interpreter works.
> The TypeScript BIAS interpreter is in active development.

## Quality Assurance

The repository code was tested in the following environment.

<details>
<summary>Windows Test Environment</summary>

<br>

| Type                | Component          | Version                                   |
| :------------------ | :----------------- | :---------------------------------------- |
| Platform            | Operating system   | Windows 11, 26H2 (OS Build 26300.10248)   |
| Software            | Node.js            | 26.14.0                                   |
| &quot;              | Python             | See [.python-version](.python-version).   |
| &quot;              | TypeScript         | 7.0.2                                     |
| &quot;              | Visual Studio Code | 1.149.1                                   |
| &quot;              | npm                | 11.21.3                                   |
| &quot;              | pip                | 26.3                                      |
| Python packages     | -                  | See [requirements.txt](requirements.txt). |
| TypeScript packages | -                  | See [package.json](package.json).         |

</details>

## Acknowledgements

Microsoft Copilot [[2](#references)] was used as a system design and
implementation planning aid. BIAS was conceived by the author.

## References

1. T. N. Stenborg, "BIAS (Bias Images As Syntax): An AI Co-designed Esolang
   with Python and TypeScript Interpreters", in _Astron. Data Anal. Softw.
   Syst. XXXVI_, in Astronomical Society of the Pacific Conference Series,
   (submitted).

2. _Microsoft Copilot_. (2026). Microsoft. Accessed: 18&ndash;19 September 2026.
   [AI model output, Microsoft Copilot application (cloud‑based service)]
   Available:
   [Download the Microsoft Copilot app](https://www.microsoft.com/en-us/copilot/download-copilot-app).

## Citation

Citation details are available by clicking **Cite this repository** in the
GitHub sidebar.

## License

Copyright 2026 Travis Stenborg.

This repository is licensed under the Apache License, Version 2.0 (the
"License"); you may not use repository files except in compliance with the
License.

You may obtain a copy of the License from the [LICENSE](./LICENSE) file, or
from the [Apache Software Foundation](https://apache.org/licenses/LICENSE-2.0).
