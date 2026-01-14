#!/usr/bin/env python3
import sys
from collections import Counter

current_key = None
value_list = []

def emit(key, values):
    # Process Next Word prediction
    if key.startswith("NEXT_WORD:"):
        counts = Counter(values)
        # Output the top 5 most frequent following words
        print(f"{key}\t{counts.most_common(5)}")
    
    # Process Sentence Search
    elif key.startswith("SENTENCE_WITH:"):
        # Remove duplicates and limit to 5 examples to save space
        unique_sentences = list(set(values))[:5] 
        print(f"{key}\t{unique_sentences}")

for line in sys.stdin:
    try:
        parts = line.strip().split('\t', 1)
        if len(parts) != 2: continue
        key, value = parts
    except ValueError:
        continue

    if current_key == key:
        value_list.append(value)
    else:
        if current_key:
            emit(current_key, value_list)
        current_key = key
        value_list = [value]

# Emit last key
if current_key:
    emit(current_key, value_list)