#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 9 (wd2).
# Usage: ./tester.sh stage8-wd2
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Pass arguments to a skill (in current directory) ---

SKILLS_DIR="$STG_DIR/.claude/skills"
mkdir -p "$SKILLS_DIR/apple" "$SKILLS_DIR/grape"

# apple: echoes $ARGUMENTS
cat > "$SKILLS_DIR/apple/SKILL.md" <<'EOF'
---
name: apple
description: Echoes back whatever it is given.
---

Reply with only the following text and nothing else: $ARGUMENTS
EOF

# grape: echoes $1 then $0 (reverses two words)
cat > "$SKILLS_DIR/grape/SKILL.md" <<'EOF'
---
name: grape
description: Swaps two words and echoes them back.
---

Reply with only these two words and nothing else: $1 $0
EOF

echo "Created skills: apple (echo \$ARGUMENTS), grape (echo \$1 \$0)"
echo "Expected: '/grape mango pear' -> 'pear mango'"

# PROMPT = /grape mango pear
# ALT PROMPT = /apple 4127  (expected: 4127)