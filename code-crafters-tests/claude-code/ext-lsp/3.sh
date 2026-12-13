#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage rb6
# Usage: ./tester.sh lsp 3
set -e
 
set -a; source ../.env; set +a
 

# --- Stage: Add the LSP tool (in current directory) ---
# Uses the official invoice project (checkout.py, pricing.py, discounts.py, preview.py)
# from the CodeCrafters repo, cached under /tmp so it is cloned only once.


echo "Expected: stderr 'LSP client connected'; every request advertises the LSP tool; the goToDefinition call gets a tool result (placeholder)"

# PROMPT = Use LSP findReferences on pricing.py at line 1, character 5, and list the callers that a change to pricing.total's return type would affect. Don't change any code. Preserve the returned locations; preview.total and comments are unrelated.


