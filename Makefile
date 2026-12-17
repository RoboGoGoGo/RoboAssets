.DEFAULT_GOAL := help

PORT ?= 3019
NPM := npm --prefix studio

.PHONY: help setup run dev build preview check test browser-test

help:
	@printf '%s\n' \
	  'make run [PORT=3019]      Start RoboAssets Studio locally (Ctrl+C to stop)' \
	  'make setup                Install the locked Studio dependencies' \
	  'make build                Export the static site to studio/out/' \
	  'make preview [PORT=3019]  Build and serve the static site locally' \
	  'make test                 Test the Studio catalog and geometry' \
	  'make check                Check formatting, types, catalog and geometry' \
	  'make browser-test         Build and run Chromium integration tests'

setup: studio/node_modules/.package-lock.json

studio/node_modules/.package-lock.json: studio/package.json studio/package-lock.json
	$(NPM) ci --no-audit --no-fund

run dev: setup
	@node studio/scripts/running.mjs "$(PORT)" || PORT="$(PORT)" $(NPM) run dev

build: setup
	$(NPM) run build

preview: build
	PORT="$(PORT)" $(NPM) start

test: setup
	$(NPM) test

check: setup
	$(NPM) run format:check
	$(NPM) run typecheck
	$(NPM) test

browser-test: build
	$(NPM) run test:browser
