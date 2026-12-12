#!/bin/bash
# Creates local fixtures for the Claude Code LSP extension.
# Usage: ./LSP-setup.sh 
set -e

# Uses the official LSP transport 
# from the CodeCrafters repo, cached under /tmp so it is cloned only once.

REPO="https://github.com/codecrafters-io/build-your-own-claude-code.git"
CACHE="/tmp/cc-lsp-repo"
SRC="extension_helpers/lsp_transport"

STG_DIR="lsp_transport"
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

