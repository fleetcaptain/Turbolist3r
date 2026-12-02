# Changelog

## Unreleased

### Compatibility fixes

* `requirements.txt`
  * Pinned `dnslib`, `dnspython`, and `requests`.
  * Removed PyPI `argparse`; Python 3 includes `argparse` in the standard library.
  * Added missing `dnspython` dependency required by bundled `subbrute`.

* `turbolist3r.py`
  * Added safe handling for missing HTTP responses.
  * Replaced Python 2 `unicode` usage with Python 3-compatible text checks.
  * Initialized parser result lists before parsing to prevent `UnboundLocalError` on changed or empty third-party responses.
  * Updated crt.sh enumeration to use JSON from the current `Identity` query form.
  * Replaced dead PTRArchive passive DNS lookup with HackerTarget Host Search while keeping `passivedns` compatibility and adding `hackertarget`.
  * Replaced ThreatCrowd lookup with AlienVault OTX passive DNS behind the existing `threatcrowd` engine name and new `otx` alias.
  * Updated VirusTotal lookup to API v3 subdomains and documented the required API key environment variables.
  * Added clearer messages for skipped API-key and rate-limited sources.
  * Improved domain normalization in enumerator classes.
  * Added a clear failure path if bruteforce is requested but `subbrute` cannot be imported.

* `subbrute/subbrute.py`
  * Fixed Python 3.13 invalid regex escape warning.
  * Added a resolver compatibility wrapper that prefers `Resolver.resolve()` and falls back to `Resolver.query()` for older dnspython releases.

### Documentation

* `README.md`
  * Added Python 3.13 setup instructions for Windows and Unix-like systems.
  * Added compatibility-test commands.
  * Added current data-source notes and API-key requirements.
  * Updated dependency documentation to match pinned runtime requirements.

* `MODERNIZATION_REPORT.md`
  * Added repository inspection, root-cause analysis, API-change notes, verification commands, limitations, security concerns, and future improvements.

### Tests

* `tests/test_modern_compat.py`
  * Added regression tests for missing-response parser behavior.
  * Added regression test for Python 3 text handling in the Google enumerator.
  * Added crt.sh JSON parsing test.
  * Added HackerTarget Host Search CSV parsing test.
