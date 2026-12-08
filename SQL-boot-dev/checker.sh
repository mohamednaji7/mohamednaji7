#!/bin/sh
echo "CH: $1"
echo "lesson: $2"
echo ""

count=0

for TARGET in ./fcc-learn-sql-assets/course/$1-*/exercises/$2*; do
    if [ -f "$TARGET/code.sql" ]; then
        echo "Exercise $TARGET"
        echo "running test..."
        echo ""
        cp ./check.sh "$TARGET"
        chmod +x "$TARGET/check.sh"
        "$TARGET/check.sh"
        rm -f "$TARGET/check.sh"
        count=$((count +1))
    else
        echo "No code.sql found in $TARGET"
    fi
done
echo 
if [ "$count" -eq 0 ]; then
    echo "No matching exercise found"
else 
    echo "Ran $count exercise(s)"
fi