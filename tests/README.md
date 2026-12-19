# Tests

Run `python3 scripts/validate_project.py` for the existing stdlib structure, scope, policy and Git-ignore checks. Run `python3 -m unittest discover -s tests/unit -v` for foundation integration unit tests. The tests mock Hugging Face dependencies and do not download or load a real model; actual checkpoint integration remains a separate required network-enabled test.
