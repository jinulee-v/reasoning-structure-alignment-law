# OpenExempt Catala EV/NA/OE port

This port implements only three downstream tasks from the pinned OpenExempt
Python oracle:

| Scope | Output |
| --- | --- |
| `ExemptionValuation` (EV) | Independent maximum claim value for each eligible asset/exemption pair |
| `NonExemptAssets` (NA) | Minimum nonexempt value for each allowed jurisdiction choice |
| `OptimalExemptions` (OE) | One optimal jurisdiction, claim schedule, and nonexempt value |

## Input contract

All scopes accept `ExemptionInputs` in `Definitions.catala_en`:

- `allowed_jurisdictions`: the ordered AE result, supplied by the caller. Each
  entry is a separate exemption election, not a set of laws to combine.
- `joint_debtor`: whether the married/joint limits apply.
- `assets`: stable `asset_index`, dollar `value`, and `applicable_codes`.
  These codes are the EC result supplied by the caller, restricted to the
  allowed jurisdiction choices. They are not derived from asset descriptions.

`ExemptionCode` values map to source citations in `EXEMPTION_CODES.json`.
The caller must supply at least one jurisdiction, unique asset indices, and
valid codes from those jurisdictions. The current Catala implementation assumes
these preconditions; it does not validate them.

For example, the `ExemptionValuation` scope accepts an input file shaped like:

```json
{
  "case_inputs": {
    "allowed_jurisdictions": ["Federal", "Pennsylvania"],
    "joint_debtor": false,
    "assets": [
      {"asset_index": 0, "value": 1200,
       "applicable_codes": ["E05", "E42"]}
    ]
  }
}
```

The `E` codes above are illustrative; `EXEMPTION_CODES.json` supplies their
citation mapping.

The Python oracle's asset catalog stores expert curated
`applicable_exemptions`; its classification step filters those labels to
allowed jurisdictions. The Catala input adapter in
`scripts/check_openexempt_gold.py` uses saved AE and EC oracle results as
inputs. Therefore agreement on EV/NA/OE is conditional on AE/EC and does not
establish either classification task.

EV treats each eligible asset/exemption pair independently, with full unused
limits at the start of that calculation. NA and OE search estate-wide
allocations, accounting for used limits, item counts, fallback relationships,
and mutual exclusions. `StatuteRules.catala_en` holds the per-code numeric
rules beside the source prose; `Definitions.catala_en` holds the shared
allocation helpers, and `Api.catala_en` implements EV, NA, and OE. Some source
eligibility conditions are deliberately outside this three-task input
contract; see `ALIGNMENT_REVIEW.md`.

## Rebuild and check

From a checkout with the pinned OpenExempt source at
`data/raw_without_definitions/openexempt/upstream`:

```bash
python3 scripts/rebuild_openexempt_gold.py
```

The rebuild runs `scripts/restrict_openexempt_gold_to_ev_na_oe.py` after the
existing generator. Check against saved oracle cases:

```bash
python3 scripts/check_openexempt_gold.py .port/openexempt/oracle_smoke.jsonl
```

The saved oracle cases contain AE, EC, EV, NA, and OE answers. The checker
feeds AE and EC into Catala and compares only EV, NA, and OE. Large estates
may take substantial time because NA/OE enumerate allocation states.
