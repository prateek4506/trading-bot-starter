.PHONY: init install check download backtest trade start stop status logs shell docker-check docker-trade docker-shell

PYTHON ?= /opt/homebrew/bin/python3.12
VENV := .venv
FREQTRADE := $(VENV)/bin/freqtrade
SCREEN_NAME := trading-bot-starter

init:
	cp -n .env.example .env || true
	mkdir -p user_data/data user_data/logs user_data/backtest_results

install: init
	$(PYTHON) -m venv $(VENV)
	. $(VENV)/bin/activate && python -m pip install --upgrade pip wheel setuptools
	. $(VENV)/bin/activate && python -m pip install freqtrade

check:
	$(FREQTRADE) show-config --config user_data/config.paper.json
	$(FREQTRADE) list-strategies --userdir user_data

download:
	./scripts/download-data.sh

backtest:
	./scripts/backtest.sh

trade:
	$(FREQTRADE) trade --config user_data/config.paper.json --strategy SafeTrendLongShort

start:
	mkdir -p user_data/logs
	screen -S $(SCREEN_NAME) -X quit >/dev/null 2>&1 || true
	screen -dmS $(SCREEN_NAME) bash -lc 'cd "$(CURDIR)" && . $(VENV)/bin/activate && freqtrade trade --config user_data/config.paper.json --strategy SafeTrendLongShort >> user_data/logs/freqtrade.log 2>&1'
	sleep 3
	$(MAKE) status

status:
	@if screen -ls | grep -q "[.]$(SCREEN_NAME)[[:space:]]"; then \
		echo "screen: running ($(SCREEN_NAME))"; \
	else \
		echo "screen: stopped"; \
	fi
	@lsof -nP -iTCP:8080 -sTCP:LISTEN || true

logs:
	tail -f user_data/logs/freqtrade.log

stop:
	@if screen -ls | grep -q "[.]$(SCREEN_NAME)[[:space:]]"; then \
		screen -S $(SCREEN_NAME) -X quit; \
		echo "stopped screen: $(SCREEN_NAME)"; \
	else \
		echo "not running"; \
	fi

shell:
	. $(VENV)/bin/activate && bash

docker-check:
	docker compose run --rm freqtrade show-config --config /freqtrade/user_data/config.paper.json

docker-trade:
	docker compose up

docker-shell:
	docker compose run --rm freqtrade bash
