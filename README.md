# subhunter

**Subdomain discovery** combining passive certificate-transparency lookups (crt.sh) with a threaded DNS brute-force wordlist.

## Install
```bash
pip install -r requirements.txt
```

## Usage
```bash
python subhunter.py example.com
python subhunter.py example.com -w wordlist.txt -t 50
python subhunter.py example.com --no-passive --json
```

## Example
```
Found 6 live subdomains for example.com:
   api.example.com                               93.184.216.34
   www.example.com                               93.184.216.34
```

- Passive source: `crt.sh` certificate transparency logs.
- Active: resolves a built-in (or custom) wordlist over DNS.

## Scope & ethics
Enumerate domains you own or are authorized to assess. crt.sh queries are passive; DNS resolution generates lookups only (no requests to the hosts themselves).

MIT licensed.
