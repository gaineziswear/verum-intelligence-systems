# Architecture

```text
Founder / approved operator
          |
Command + policy boundary
          |
+---------+-------------------+
|                             |
Forecast API              Agent coordinator
|                             |
Football / Racing        Research / Quant / Red Team
|                             |
Probability engines     Evidence synthesis
+--------------+--------------+
               |
       Forecast + outcome ledger
               |
       Calibration / backtesting
               |
      Licensed source adapters
```

## Design principles

1. Separate product boundary from VERUM Human Intelligence.
2. Deterministic statistical models own probabilities; language agents critique evidence and assumptions but cannot silently replace model outputs.
3. Provider-neutral agent and data connector interfaces.
4. Preserve input snapshots, source rights, retrieval timestamps, model versions, checksums, and outcomes.
5. No betting, trading, payments, fund transfers, account changes, or publishing execution.

See `CONNECTORS.md` for the v0.2 adapter contract and `GOVERNANCE.md` for non-negotiable controls.
