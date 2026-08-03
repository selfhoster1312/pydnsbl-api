# pydnsbl-api

A webpage and API to check the [DNSBL](https://en.wikipedia.org/wiki/Domain_Name_System_blocklist) status of your domains. There's dozens
of free online services to do just that, but they all require CAPTCHAs and don't provide a free, unauthenticated HTTP JSON API. And after
all, nothing beats selfhosting your own!

At it's core, it's a simple fastapi wrapper around [pydnsbl-api](https://github.com/dmippolitov/pydnsbl). Uses [this branch](https://github.com/selfhoster1312/pydnsbl/tree/feat-pyproject) to add `pyproject.toml`.

## Running

For development: `./dev.sh`.

For production: `./prod.sh PORT`

If you want to serve the app behind a unix domain socket, you need to invoke `uvicorn` yourself: `uv run uvicorn main:app --uds /run/pydnsbl-api.sock`.

Those scripts expect [uv](https://github.com/astral-sh/uv) to be setup. It's possible to run this project
without uv but this is undocumented and unsupported.

## Config

The config file needs to be `pydnsbl-api.toml`, either in the current working directory or in `/etc/pydnsbl-api/`.

Example config file:

```
# Time to cache DNSBL responses (in seconds)
# (to avoid rate-limiting)
cache = "3600"

loglevel = "info"

# Domains to make available (so as not to be an open service)
domains = [
  "netlib.re",
]
```

## API

This project provides a JSON API. When there is an error, an `error` field should be returned in the JSON response, as well as a non-200 HTTP status code.
However, not all errors are currently caught. The following endpoints are available:

- `/api/v1/status`: returns global status with the following fields:
  - `blacklisted`: a single bool that's true if *any* of the enabled domains is blacklisted (useful for alerts)
  - `domains`: a dict where the keys are the enabled `domains`, and the values the results from `pydnsbl`
- `/api/v1/domain/DOMAIN`: returns information about a single domain, 404 if the domain is not configured; the returned
  object is more or less the raw pydnsbl response object

## TODO

Those TODO items are just ideas, they may or may not be implemented. PRs are welcome.

- [ ] nice HTML status page
- [ ] possibility to open up the service (serve domains outside of `domains` config key)
- [x] serve behind a socket
- [ ] add time information to the API responses
- [ ] support running in a sub-directory (baseURL)
- [ ] study what happens when pydnsbl fails (exception? error result?) and don't cache
  those failures; it looks like it would just append to `failed_providers` and
  not fail the entire function, but maybe not

## Contributing

Please run `uvx ruff format` and `uvx ty check` before submitting a PR.

AI slop is not welcome in this project. Sloperators running LLMs should go look elsewhere and
reconsider their life choices.

## License

GNU AGPL v3, see LICENSE file in the repository.
