.DEFAULT_GOAL := help

PORT ?= 3019
NPM := npm --prefix studio

.PHONY: help setup run foreground stop dev build preview check test browser-test

help:
	@printf '%s\n' \
	  'make run [PORT=3019]      Start or reuse Studio in the background' \
	  'make run REMOTE=host     Forward Studio to this computer through SSH' \
	  'make stop [PORT=3019]     Stop the managed background server' \
	  'make foreground           Serve in this terminal (Ctrl+C to stop)' \
	  'make setup                Install the locked Studio dependencies' \
	  'make build                Export the static site to studio/out/' \
	  'make preview [PORT=3019]  Build and serve the static site locally' \
	  'make test                 Test the Studio catalog and geometry' \
	  'make check                Check formatting, types, catalog and geometry' \
	  'make browser-test         Build and run Chromium integration tests'

setup: studio/node_modules/.package-lock.json

studio/node_modules/.package-lock.json: studio/package-lock.json
	$(NPM) ci --no-audit --no-fund

ifneq ($(strip $(REMOTE)),)
run:
	@echo "Open http://127.0.0.1:$(PORT)/ after SSH connects. Keep this terminal open."
	@ssh -o ExitOnForwardFailure=yes -N -L "127.0.0.1:$(PORT):127.0.0.1:$(PORT)" -- "$(REMOTE)"
else
run: setup
	@node studio/scripts/running.mjs "$(PORT)"
endif

stop:
	@node studio/scripts/running.mjs "$(PORT)" --stop

foreground dev: setup
	@PORT="$(PORT)" $(NPM) --silent run dev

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
