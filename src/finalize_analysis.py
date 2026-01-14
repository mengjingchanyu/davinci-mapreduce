import ast
import sys

def analyze_results():
    print(">>> Loading data from local files...")
    
    # --- Part 1: Top 2% Letter Frequency ---
    letter_counts = []
    try:
        with open('local_stats.txt', 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith("Letter_"):
                    key, count = line.strip().split('\t')
                    char = key.replace("Letter_", "")
                    letter_counts.append((char, int(count)))
    except FileNotFoundError:
        print("Error: local_stats.txt not found.")

    if letter_counts:
        # Sort by frequency descending
        letter_counts.sort(key=lambda x: x[1], reverse=True)
        
        # Calculate Top 2% threshold
        # Since alphabet is small (26), 2% is less than 1. 
        # We will show at least the top 3 for meaningful output.
        top_n = max(3, int(len(letter_counts) * 0.02))
        
        print(f"\n[Top 2% Most Used Letters (Words 4 < L < 10)]")
        for char, count in letter_counts[:top_n]:
            print(f"  Letter: {char} | Count: {count}")
    
    # --- Part 2: Interactive Query ---
    next_word_map = {}
    sentence_map = {}
    
    try:
        with open('local_index.txt', 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    key, val_str = line.strip().split('\t', 1)
                    val_data = ast.literal_eval(val_str)
                    
                    if key.startswith("NEXT_WORD:"):
                        real_word = key.split(":")[1]
                        next_word_map[real_word] = val_data
                    elif key.startswith("SENTENCE_WITH:"):
                        real_word = key.split(":")[1]
                        sentence_map[real_word] = val_data
                except: continue
    except FileNotFoundError:
        print("Error: local_index.txt not found.")
        return

    print("\n" + "="*40)
    print(" Interactive Query Mode")
    print("="*40)
    
    while True:
        try:
            q = input("\nEnter a word to query (or 'q' to quit): ").strip().lower()
        except EOFError:
            break
            
        if q == 'q': break
        
        # 1. Expected following word
        print(f"\n--- Expected following word for '{q}' ---")
        if q in next_word_map:
            # List contains tuples like ('word', count)
            for word, count in next_word_map[q]:
                print(f"  -> {word} (Freq: {count})")
        else:
            print("  (No data available)")
            
        # 2. Sentences including the word
        print(f"\n--- Sentences including '{q}' ---")
        if q in sentence_map:
            for i, s in enumerate(sentence_map[q]):
                print(f"  {i+1}. {s}")
        else:
            print("  (No data available)")

if __name__ == "__main__":
    analyze_results()