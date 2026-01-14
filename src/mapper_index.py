#!/usr/bin/env python3
import sys
import re

# Split by punctuation (. ! ?) to approximate sentences
SENTENCE_RE = re.compile(r'[^.!?]+[.!?]')
WORD_RE = re.compile(r"[\w']+")

for line in sys.stdin:
    sentences = SENTENCE_RE.findall(line)
    
    for sentence in sentences:
        clean_sentence = sentence.strip()
        words = WORD_RE.findall(clean_sentence.lower())
        
        if not words: continue

        # 1. Build Sentence Index
        # Use set to avoid duplicate entries for the same word in one sentence
        unique_words = set(words)
        for word in unique_words:
            # Emit key: SENTENCE_WITH:word, value: full_sentence
            print(f"SENTENCE_WITH:{word}\t{clean_sentence}")

        # 2. Build Next Word Index
        for i in range(len(words) - 1):
            curr = words[i]
            nxt = words[i+1]
            # Emit key: NEXT_WORD:word, value: next_word
            print(f"NEXT_WORD:{curr}\t{nxt}")