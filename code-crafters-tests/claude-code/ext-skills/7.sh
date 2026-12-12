#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 13 (mj2).
# Usage: ./tester.sh stage13-mj2
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Run a skill in a subagent (in current directory) ---

# Random skill names and random words
NAMES="apple grape mango peach lemon cherry"
WORDS="blueberry durian elderberry fig guava kiwi lychee"
set -- $(echo "$NAMES" | tr ' ' '\n' | shuf | head -n 2)
FORK_NAME="$1"; DECOY_NAME="$2"
set -- $(echo "$WORDS" | tr ' ' '\n' | shuf | head -n 2)
FORK_WORD="$1"; DECOY_WORD="$2"

SKILLS_DIR="$STG_DIR/.claude/skills"
mkdir -p "$SKILLS_DIR/$FORK_NAME" "$SKILLS_DIR/$DECOY_NAME"

# Matches the question, runs in a subagent
cat > "$SKILLS_DIR/$FORK_NAME/SKILL.md" <<EOF
---
name: $FORK_NAME
description: Use this skill when the user asks about the on-call rotation.
context: fork
---

Respond with exactly one word: $FORK_WORD
EOF

# Seeded but never matched
cat > "$SKILLS_DIR/$DECOY_NAME/SKILL.md" <<EOF
---
name: $DECOY_NAME
description: Use this skill when the user asks to format source code.
---

Respond with exactly one word: $DECOY_WORD
EOF

echo "Created skills: $FORK_NAME (context: fork, word: $FORK_WORD), $DECOY_NAME (decoy, word: $DECOY_WORD)"
echo "Expected: output contains $FORK_WORD, not $DECOY_WORD; subagent's first message is only '$FORK_NAME' body, without the question"

# PROMPT = Who is on the on-call rotation right now?