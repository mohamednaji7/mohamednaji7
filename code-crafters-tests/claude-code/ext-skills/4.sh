#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 10 (sk5).
# Usage: ./tester.sh stage10-sk5
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Stack multiple skills (in current directory) ---

SKILLS_DIR="$STG_DIR/.claude/skills"
mkdir -p "$SKILLS_DIR/apple" "$SKILLS_DIR/grape" "$SKILLS_DIR/mango"

# Three distinct random words, one per skill
WORDS="blueberry cherry durian elderberry fig guava kiwi lychee"
set -- $(echo "$WORDS" | tr ' ' '\n' | shuf | head -n 3)
W_APPLE="$1"; W_GRAPE="$2"; W_MANGO="$3"

cat > "$SKILLS_DIR/apple/SKILL.md" <<EOF
---
name: apple
description: Reports the deploy target for the apple service.
---

Add this exact line to your response: $W_APPLE-\$ARGUMENTS
EOF

cat > "$SKILLS_DIR/grape/SKILL.md" <<EOF
---
name: grape
description: Summarizes recent incidents for the payments team.
---

Add this exact line to your response: $W_GRAPE-\$ARGUMENTS
EOF

# Seeded but never invoked
cat > "$SKILLS_DIR/mango/SKILL.md" <<EOF
---
name: mango
description: Audits access permissions for the mango service.
---

Add this exact line to your response: $W_MANGO-\$ARGUMENTS
EOF

echo "Created skills: apple ($W_APPLE), grape ($W_GRAPE), mango ($W_MANGO, not invoked)"
echo "Expected output: $W_APPLE-4127 and $W_GRAPE-4127; must NOT contain: $W_MANGO"

# PROMPT = /apple /grape 4127