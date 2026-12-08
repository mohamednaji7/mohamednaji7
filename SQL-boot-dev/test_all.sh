#!/bin/bash
# Usage: ./test_all.sh [-v] [chapter ...]
#   no args  -> chapters 1..11
#   -v       -> show diff for failed exercises

COURSE="./fcc-learn-sql-assets/course"

VERBOSE=0
[ "$1" = "-v" ] && { VERBOSE=1; shift; }
CHAPTERS=("$@")
[ ${#CHAPTERS[@]} -eq 0 ] && CHAPTERS=($(seq 1 11))

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# run <db> <setup.sql> <query.sql> <out.txt>
run() {
    rm -f "$1"
    [ -f "$2" ] && sqlite3 "$1" < "$2" > /dev/null 2>&1
    sqlite3 -cmd ".headers on" -cmd ".mode column" "$1" < "$3" > "$4" 2>&1
}

total=0
passed=0

for ch in "${CHAPTERS[@]}"; do
    c_total=0
    c_pass=0
    details=""

    for ex in "$COURSE"/$ch-*/exercises/*/; do
        ex=${ex%/}
        [ -f "$ex/code.sql" ] && [ -f "$ex/complete.sql" ] || continue

        run "$TMP/user.db" "$ex/up.sql" "$ex/code.sql"     "$TMP/out.txt"
        run "$TMP/exp.db"  "$ex/up.sql" "$ex/complete.sql" "$TMP/exp.txt"

        c_total=$((c_total + 1))
        if cmp -s "$TMP/out.txt" "$TMP/exp.txt"; then
            c_pass=$((c_pass + 1))
        else
            details+="     ✗ $(basename "$ex")"$'\n'
            if [ $VERBOSE -eq 1 ]; then
                details+="$(diff "$TMP/out.txt" "$TMP/exp.txt" | sed 's/^/         /')"$'\n'
            fi
        fi
    done

    if [ $c_total -eq 0 ]; then
        printf "CH %-3s –  no exercises\n" "$ch"
        continue
    fi

    if [ $c_pass -eq $c_total ]; then
        printf "CH %-3s ✅ %d/%d\n" "$ch" "$c_pass" "$c_total"
    else
        printf "CH %-3s ❌ %d/%d\n" "$ch" "$c_pass" "$c_total"
        printf "%s" "$details"
    fi

    total=$((total + c_total))
    passed=$((passed + c_pass))
done

echo "────────────────"
printf "Total  %d/%d passed\n" "$passed" "$total"
