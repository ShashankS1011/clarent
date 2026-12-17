# Quality Function Deployment (QFD) — methodology card

## Origin
Quality Function Deployment (QFD) is an established systems/design method. This implementation operationalizes the issue's stated model; historical details are not independently verified here.

## Sources
- Issue specification and linked bibliography in the repository research catalog; existence noted, primary source not opened for this implementation.

## Problem it solves
Rank technical requirements from weighted user needs using a validated House of Quality matrix.

## When to use / when NOT to use
Use when the inputs can be stated explicitly and a deterministic structural analysis is useful. Do not treat the result as proof of real-world safety or product quality.

## How it maps to software work
Use the JSON input to make design assumptions, controls, or customer priorities reviewable alongside code and architecture decisions.

## Inputs and outputs
A JSON file in examples/ demonstrates the schema. CLI output is text by default; use --format json for machine-readable results.

## Algorithm (what is deterministic)
The engine validates identifiers and required fields, then computes matrix structure or weighted scores without an LLM or external dependencies.

## Limitations
The implementation uses only the relationships explicitly supplied. Missing relationships are treated as zero. It does not infer causal truth. QFD's 9/3/1 scale and 1–5 need weights are conventional issue-specified inputs, not empirically calibrated thresholds.

## Prior art (GitHub scan)
No independent prior-art scan was run for this contribution. The issue's research catalog entry is recorded as existing, not as a source read.

## Worked example
Run `clarent qfd rank methods/qfd/examples/qfd.json` after installing the project in editable mode. The example is SYNTHETIC.

## Evaluation
No empirical evaluation is claimed. Unit tests cover deterministic validation and example execution.
