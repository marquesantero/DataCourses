# Contract as code · optional lab 11.09

Lighthouse’s [contract](contract.json) uses a 900-second threshold and a strict `>` comparison. At 900 seconds the event is on time. At 901 seconds the rule notifies Operations. Would your tests catch an accidental change to 600 seconds?

This lab uses a small, purpose-built JSON format. If your team uses the [Open Data Contract Standard](https://github.com/bitol-io/open-data-contract-standard), validate against your chosen version and document how its fields map to consumer tests.

## 1. Test locally

From this directory, use Python 3.10 or later. The local tests use only the standard library.

```bash
python -m unittest -v
```

Expect five passing tests. Read the fixed cases in [test_contract.py](test_contract.py). Calculating both the expected and observed result from the same threshold could hide an accidental change.

In a copy, set only the threshold to 600. The version check and the cases for 899 and 900 seconds should fail. Restore the original before continuing. For a real policy change, ask Operations to review the 599, 600, and 601 second cases. Update the version and both sets of tests together.

Missing or negative durations require a clock check before classification. This corresponds to the envelope checks in section 3.02 of the main notebook.

## 2. Compare Python and Spark

Use a development workspace with Jobs, workspace files, and serverless notebook compute. The [bundle](databricks.yml) creates an unscheduled job. Its [integration notebook](validate_delay.py) compares a Python function and a Spark expression with five approved results. It leaves the course tables untouched.

Authenticate the [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) against your development workspace. Check your identity, target, and permissions. Running the job may incur charges.

```bash
databricks current-user me
databricks bundle validate -t dev
databricks bundle deploy -t dev
databricks bundle run -t dev check_delay
```

Validation checks the configuration. Running the job tests the data. Inspect the `validate_cases` task if it fails. To clean up, review the target and resources shown by `databricks bundle destroy -t dev` before confirming removal.

## 3. Use the checks in CI

In a Linux runner with Python installed, run these commands from this directory before deployment.

```bash
set -euo pipefail
python -m unittest -v
```

In an authorized, isolated environment, run the validation, deployment, and integration steps above. Stop on any failing command. Keep credentials away from untrusted pull requests. Promote changes only after the tests pass and the contract owner approves them. See [CI/CD on Databricks](https://docs.databricks.com/aws/en/dev-tools/ci-cd). This exercise does not provision a runner.
