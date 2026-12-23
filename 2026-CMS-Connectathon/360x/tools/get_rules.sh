#!/usr/bin/env bash
# Fetches HL7's published C-CDA R2.1 schematron and CDA schema, at fixed versions, into the folder given.
# They are not copied into this repository.
set -euo pipefail
target="${1:?usage: get_rules.sh FOLDER}"
ccda=6d3ed96160b45a111895da4df5510c7fad9de01f
core=e922fc35586fd2629f0c8a021080bca9ab424e18
raw=https://raw.githubusercontent.com/HL7
mkdir -p "$target"
get() { curl -fsSL --retry 4 -o "$2" "$1"; }
get "$raw/CDA-ccda-2.1/$ccda/validation/voc.xml" "$target/voc.xml"
get "$raw/CDA-ccda-2.1/$ccda/validation/Consolidated%20CDA%20Templates%20for%20Clinical%20Notes%20(US%20Realm)%20DSTU%20R2.1.sch" "$target/ccda.sch"
rm -rf "$target/core"
git -c advice.detachedHead=false clone -q --filter=blob:none --no-checkout https://github.com/HL7/CDA-core-2.0 "$target/core"
git -C "$target/core" sparse-checkout set schema
git -C "$target/core" checkout -q "$core"
rm -rf "$target/schema" && mv "$target/core/schema" "$target/schema" && rm -rf "$target/core"
