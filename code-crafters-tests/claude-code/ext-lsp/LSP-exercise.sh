#!/bin/bash
# Creates local fixtures for the Claude Code challenge  - LSP exercise.
# Usage: ./LSP-exercise.sh 
set -e

# set -a; source ../.env; set +a

# --- Stage: Add the LSP tool (in current directory) ---
# Uses the official invoice project (checkout.py, pricing.py, discounts.py, preview.py)
# from the CodeCrafters repo, cached under /tmp so it is cloned only once.

REPO="https://github.com/codecrafters-io/build-your-own-claude-code.git"
CACHE="/tmp/cc-lsp-repo"
SRC="extension_designs/lsp_exercise"

STG_DIR="lsp_exercise"
echo "STG_DIR: $STG_DIR"


if [ ! -d "$CACHE/$SRC" ]; then
    rm -rf "$CACHE"
    git clone --depth 1 --filter=blob:none --sparse "$REPO" "$CACHE" >/dev/null 2>&1
    git -C "$CACHE" sparse-checkout set "$SRC" >/dev/null 2>&1
fi

mkdir -p "$STG_DIR"
cp -r "$CACHE/$SRC/." "$STG_DIR/"

echo "Copied invoice project into $STG_DIR:"
ls "$STG_DIR"

