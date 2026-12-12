#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 7 (vh1).
# Usage: ./tester.sh stage7-vh1
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Advertise skills to the LLM (in current directory) ---

rand() { awk -v min="$1" -v max="$2" -v s="$(date +%N)$$" 'BEGIN { srand(s); print int(min + rand() * (max - min + 1)) }'; }

SKILLS_DIR="$STG_DIR/.claude/skills"
mkdir -p "$SKILLS_DIR"

mkskill() {
    mkdir -p "$SKILLS_DIR/$1"
    cat > "$SKILLS_DIR/$1/SKILL.md" <<EOF
---
name: $1
description: $2
---

# $1

$3
EOF
}

# The target skill is always present, the prompt asks about it
mkskill apple "Deploys the apple service to production." "Run the deploy script and report the version that was deployed."

# Random number of distractor skills (1-5), random subset of the pool
OTHERS="grape banana cherry mango peach lemon"
N="$(rand 1 5)"
PICKED="$(echo "$OTHERS" | tr ' ' '\n' | shuf | head -n "$N")"

for S in $PICKED; do
    case "$S" in
        grape)  mkskill grape  "Runs the grape test suite and reports failures." "Run the tests and list every failing case." ;;
        banana) mkskill banana "Generates the weekly banana sales report as a CSV file." "Query the sales table and write the report." ;;
        cherry) mkskill cherry "Rotates the cherry database credentials and updates the vault." "Create new credentials and revoke the old ones." ;;
        mango)  mkskill mango  "Formats and lints the mango codebase before a commit." "Run the formatter, then the linter." ;;
        peach)  mkskill peach  "Backs up the peach storage buckets to cold storage." "Snapshot each bucket and verify the archive." ;;
        lemon)  mkskill lemon  "Cleans up stale lemon feature branches from the repository." "List merged branches older than 30 days and delete them." ;;
    esac
done

echo "Created $((N + 1)) skills in $SKILLS_DIR: apple $(echo $PICKED | tr '\n' ' ') (expected answer: apple)"

# PROMPT = Which skill would help me deploy the apple service? Respond with only the skill name.