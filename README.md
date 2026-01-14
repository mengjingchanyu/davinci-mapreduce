# Project: Text analysis

- count the frequency of compositions of 2 words, 3 words, 4 words, and 5 words

- the code to output the WordLengthCount

- the code to output the top 2% most used letters in words that are longer than 4 letters and shorter than 10 letters

- the code to list the expected following word, for a given word

- the code to list the sentences which includes, a given word

## summary

I have 3 computers (2 windows and 1 Linux), so I want to use it all to do the project even if it might be quite complex because of many unknown problems I'll meet. And actually I‘ve met so many problems within this simple multi-Hadoops running. Here I'll simply state what I did in the following.

This several days I installed a Linux system (dual system, Win11 + POP-OS) on one of my Windows computers. And for another computer I installed WSL first then turn to VirtualBox because some problems.

I installed Hadoop three times (POP-OS, WSL, and VirtualBox) and made them all successful running singularly. Then I spent a lot of time make them work together to run `bin/hadoop jar hadoop-examples-1.2.1.jar pi 20 2000000` without any problem. Last, I run the project code by using the 3 machines. Some photos and screenshots:

Successfully running with 3 computers,

![4fb054f17436626c814191d159d781fd](assets/4fb054f17436626c814191d159d781fd.jpg)

do a simple job,

![image-20260114013730935](assets/image-20260114013730935.png)

result,

![image-20260114013931838](assets/image-20260114013931838.png)

some information,

![image-20260114014039779](assets/image-20260114014039779.png)

![image-20260114014112298](assets/image-20260114014112298.png)

and its log in another file.

# All stuffs I did and problems encountered

### 1. Installation

#### Java

As you taught us, it's not difficult. Here is some commands I used if no missing,

`sudo apt update`; `java -version`, if no, then `sudo apt install openjdk-8-jdk`; To get its path, `readlink -f $(which java) | sed "s:bin/java::"`; `nano ~/.bashrc`, then add the following to the last of the file (`HADOOP_PREFIX` is the real Hadoop directory),

```bash
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64/jre/

export HADOOP_PREFIX=$HOME/hadoop-1.2.1
export PATH=$PATH:$HADOOP_PREFIX/bin
```

save, then `source ~/.bashrc`.

#### SSH

`sudo apt install openssh-server`,

```bash
sudo systemctl enable --now ssh
sudo systemctl status ssh
```

`ps aux | grep sshd`,

```bash
ssh-keygen -t rsa -P ""
```

```bash
cat $HOME/.ssh/id_rsa.pub >> $HOME/.ssh/authorized_keys
chmod 600 $HOME/.ssh/authorized_keys
```

`ssh localhost`, if no password needed, then `exit`.

#### Modify some files in `conf/`

In `conf/hadoop-env.sh`, find `\# export JAVA_HOME=...` and change to `export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64/jre/`.

In `conf/core-site.xml`, add

```xml
<property>
  <name>fs.default.name</name>
  <value>hdfs://localhost:9000</value>
</property>
```

In `conf/hdfs-site.xml`, add (this is the number of backups, it should be 2 or 3 but I forgot to modify it when I ran 3 machines)

```xml
<property>
  <name>dfs.replication</name>
  <value>1</value>
</property>
```

In `mapred-site.xml`, add

```xml
<property>
    <name>mapred.job.tracker</name>
    <value>localhost:9001</value>
</property>
```

and run `hadoop namenode -format` in the first time.

#### Run Hadoop

`start-all.sh`, `jps`, `stop-all.sh`, some commands that always used when start running Hadoop,

```bash
rm -r /tmp/hadoop-texas*
bin/hadoop namenode -format
```

Some commands might be used:

Disable Safe Mode

```
bin/hadoop dfsadmin -safemode leave
```

Kill Java

```
killall -9 java
```

Kill job

```bash
bin/hadoop job -list

bin/hadoop job -kill job_xxxxxxxx
```

Turn off the firewall

```bash
sudo ufw disable
```

#### Try wordcount with 10mb

Failed because after 100%map, 0%reduce (pending).

And this system is POP-OS but in Hadoop monitoring web page, it's `nc-ass-vip.sdv.fr`. This indicates that Hadoop is using a reverse DNS lookup to retrieve an incorrect domain name.

`sudo nano /etc/hosts`,

```
127.0.0.1   localhost pop-os nc-ass-vip.sdv.fr
```

`stop-all.sh`, `start-all.sh`, in `TP1-Resources` folder,

```bash
chmod +x newgenerator.sh

./newgenerator.sh loremIpsum 10
```

then in Hadoop folder,

```bash
bin/hadoop dfs -mkdir test1

bin/hadoop dfs -put /home/texas/hadoop/TP1-Resources/loremIpsum-10 test1
bin/hadoop jar hadoop-examples-1.2.1.jar wordcount test1 out1
```

succeed!

#### Install Hadoop and test successfully in other 2 system

Then I installed WSL in Win11, and successfully run Hadoop singularly. However, I met a lot of problems that I can't solve maybe because of the complex issues of inter-machine network communication.

In details, the default IP address for WSL (e.g., 172.30.x.x) is a virtual internal network IP address, visible only within the Windows machine. The Slave computer cannot directly connect to the Master computer's WSL via this IP address. Furthermore, the IP address changes every time WSL restarts. Maybe they are the problems that I can't make it.

So I turned to VirtualBox and installed another Hadoop inside its Linux (Ubuntu).

### 2. Multi-Machine

#### Make all machines the same user name

Maybe necessary. Failed if not.

#### Make Hadoop directory the same in all machines

Maybe necessary. Failed if not.

#### Modify `conf` files

For all machines, in `slaves`

```
slave1
slave2
```

at the very first, I also use `master` inside as a worker. But I met some problems that maybe the Memory Limitation in VirtualBox and can only successfully run very simple job. Then I delete `master` for just letting it as a Master and other 2 strong Linux machine as workers.

In `core-site.xml`,

```xml
<property>
    <name>fs.default.name</name>
    <value>hdfs://master:9000</value>
</property>
```

#### IP address in `/etc/hosts`

In all machines, `sudo nano /etc/hosts`,

```
192.168.1.10 master
192.168.1.11 slave1
192.168.1.12 slave2
```

according to real IP `ip addr`.

#### Perform passwordless login distribution

```bash
ssh-copy-id -i ~/.ssh/id_rsa.pub texas@slave1
ssh-copy-id -i ~/.ssh/id_rsa.pub texas@slave2
```

Passwordless login verification: in Master, `ssh texas@slave1`. If no password, `exit`. Same to Slave2.

#### Synchronize Configuration Files

```bash
scp -r ~/hadoop/hadoop-1.2.1/conf texas@slave1:~/hadoop/hadoop-1.2.1/
scp -r ~/hadoop/hadoop-1.2.1/conf texas@slave2:~/hadoop/hadoop-1.2.1/
```

#### One big problem I met: 100%map with 0%reduce, pending

All machines can finish test singularly, but pending when they work together lol. Like 100%map with 0%reduce.

Some of the following might be useful:

In `hadoop-env.sh`, add the following to the last row,

```xml
export HADOOP_OPTS="$HADOOP_OPTS -Djava.net.preferIPv4Stack=true -Dslave.host.name=$(hostname)"
```

In `mapred-site.xml`, notice it's `master` not `localhost`,

```xml
<property>
    <name>mapred.job.tracker</name>
    <value>master:9001</value>
</property>
```

#### Similar problem: 100%map with 16.66%reduce, pending

Then, tried

```bash
bin/hadoop jar hadoop-examples-1.2.1.jar pi 1 1
```

succeeded.

---

At this time, I also used Master as a worker. Now I remove Master from worker list, in `conf/slaves`

```xml
slave1
slave2
```

In `conf/mapred-site.xml`,

```xml
<configuration>
    <property>
        <name>mapred.job.tracker</name>
        <value>master:9001</value>
    </property>

    <property>
        <name>mapred.tasktracker.map.tasks.maximum</name>
        <value>8</value> </property>
    <property>
        <name>mapred.tasktracker.reduce.tasks.maximum</name>
        <value>4</value> </property>

    <property>
        <name>mapred.child.java.opts</name>
        <value>-Xmx1024m</value> </property>

    <property>
        <name>mapred.task.timeout</name>
        <value>600000</value> </property>
</configuration>
```

to unleash the potential of slaves.

---

Now restart Hadoop, only

```
20300 NameNode

20589 JobTracker

20685 Jps

20494 SecondaryNameNode
```

in Master. Succeed!

And in slaves,

```
164304 DataNode
164481 TaskTracker
176104 Jps
```

also succeed in this case!

---

Then tried,

```bash
bin/hadoop jar hadoop-examples-1.2.1.jar pi 20 2000000
```

But when 20%reduce, pending.

Try turning off the firewall,

```
sudo ufw disable
```

20% - 23% ... very slow and even remap from 100% -94% - 100% then reduce ... something like that. But not succeed.

---

Then, in `/etc/hosts`, modify similarly to the following,

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1
192.168.x.x     slave2
```

but add alias to each slave, like in slave1

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1 pop-os
192.168.x.x     slave2
```

and slave2

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1
192.168.x.x     slave2 xxxxxxxx
```

Notice: some others like 127.0.0.1 with other name (not localhost) should be deleted, and other stuff start from 127... or something like that. But don't modify something relevant to ip6 or else.

---

And finally in `conf/mapred-site.xml`,

```xml
<property>
    <name>mapred.task.tracker.http.address</name>
    <value>0.0.0.0:50060</value>
</property>
```

but **NO** the following,

```xml
<property>
    <name>mapred.task.tracker.report.address</name>
    <value>0.0.0.0:50060</value>
</property>
```

---

Then succeed with

```bash
bin/hadoop jar hadoop-examples-1.2.1.jar pi 20 2000000
```

as I showed at the beginning!

### 3. Final content of files

Note: There are 3 machines, one as master (in VirtualBox, Ubuntu, not a slave in the meanwhile) and the other 2 are slaves (POP-OS and Ubuntu).

In `slaves`,

```xml
#localhost

slave1
slave2
```

In `hdfs-site.xml `,

```xml
<configuration>
    <property>
        <name>dfs.replication</name>
        <value>1</value>
    </property>
</configuration>
```

In `core-site.xml`,

```xml
<configuration>
    <property>
        <name>fs.default.name</name>
        <value>hdfs://master:9000</value>
    </property>
</configuration>
```

In `hadoop-env.sh`,

Uncomment and change to

```xml
export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64/jre/
```

Add to the last row,

```xml
export HADOOP_OPTS="$HADOOP_OPTS -Djava.net.preferIPv4Stack=true -Dslave.host.n>
```

In `mapred-site.xml`,

```xml
<configuration>
    <property>
        <name>mapred.job.tracker</name>
        <value>master:9001</value>
    </property>

    <property>
        <name>mapred.tasktracker.map.tasks.maximum</name>
        <value>8</value>
    </property>
    
    <property>
        <name>mapred.tasktracker.reduce.tasks.maximum</name>
        <value>4</value>
    </property>

    <property>
        <name>mapred.child.java.opts</name>
        <value>-Xmx1024m</value>
    </property>
    
    <property>
        <name>mapred.tasktracker.reduce.tasks.maximum</name>
        <value>4</value>
    </property>

    <property>
        <name>mapred.child.java.opts</name>
        <value>-Xmx1024m</value>
    </property>

    <property>
        <name>mapred.task.timeout</name>
        <value>600000</value>
    </property>

    <property>
        <name>mapred.task.tracker.http.address</name>
        <value>0.0.0.0:50060</value>
    </property>
</configuration>
```

---

In `/etc/hosts`, modify similarly to the following,

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1
192.168.x.x     slave2
```

but add alias to each slave, like in slave1

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1 pop-os
192.168.x.x     slave2
```

and slave2

```xml
127.0.0.1       localhost

192.168.x.x     master
192.168.x.x     slave1
192.168.x.x     slave2 xxxxxxxx
```

Notice: some others like 127.0.0.1 with other name (not localhost) should be deleted, and other stuff start from 127... or something like that. But don't modify something relevant to ip6 or else.

# Project

#### Data file

Download from https://www.gutenberg.org/ebooks/5000 and choose `[Plain Text UTF-8](https://www.gutenberg.org/ebooks/5000.txt.utf-8)` to download. Then put it in `TP1-Resources` folder.

#### code file folder

```bash
mkdir -p /home/texas/hadoop/my_code
cd /home/texas/hadoop/my_code
```

#### Python Scripts

File 1: `mapper_stats.py`

**Description**: Handles Word Frequency, N-grams (2-5 words), Word Lengths, and Letter Frequency.

```python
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
```

---

File 2: `reducer_stats.py`

**Description**: Aggregates counts for stats.

```python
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
```

---

File 3: `mapper_index.py`

Description: Handles "Next Word" prediction and "Sentence Search".

```python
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
```

---

File 4: `reducer_index.py`

Description: Aggregates lists of sentences and calculates next word probabilities.

```python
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
```

---

File 5: `finalize_analysis.py`

Description: Local script to calculate the Top 2% and perform queries. Does not run on Hadoop.

```python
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
```

#### Execution Commands

**Step 0: Change the mode** of python files that needed to be executed

```bash
cd /home/texas/hadoop/hadoop-1.2.1
chmod +x /home/texas/hadoop/my_code/*.py
```

**Step 1: Start Hadoop**

```bash
bin/start-all.sh
```

**Step 2: Upload Data to HDFS** Input folder name: `project`

```bash
bin/hadoop fs -mkdir project

bin/hadoop fs -put ../TP1-Resources/davinci.txt project/
```

**Step 3: Run Job 1 (Stats)** Output folder: `out_stats`

```bash
bin/hadoop jar contrib/streaming/hadoop-streaming-1.2.1.jar \
-file /home/texas/hadoop/my_code/mapper_stats.py \
-file /home/texas/hadoop/my_code/reducer_stats.py \
-mapper "python3 mapper_stats.py" \
-reducer "python3 reducer_stats.py" \
-input project/davinci.txt \
-output out_stats
```

**Note:** For Hadoop 1.2.1, the streaming jar is located in `contrib/streaming`.

**Step 4: Run Job 2 (Index)** Output folder: `out_index`

```bash
bin/hadoop jar contrib/streaming/hadoop-streaming-1.2.1.jar \
-file /home/texas/hadoop/my_code/mapper_index.py \
-file /home/texas/hadoop/my_code/reducer_index.py \
-mapper "python3 mapper_index.py" \
-reducer "python3 reducer_index.py" \
-input project/davinci.txt \
-output out_index
```

**Step 5: Download Results to Local** to run the final script

```bash
bin/hadoop fs -get out_stats/part-00000 local_stats.txt
bin/hadoop fs -get out_index/part-00000 local_index.txt
```

**Step 6: Final Analysis** (not in Hadoop)

```python
conda activate hadoop # With package `mrjob` installed

cd /home/texas/hadoop/my_code

# Move output files into this directory
mv ../hadoop-1.2.1/local_stats.txt .
mv ../hadoop-1.2.1/local_index.txt .

python finalize_analysis.py
```

#### Results

```
>>> Loading data from local files...

[Top 2% Most Used Letters (Words 4 < L < 10)]
  Letter: e | Count: 70566
  Letter: r | Count: 41230
  Letter: s | Count: 40942

========================================
 Interactive Query Mode
========================================

Enter a word to query (or 'q' to quit): 
```

by running `finalize_analysis.py` to acquire the interactive query. And there are two `txt` files for the other questions.

**Note:** Since alphabet is small (26), 2% is less than 1. I'll show at least the top 3 for meaningful output.

#### Some screenshot about results

![image-20260114132903714](assets/image-20260114132903714.png)

![image-20260114132930964](assets/image-20260114132930964.png)

![image-20260114133017219](assets/image-20260114133017219.png)

![image-20260114133026220](assets/image-20260114133026220.png)

![image-20260114133258749](assets/image-20260114133258749.png)

![image-20260114133304466](assets/image-20260114133304466.png)

![image-20260114133353361](assets/image-20260114133353361.png)

![image-20260114133402503](assets/image-20260114133402503.png)