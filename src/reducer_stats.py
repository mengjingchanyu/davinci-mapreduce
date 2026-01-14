#!/usr/bin/env python3
import sys

current_key = None
current_count = 0

for line in sys.stdin:
    try:
        # Parse input from mapper
        key, count = line.strip().split('\t', 1)
        count = int(count)
    except ValueError:
        continue

    if current_key == key:
        current_count += count
    else:
        if current_key:
            # Output result
            print(f"{current_key}\t{current_count}")
        current_key = key
        current_count = count

# Output the last key
if current_key:
    print(f"{current_key}\t{current_count}")