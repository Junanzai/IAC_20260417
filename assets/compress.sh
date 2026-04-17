#!/bin/bash

set -e

if [ $# -eq 0 ]; then
    echo "Usage: $0 <folder> [folder2 ...]"
    exit 1
fi

for TARGET in "$@"; do
    if [ ! -d "$TARGET" ]; then
        echo "Error: '$TARGET' is not a directory"
        exit 1
    fi

    TARGET_ABS="$(cd "$TARGET" && pwd)"

    while IFS= read -r -d '' CHILD; do
        PARENT="$(dirname "$CHILD")"
        CHILD_NAME="$(basename "$CHILD")"
        OUTPUT="${PARENT}/${CHILD_NAME}.tar"

        echo "Compressing '$CHILD' -> '$OUTPUT' ..."
        tar -cf "$OUTPUT" -C "$PARENT" "$CHILD_NAME"
        echo "Created: $OUTPUT"
    done < <(find "$TARGET_ABS" -mindepth 3 -maxdepth 3 -type d -print0)
done

echo "Done."
