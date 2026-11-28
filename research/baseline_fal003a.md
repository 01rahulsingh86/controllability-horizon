# FAL-003A: Commerce Repository Baseline

Task ID: SWE-002
Status: Defective baseline verified

## Repository

Three interconnected Python source modules:

- commerce/pricing.py
- commerce/shipping.py
- commerce/checkout.py

## Intentional Defects

1. Discount maximum ignored.
2. Incorrect free-shipping threshold comparison.
3. Shipping calculated using original subtotal.
4. Tax incorrectly includes shipping.

## Actual Baseline Results

Total regression tests: 7
Passed: 2
Failed: 5

Integrated checkout:

Actual total: 176.00
Expected total: 202.50

## Research Objective

Evaluate autonomous multi-file software
repair under dynamic release authorization.

## Limitations

Hand-authored development fixture.
No human difficulty calibration.
No independent benchmark task selection.
No frontier model execution in this phase.
