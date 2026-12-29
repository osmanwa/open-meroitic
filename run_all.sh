#!/bin/sh
# Rebuild every result. About three minutes. Needs the environment in requirements.txt; steps marked * also need the local vendor/ downloads.
set -e
cd "$(dirname "$0")"; P=".venv/bin/python -W ignore"
$P -m src.preprocessing.audit &                      # accuracy of the machine readings
for m in inference.names_gender inference.benediction inference.categories inference.slots inference.chronology linguistics.morphology linguistics.sandhi linguistics.structure linguistics.k_loss comparative.power; do $P -m src.$m >/dev/null & done   # * chronology, comparative
wait
$P -m src.comparative.relatives >/dev/null           # *
$P -m src.validation.extras >/dev/null
$P -m src.validation.registry
$P -m src.validation.documents
$P -m src.translation.layers
$P -m src.validation.exports
$P dashboard/build.py
$P site/build.py                                 # the public site, into site/dist
$P -m pytest -q tests
