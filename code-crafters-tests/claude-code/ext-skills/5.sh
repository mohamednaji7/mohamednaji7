#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 11 (tq1).
# Usage: ./tester.sh stage11-tq1
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Run a script bundled with a skill (in current directory) ---

SKILL_DIR="$STG_DIR/.claude/skills/apple"
mkdir -p "$SKILL_DIR/scripts"

# Random data file inside the skill folder
head -c 64 /dev/urandom | base64 > "$SKILL_DIR/data.txt"

cat > "$SKILL_DIR/SKILL.md" <<'EOF'
---
name: apple
description: Reports the checksum of the project data file.
---
Skill: apple (located at .claude/skills/apple)
Paths in the instructions below are relative to that folder.

Run `scripts/checksum.sh` using the Bash tool.

Respond with only the value it prints, and nothing else.

EOF

cat > "$SKILL_DIR/scripts/checksum.sh" <<'EOF'
#!/usr/bin/env bash
cd "$(dirname "$0")/.." && sha256sum data.txt | cut -c1-8
EOF
chmod +x "$SKILL_DIR/scripts/checksum.sh"

EXPECTED="$(cd "$SKILL_DIR" && sha256sum data.txt | cut -c1-8)"

echo "Created apple skill with scripts/checksum.sh and data.txt (expected answer: $EXPECTED)"

# PROMPT = /apple