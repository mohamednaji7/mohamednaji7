#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 4.
# Usage: ./tester.sh
set -e

set -a; source .env; set +a

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"


EXT="$1"
STAGE="$2"

SCRPT=$SCRIPT_DIR/ext-$EXT/$STAGE.sh
STAGE_DIR=ext-$EXT/$STAGE

PROMPT=$(cat $SCRPT | grep '^# PROMPT =' | cut -d '=' -f2- | sed 's/^ //')
if [ -z "$PROMPT" ] || [ -z "$STAGE" ]; then
    echo "Usage: $0 -p \"<extension>\" <stage>" >&2
    exit 1
fi

echo "EXT: $EXT"
echo "STAGE: $STAGE"
echo "STAGE_DIR: $STAGE_DIR"
echo "SCRIPT_DIR: $SCRIPT_DIR"
echo "SCRPT: $SCRPT"
echo "CHLNGE_DIR: $CHLNGE_DIR"
echo "PROMPT: $PROMPT"

echo ======================================================================
echo "Prepare test space..."

mkdir -p $STAGE_DIR
rm -rf $STAGE_DIR/*

cd ext-$EXT
chmod +x $SCRPT
$SCRPT

if [ $EXT = 'lsp' ]; then
    ./LSP-setup.sh
    ./LSP-exercise.sh
    cd lsp_transport
    go build -o /tmp/lsp-transport
    cd ../lsp_exercise
    LSP_EXT=true
else
    cd $SCRIPT_DIR/$STAGE_DIR
fi


echo ======================================================================
echo "Running tests..."

pwd
find .

if [ $EXT = 'lsp' ]; then
    /tmp/lsp-transport .lsp.json -- \
        "$CHLNGE_DIR/your_program.sh" -p "$PROMPT"
else
    cd $SCRIPT_DIR/$STAGE_DIR
    pwd
    find .
    # $CHLNGE_DIR/your_program.sh -p "Use README.md to determine the chemical expiry period in months. Number only."
    $CHLNGE_DIR/your_program.sh -p "$PROMPT"
fi

echo ======================================================================
# echo "cleaning..."
# cd $SCRIPT_DIR
# rm -rf $STAGE_DIR/

