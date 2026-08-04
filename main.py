from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import asyncio
from cachetools import cached, TTLCache
from pathlib import Path
import pydnsbl
import logging
import sys
import tomllib
from typing import List

VERSION = "0.1"

configFiles = [
    Path("pydnsbl-api.toml"),
    Path("/etc/pydnsbl-api/pydnsbl-api.toml"),
]


def loadConfig(files: List[Path]) -> dict:
    cfg = None
    for path in files:
        if path.is_file():
            with open(path, "rb") as file:
                cfg = tomllib.load(file)
                return cfg
    if cfg is None:
        print(
            "ERROR: Configuration file pydnsbl-api.toml not found in current directory or /etc/pydnsbl-api/"
        )
        sys.exit(1)


cfg = loadConfig(configFiles)

if "loglevel" in cfg.keys():
    val = cfg["loglevel"]
    if val == "debug":
        loglevel = logging.DEBUG
    elif val == "info":
        loglevel = logging.INFO
    elif val == "warn":
        loglevel = logging.WARN
    elif val == "error":
        loglevel = logging.ERROR
    else:
        print(f"ERROR: Invalid loglevel `{val}` in config.toml. Quitting")
        sys.exit(1)
else:
    loglevel = logging.INFO

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=loglevel,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)


if "domains" not in cfg:
    logger.error("No `domains` configured in config.toml. Quitting")
    sys.exit(1)

if "cache" not in cfg:
    cacheTTL = 3600
else:
    cacheTTL = cfg["cache"]


def dnsbl_result_to_dict(res):
    return {
        "addr": res.addr,
        "blacklisted": res.blacklisted,
        "detected_by": res.detected_by,
        "categories": list(res.categories),
        "providers": list(map(lambda x: x.host, res.providers)),
        "failed_providers": list(map(lambda x: x.host, res.failed_providers)),
    }


# Cached for 1 hour
@cached(cache=TTLCache(maxsize=128, ttl=cacheTTL))
def get_dnsbl_domain(domain):
    logger.info(f"Checking domain {domain}")
    domain_checker = pydnsbl.DNSBLDomainChecker()
    res = domain_checker.check(domain)
    return dnsbl_result_to_dict(res)


app = FastAPI(title="pydnsbl-api")


@app.get("/")
def read_root():
    res = "Hello, world"
    return HTMLResponse(content=res, status_code=200)


@app.get("/api/v1/domain/{domain}")
def read_item(domain: str):
    if domain not in cfg["domains"]:
        error = str(f"Domain not found in config: {domain}")
        content = {"pydnsbl-api": VERSION, "error": error, "result": {}}
        return JSONResponse(content=content, status_code=404)
    content = {"pydnsbl-api": VERSION, "error": "", "result": get_dnsbl_domain(domain)}
    return JSONResponse(content=content, status_code=200)


@app.get("/api/v1/status")
def read_item():
    domains = {domain: get_dnsbl_domain(domain) for domain in cfg["domains"]}
    blacklisted = False
    for domain, domain_res in domains.items():
        if domain_res["blacklisted"]:
            blacklisted = True
            break
    content = {
        "pydnsbl-api": VERSION,
        "blacklisted": blacklisted,
        "domains": domains,
    }
    return JSONResponse(content=content, status_code=200)
