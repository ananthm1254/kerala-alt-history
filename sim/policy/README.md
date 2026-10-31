# Policy rules and parameter catalogue

This directory holds the rules-as-code parameter tree and policy definitions.
The policy catalogue is in `catalogue/` (see `catalogue/README.md`); `params/` holds dated parameters.

## File format (`params/*.yaml`)
Each file defines dotted parameter paths mapping to:
- `unit`: parameter unit or type (`bool`, `mult`, etc.)
- `default`: base value
- `changes`: list of dated transitions `[{from: "YYYY-MM", value: <val>, by: <source>}]`
- `note`: optional explanatory note

## Rules
- Every change MUST specify `by` (e.g. `canon:<id>`, `k7:<menu>`, `act:<id>`, `directive:<id>`, `budget:<year>`).
- Dates in `from` must be strictly formatted as `YYYY-MM`.
- Parameter history is immutable: new changes cannot precede existing changes.
