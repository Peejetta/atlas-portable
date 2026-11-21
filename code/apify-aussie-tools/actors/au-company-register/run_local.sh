#!/usr/bin/env bash
# Usage: ./run_local.sh examples/input-lookup.json [maxTotalChargeUsd]
# Runs the Actor locally with simulated pay-per-event pricing ($0.003 per company) and no Apify account.
set -euo pipefail
cd "$(dirname "$0")"
INPUT="${1:-examples/input-lookup.json}"
rm -rf storage && mkdir -p storage/key_value_stores/default
cp "$INPUT" storage/key_value_stores/default/INPUT.json
export APIFY_LOCAL_STORAGE_DIR=./storage
export ACTOR_TEST_PAY_PER_EVENT=true
export APIFY_ACTOR_PRICING_INFO='{"pricingModel":"PAY_PER_EVENT","pricingPerEvent":{"actorChargeEvents":{"company-record":{"eventTitle":"Company record","eventDescription":"One company returned","eventPriceUsd":0.003},"apify-default-dataset-item":{"eventTitle":"Dataset item (not charged by this Actor)","eventPriceUsd":0}}}}'
export APIFY_CHARGED_ACTOR_EVENT_COUNTS='{"company-record":0}'
export ACTOR_MAX_TOTAL_CHARGE_USD="${2:-5}"
python3 -m src
