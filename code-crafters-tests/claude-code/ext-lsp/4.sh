#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage bn2
# Usage: ./tester.sh lsp 4
set -e

set -a; source ../.env; set +a


# --- Stage: Synchronize Write edits with the language server ---
# Uses the official invoice project (checkout.py, pricing.py, discounts.py, preview.py)
# from the CodeCrafters repo, cached under /tmp so it is cloned only once.


echo "Expected: definition targets pricing.py -> discounts.py -> pricing.py; checkout.py sent with a higher version on each Write; checkout.py ends with the pricing import; exit code 0"

# PROMPT = Use LSP goToDefinition on checkout.py at line 5, character 12. Use Write to change its import from pricing to discounts, preserving the invoice_total alias. Repeat definition lookup at the same position and report the new target. Restore the pricing import using Write and repeat the definition lookup.

# Second case (Write before any lookup, so it must send didOpen with version 1).
# To run it, swap "ALT_PROMPT" and "PROMPT" between the two lines.
# ALT_PROMPT = Before any LSP lookup, use Write to change the import in checkout.py from pricing to discounts, preserving the invoice_total alias. Then use LSP goToDefinition on checkout.py at line 5, character 12 and report the target. Restore the pricing import using Write and repeat the definition lookup.