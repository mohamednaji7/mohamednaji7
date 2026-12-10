#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 4.
# Usage: ./tester.sh
set -e

set -a; source .env; set +a

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

STAGE="$1"

PROMPT=$(cat ./$STAGE.sh | grep '^# PROMPT =' | cut -d '=' -f2- | sed 's/^ //')
if [ -z "$PROMPT" ] || [ -z "$STAGE" ]; then
    echo "Usage: $0 -p \"<prompt>\" <stage>" >&2
    exit 1
fi

echo "STAGE: $STAGE"
echo "SCRIPT_DIR: $SCRIPT_DIR"
echo "CHLNGE_DIR: $CHLNGE_DIR"
echo "PROMPT: $PROMPT"

echo ======================================================================
echo "Prepare test space..."

mkdir -p $STAGE
rm -rf $STAGE/*

chmod +x ./$STAGE.sh
./$STAGE.sh

echo ======================================================================
echo "Running tests..."
cd $STAGE
pwd
find .
# $CHLNGE_DIR/your_program.sh -p "Use README.md to determine the chemical expiry period in months. Number only."
$CHLNGE_DIR/your_program.sh -p "$PROMPT"

# echo 
# echo "cleaning..."
# cd $SCRIPT_DIR
# rm -rf $STAGE/

