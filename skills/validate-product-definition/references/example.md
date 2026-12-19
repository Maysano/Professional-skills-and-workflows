# Synthetic validation example

Input: an existing ODPS document, such as the SDK's `examples/product.yaml`. Run the SDK validator and report its diagnostics. An invalid or incomplete document remains the user's draft; do not equate schema validity with business acceptance. Expected result: spec and validation outcome, errors or warnings, and unresolved decisions. The SDK example was observed valid in a local 0.9.0 checkout; this package has no assistant smoke-test evidence.
