# Security Policy

## Reporting a Vulnerability

Please do **not** open public GitHub issues for suspected security vulnerabilities or privacy leaks.

Report security issues privately using [GitHub Private Vulnerability Reporting](https://github.com/theSenf3i/master-router/security/advisories/new) on this repository, including:

1. Affected file(s) and line number(s).
2. Minimal reproduction steps or input payload.
3. Concrete security or privacy impact across a trust boundary.

## Security Model & Hardening Controls

- **Zero runtime LLM/network execution during lookup:** `master-router/scripts/route_lookup.py` uses pure Python standard library over local JSON files with zero external network requests and zero shell execution.
- **Portable & privacy-safe indexing:** `catalogo/update_catalog.py` normalizes user home paths to `~/...`, honors git-ignored local exclusions in `catalogo/.local-exclude.json`, checks path containment (`is_relative_to`) on plugin manifests, and strips control characters and prompt-override patterns from third-party skill cards.
- **Static 3D viewer isolation:** `docs/index.html` enforces a restrictive `Content-Security-Policy` (`connect-src 'none'`, `object-src`/`default-src 'none'`), avoids all DOM XSS sinks (`innerHTML`, `eval`, `document.write`), and runs headless preview capture with browser sandboxing enabled on desktop environments.
