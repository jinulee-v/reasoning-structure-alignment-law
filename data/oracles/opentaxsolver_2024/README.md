# OpenTaxSolver 2024 federal oracle

`expected_lines.json` records numeric Form 1040 and Schedules 1–3 line values
from the two example inputs in OpenTaxSolver 2024 v22.07. It contains no names,
addresses, tax IDs, or raw example input text. Each case includes the SHA-256
of its source input file.

Regenerate it with:

```sh
python3 scripts/opentaxsolver_2024_oracle.py \
  /path/to/OpenTaxSolver2024_22.07_linux64.tgz \
  --output data/oracles/opentaxsolver_2024/expected_lines.json
```

The script verifies the official archive SHA-256, compiles
`src/taxsolve_US_1040_2024.c` with GCC, and checks its outputs against the
binary shipped in the same archive. The official archive is available at
<https://opentaxsolver.sourceforge.net/download2024.html> and is licensed
GPLv2 by the upstream project. No upstream C code or raw tax returns are
copied into this directory.

Pass one or more `--input /path/to/return.txt` options to run additional
returns. The script copies CSV files from each input's directory so Form 8949
spreadsheet imports can resolve. It emits only numeric line outputs and the
input file's hash.

The examples are structured tax-form entries with field comments. They are
not natural-language question/answer cases like SARA's `tests_nl`. Two inputs
cannot establish full-return branch coverage. Form 8949 page fields are
excluded from the flat JSON because their labels repeat across pages; a
page-aware parser is needed before comparing those fields.
