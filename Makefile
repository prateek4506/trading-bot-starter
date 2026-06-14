.PHONY: init check download backtest trade logs stop shell

init:
	cp -n .env.example .env || true
	mkdir -p user_data/data user_data/logs user_data/backtest_results

check:
	docker compose run --rm freqtrade show-config --config /freqtrade/user_data/config.paper.json --strategy SafeTrendLongShort

download:
	./scripts/download-data.sh

backtest:
	./scripts/backtest.sh

trade:
	docker compose up

logs:
	docker compose logs -f freqtrade

stop:
	docker compose down

shell:
	docker compose run --rm freqtrade bash
