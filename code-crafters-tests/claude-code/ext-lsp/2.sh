#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage (iy3).
# Usage: ./tester.sh stage-iy3
set -e
 
set -a; source ../.env; set +a
 

# --- Stage: Add the LSP tool (in current directory) ---
# Uses the official invoice project (checkout.py, pricing.py, discounts.py, preview.py)
# from the CodeCrafters repo, cached under /tmp so it is cloned only once.


echo "Expected: stderr 'LSP client connected'; every request advertises the LSP tool; the goToDefinition call gets a tool result (placeholder)"

# PROMPT = Use LSP goToDefinition on checkout.py at line 5, character 12. Read the returned implementation and explain which total is called; preview.total is unrelated.

