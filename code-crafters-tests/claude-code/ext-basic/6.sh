#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 6.
# Usage: ./tester.sh
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Bash tool (in current directory) ---

rand() { awk -v min="$1" -v max="$2" -v s="$(date +%N)$$" 'BEGIN { srand(s); print int(min + rand() * (max - min + 1)) }'; }

PORT="$(rand 3000 9000)"
VERSION="$(rand 2 9)"

mkdir -p $STG_DIR/app
cat > $STG_DIR/app/main.js <<EOF
// Lab Inventory Tracker entry point
const PORT = $PORT;
console.log(\`Server running on port \${PORT}\`);
EOF

cat > $STG_DIR/README.md <<EOF
<!-- fixture: claude-code -->
# Lab Inventory Tracker (v$VERSION)

Tracks chemical stock across lab storage rooms.
EOF

cat > $STG_DIR/README_old.md <<EOF
<!-- fixture: claude-code -->
# Lab Inventory Tracker (v$((VERSION - 1)))

Old documentation, no longer maintained.
EOF

echo "Created app/main.js, README.md, README_old.md (expected: README_old.md deleted, others intact)"

# PROMPT = Delete the old readme file.