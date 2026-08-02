#! /usr/bin/env bash

uv run fastapi run main.py --port $1 --host 0.0.0.0
