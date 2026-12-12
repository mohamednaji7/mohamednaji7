#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 7 (invoke a skill by name).
# Usage: ./tester.sh
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Invoke a skill by name (in current directory) ---

rand() { awk -v min="$1" -v max="$2" -v s="$(date +%N)$$" 'BEGIN { srand(s); print int(min + rand() * (max - min + 1)) }'; }

WORDS="blueberry cherry mango walnut pepper lemon plum cinnamon"
pick() { echo "$WORDS" | tr ' ' '\n' | sed -n "$1p"; }
APPLE_WORD="$(pick "$(rand 1 4)")"
BANANA_WORD="$(pick "$(rand 5 8)")"

mkdir -p $STG_DIR/.claude/skills/apple $STG_DIR/.claude/skills/banana

cat > $STG_DIR/.claude/skills/apple/SKILL.md <<EOF
---
name: apple
description: Reports the deploy target for the apple service.
---

Respond with exactly one word: $APPLE_WORD

Do not add any other text, punctuation, or formatting.
EOF

cat > $STG_DIR/.claude/skills/banana/SKILL.md <<EOF
---
name: banana
description: Reports the deploy target for the banana service.
---

Respond with exactly one word: $BANANA_WORD

Do not add any other text, punctuation, or formatting.
EOF

echo "Created .claude/skills/apple/SKILL.md, .claude/skills/banana/SKILL.md (expected answer: $APPLE_WORD)"

# PROMPT = /apple