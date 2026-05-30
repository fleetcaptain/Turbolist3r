# Modernization Report

## Repository inspection

**Original purpose:** Turbolist3r is a Sublist3r fork for passive subdomain discovery plus optional DNS analysis focused on identifying A records, CNAME records, and possible subdomain-takeover leads.

**Expected workflow:** Users run `turbolist3r.py` with `-d DOMAIN`, optionally choose engines with `-e`, save discovered hosts with `-o`, brute force with `-b`, and run DNS classification with `-a` / `--saverdns`.

**Entry point:** `turbolist3r.py` contains the CLI parser and `if __name__ == "__main__"` execution path. The bundled `subbrute/subbrute.py` module is used only when bruteforce is enabled.

**Original dependency set:** `dnslib`, `argparse`, and `requests` were listed without versions. The code also imports `dns.resolver` from `dnspython` through `subbrute`, but `dnspython` was not listed.

**External services:** Google, Yahoo, Bing, Ask, Baidu, Netcraft, DNSDumpster, VirusTotal, ThreatCrowd, crt.sh, PTRArchive, HackerTarget, AlienVault OTX, and DNS resolvers.

**Original Python target:** The source still carried Python 2/3 compatibility branches (`urlparse`, `urllib`, `unicode`, PyPI `argparse`). Modern support was verified on Python 3.13, the newest interpreter installed in this workspace. Python 3.14.5 is the current upstream stable Python release as of May 2026, but Python 3.14 was not available locally for execution. Python 2 is not supported.

## Root causes preventing reliable execution

1. **Missing runtime dependency:** `subbrute` imports `dns.resolver`, but `dnspython` was absent from `requirements.txt`. Running `python turbolist3r.py -d google.com -e ssl -b -q` raised:

   ```text
   NameError: name 'subbrute' is not defined
   ```

2. **Obsolete dependency:** `argparse` was listed as a PyPI dependency even though it is part of Python 3's standard library.

3. **Python 3 compatibility bug:** `GoogleEnum.check_response_errors()` referenced Python 2's `unicode` name. With a non-text or missing response, Python 3 raised:

   ```text
   NameError: name 'unicode' is not defined
   ```

4. **Missing-response parser crashes:** Several `extract_domains()` implementations initialized local result variables inside `try` blocks. When changed HTML or failed network responses caused parsing errors, child workers could raise:

   ```text
   UnboundLocalError: cannot access local variable 'links' where it is not associated with a value
   ```

5. **Python 3.13 syntax warning:** Running with syntax warnings as errors failed on `subbrute/subbrute.py`:

   ```text
   SyntaxError: invalid escape sequence '\.'
   ```

6. **dnspython API modernization:** `subbrute` used `Resolver.query()`. dnspython 2 retains it for compatibility but documents `Resolver.resolve()` as the modern API.

7. **Changed or unavailable third-party APIs:**

   * ThreatCrowd no longer resolved in live checks.
   * PTRArchive returned `404`.
   * VirusTotal's old `/en/domain/{domain}/information/` page now redirects to the GUI; the documented subdomain relationship is API v3 and requires `x-apikey`.
   * DNSDumpster can omit the CSRF token for automated requests; the tool now reports and skips instead of crashing.
   * crt.sh's legacy `q=%25.domain&output=json` form was flaky in testing, while the `Identity=%25.domain&output=json` form returned JSON successfully.

## Fixes performed

* Pinned runtime dependencies:
  * `dnslib==0.9.26`
  * `dnspython==2.8.0`
  * `requests==2.34.2`
* Removed PyPI `argparse` dependency.
* Added compatibility tests under `tests/test_modern_compat.py`.
* Added safe empty-response handling in the base enumerator.
* Replaced Python 2 `unicode` checks with a cross-version `text_type` tuple.
* Initialized parser result lists before `try` blocks so failed parsing returns empty results instead of raising.
* Updated crt.sh collection to use JSON from `https://crt.sh/?Identity=%25.{domain}&output=json`.
* Replaced dead PTRArchive passive DNS with HackerTarget Host Search while preserving the `passivedns` engine name and adding `hackertarget`.
* Kept `threatcrowd` as a compatibility engine name but mapped it to AlienVault OTX passive DNS. `OTX_API_KEY` is supported for authenticated use.
* Updated VirusTotal to API v3 subdomains. `VIRUSTOTAL_API_KEY` or `VT_API_KEY` is required.
* Added clear skip messages for API keys, rate limits, and unavailable sources.
* Updated `subbrute` to avoid invalid regex escapes and prefer `Resolver.resolve()`.
* Updated README installation, Python compatibility, data-source notes, and verification commands.
* Added this report and `CHANGELOG.md`.

## Verification commands and results

Baseline failures reproduced:

```powershell
py -3.13 -m venv $env:TEMP\turbolist3r-baseline-py313
& "$env:TEMP\turbolist3r-baseline-py313\Scripts\python.exe" -m pip install -r requirements.txt
& "$env:TEMP\turbolist3r-baseline-py313\Scripts\python.exe" turbolist3r.py -d google.com
& "$env:TEMP\turbolist3r-baseline-py313\Scripts\python.exe" turbolist3r.py -d google.com -e ssl -b -q
& "$env:TEMP\turbolist3r-baseline-py313\Scripts\python.exe" -W error::SyntaxWarning -m py_compile turbolist3r.py subbrute\subbrute.py
```

Post-fix clean install and tests:

```powershell
py -3.13 -m venv $env:TEMP\turbolist3r-modern-py313
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" -m pip install --upgrade pip
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" -m pip install -r requirements.txt
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" -W error::SyntaxWarning -m py_compile turbolist3r.py subbrute\subbrute.py
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" -m unittest -v tests.test_modern_compat
```

Result: dependency installation succeeded; syntax-warning compile check exited `0`; 4 unit tests passed.

Live default-engine enumeration:

```powershell
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" turbolist3r.py -d google.com -q -o $env:TEMP\turbolist3r-google-subdomains.txt
```

Result: exit code `0`; output file created; 50 non-empty `google.com` host lines were written.

Live enumeration plus DNS analysis:

```powershell
& "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" turbolist3r.py -d google.com -e hackertarget -q -o $env:TEMP\turbolist3r-google-hackertarget-hosts.txt -a --saverdns $env:TEMP\turbolist3r-google-analysis.txt
```

Result: exit code `0`; 50 hosts written; analysis file created with 52 non-empty lines, including A and CNAME records.

Bundled `subbrute` smoke check:

```powershell
$names = "$env:TEMP\turbolist3r-subbrute-names.txt"
$resolvers = "$env:TEMP\turbolist3r-subbrute-resolvers.txt"
Set-Content -Path $names -Value "www"
Set-Content -Path $resolvers -Value "8.8.8.8"
@"
from subbrute import subbrute
result = subbrute.print_target('google.com', None, r'$names', r'$resolvers', 1, False, False, [], False)
print(len(result), sorted(result))
"@ | & "$env:TEMP\turbolist3r-modern-py313\Scripts\python.exe" -
```

Result: returned `google.com` and `www.google.com` using a two-entry smoke fixture.

## Remaining limitations

* Search-engine HTML scraping remains brittle by nature. The parsers now fail closed, but future markup changes can reduce results.
* Some public sources rate-limit or block automated access. This is expected for DNSDumpster, AlienVault OTX anonymous use, and sometimes crt.sh.
* VirusTotal now requires an API key; unauthenticated scraping is no longer a compatible replacement for its documented API.
* HackerTarget free API usage is limited by that provider.
* The full bundled `subbrute` wordlist was not run end-to-end against `google.com` because that is a large active DNS brute-force operation. A small smoke test verifies import and resolver compatibility.

## Security concerns

* Only run enumeration against domains you own or are authorized to test.
* `-b` performs active DNS bruteforcing and may generate high query volume.
* `-p` performs TCP connection attempts against discovered hosts.
* Public OSINT services can log queries and may have terms of service, quotas, or API-key handling requirements.
* API keys should be passed through environment variables and never committed.

## Suggested future improvements

* Add provider-specific modules with structured interfaces instead of HTML regex parsing.
* Add a `--json` output mode for machine-readable results.
* Replace multiprocessing/thread side effects with explicit `threading.Thread` or `multiprocessing.Manager()` usage.
* Add retry/backoff and status-code handling consistently across all HTTP engines.
* Add CI for Python 3.11, 3.12, and 3.13.
* Add optional integration tests guarded by environment variables and rate-limit safeguards.

## References

* dnspython 2.x `resolve()` API and Python version support: https://dnspython.readthedocs.io/en/latest/whatsnew.html
* Python release versions: https://www.python.org/doc/versions/
* VirusTotal API v3 domain subdomains endpoint: https://docs.virustotal.com/reference/domain-object-subdomains
* VirusTotal API v3 domain report authentication requirement: https://docs.virustotal.com/reference/domain-info
* HackerTarget Host Search API and free limits: https://hackertarget.com/find-dns-host-records/
* AlienVault OTX API portal: https://otx.alienvault.com/api
* crt.sh certificate search: https://crt.sh/
