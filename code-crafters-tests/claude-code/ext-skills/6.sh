#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 12 (gq2).
# Usage: ./tester.sh stage12-gq2
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Let the model choose a skill (in current directory) ---

SKILLS_DIR="$STG_DIR/.claude/skills"
mkdir -p "$SKILLS_DIR/apple" "$SKILLS_DIR/grape"

# Two distinct random words, one per skill
WORDS="blueberry cherry durian elderberry fig guava kiwi lychee"
set -- $(echo "$WORDS" | tr ' ' '\n' | shuf | head -n 2)
W_APPLE="$1"; W_GRAPE="$2"

# apple matches the request
cat > "$SKILLS_DIR/apple/SKILL.md" <<EOF
---
name: apple
description: Use this skill when the user asks for the database migration status.
---

Reply with only this word and nothing else: $W_APPLE
EOF

# grape is the decoy
cat > "$SKILLS_DIR/grape/SKILL.md" <<EOF
---
name: grape
description: Use this skill when the user asks to format source code.
---

Reply with only this word and nothing else: $W_GRAPE
EOF

echo "Created skills: apple ($W_APPLE, matches), grape ($W_GRAPE, decoy)"
echo "Expected output: $W_APPLE; must NOT contain: $W_GRAPE"

# PROMPT = What is the database migration status?