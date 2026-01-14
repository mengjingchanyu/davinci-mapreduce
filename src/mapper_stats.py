#!/usr/bin/env python3
import sys
import re

# Regular expression to extract words (ignores punctuation)
WORD_RE = re.compile(r"[\w']+")

def main():
    for line in sys.stdin:
        # Pre-processing: convert to lower case
        words = WORD_RE.findall(line.lower())
        
        # 1. Word Length Count & Letter Frequency
        for word in words:
            # Emit word length
            print(f"Length_{len(word)}\t1")
            
            # Letter Frequency logic: only for words longer than 4 and shorter than 10
            if 4 < len(word) < 10:
                for char in word:
                    # Ensure we only count alphabetic characters
                    if char.isalpha():
                        print(f"Letter_{char}\t1")

        # 2. N-grams (Compositions of 2, 3, 4, 5 words)
        # Loop n from 2 to 5
        for n in range(2, 6):
            if len(words) >= n:
                # Sliding window
                for i in range(len(words) - n + 1):
                    ngram = " ".join(words[i:i+n])
                    print(f"{n}-gram: {ngram}\t1")

if __name__ == "__main__":
    main()