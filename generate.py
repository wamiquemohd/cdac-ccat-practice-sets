#!/usr/bin/env python3
"""
Generates updated index.html with 4 practice sets, set-selector UI,
Section C support (Set 3), and updated branding.
Run: python3 generate.py
"""
import base64, os, random, re, json, sys
from fractions import Fraction

# Don't cache explanations.py as bytecode. Python validates its cache on
# (mtime-in-seconds, size), so editing an explanation to a same-length string
# and rerunning within the same second could otherwise load the stale copy.
sys.dont_write_bytecode = True

from explanations import EXPL, ANSWER_FIXES

HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
KEY = [0x4D, 0x77, 0x51, 0x7C, 0x63, 0x58, 0x4F, 0x52, 0x71, 0x39]

def encode_ak(answers):
    raw = bytes([(a + 65) ^ KEY[i % len(KEY)] for i, a in enumerate(answers)])
    return base64.b64encode(raw).decode()


# ----------------------------------------------------------------
#  ANSWER-KEY BALANCING
#
#  The hand-written data had the correct option sitting at position B
#  in 40-70% of questions and at D in as few as 2%, which let a
#  candidate beat the -1 negative marking by guessing B and ruling out
#  D. balance_options() redistributes the correct answers so each set
#  lands on A/B/C/D in equal proportion.
#
#  Three kinds of question are handled differently:
#
#    * Positional options ("None of the above", "Only I", "Both I and
#      II") keep their written order, because reordering changes what
#      they mean.
#
#    * Plain numeric options are sorted into ASCENDING order, the way a
#      real question paper presents them. Their answer position is then
#      whatever the arithmetic dictates and is not ours to choose.
#
#    * Everything else is permuted freely, and is used to absorb the
#      imbalance left by the first two groups so that the set as a
#      whole still comes out even.
#
#  Note that the numeric questions remain middle-heavy on their own
#  (distractors are usually chosen to bracket the right answer, so it
#  tends to land at B or C). That is a property of real papers too, so
#  it is left in deliberately rather than engineered away.
# ----------------------------------------------------------------
PIN_RE = re.compile(r"""
      \bof\s+(?:the\s+)?(?:above|these)\b
    | ^\s*(?:only|both|neither|either)\b.*?\b(?:I|II|III|IV)\b
""", re.I | re.X)

def is_pinned(opts):
    """True if the options are positional and must keep their written order."""
    return any(PIN_RE.search(o) for o in opts)

# A bare number, optionally prefixed with a currency marker and followed by a
# unit: 36, 12.5 sec, Rs.1,200, 20%, 5 km/h, 7.5 deg, 180 sq cm, 60pi m2.
# Digits are deliberately excluded from the unit, so option text that is really
# a sequence ("3 14", "10 20 30") or a mixed quantity ("2\u221a3 cm", "6\u00be hours",
# "3 1/3%") fails to parse and the set is left alone.
_NUM_RE  = re.compile(
    r'^\s*(?:Rs\.?\s*)?([0-9][0-9,]*(?:\.[0-9]+)?)'
    r'\s*([A-Za-z\s/%\-\u00b0\u03c0\u00b2\u00b3]*)\s*$')
# A simple fraction: 3/4, 17/52.
_FRAC_RE = re.compile(r'^\s*([0-9]+)\s*/\s*([0-9]+)\s*$')

def _as_number(opt):
    """Parse one option as (value, unit), or None if it is not a plain number.

    Deliberately strict: anything with a surd, a pi, a superscript exponent or
    an embedded expression returns None, so such a set is never reordered by
    magnitude.
    """
    m = _FRAC_RE.match(opt)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2))), 'num'
    m = _NUM_RE.match(opt)
    if m:
        unit = ' '.join(m.group(2).split()).lower()
        return Fraction(m.group(1).replace(',', '')), (unit or 'num')
    return None

def numeric_values(opts):
    """Values of a wholly numeric option set sharing one unit, else None."""
    parsed = [_as_number(o) for o in opts]
    if any(p is None for p in parsed):
        return None
    if len({unit for _, unit in parsed}) != 1:
        return None
    values = [value for value, _ in parsed]
    return values if len(set(values)) == 4 else None

def balance_options(data, seed):
    """Reorder options so the set's correct answers spread evenly over A-D.

    Returns (data, stats) where stats counts how many questions fell into each
    of the three categories.
    """
    rng = random.Random(seed)
    counts = {p: 0 for p in range(4)}   # answer positions already decided
    free = []                           # questions we are still free to permute
    stats = {'positional': 0, 'numeric': 0, 'free': 0}

    for i, (sec, cat, q, opts, ans) in enumerate(data):
        if is_pinned(opts):
            # Positional options: leave exactly as written.
            counts[ans] += 1
            stats['positional'] += 1
            continue
        values = numeric_values(opts)
        if values is not None:
            # Numeric options: present in ascending order, as a real paper does.
            order = sorted(range(4), key=lambda k: values[k])
            new_opts = [opts[k] for k in order]
            new_ans = order.index(ans)
            assert new_opts[new_ans] == opts[ans]
            assert sorted(new_opts) == sorted(opts)
            data[i] = [sec, cat, q, new_opts, new_ans]
            counts[new_ans] += 1
            stats['numeric'] += 1
            continue
        free.append(i)
    stats['free'] = len(free)

    # Hand out target positions to the free questions, each time topping up
    # whichever position is currently furthest behind. This drives the set's
    # totals as close to even as the fixed questions allow.
    targets = []
    for _ in free:
        p = min(range(4), key=lambda pos: (counts[pos], pos))
        counts[p] += 1
        targets.append(p)
    rng.shuffle(targets)

    for target, i in zip(targets, free):
        sec, cat, q, opts, ans = data[i]
        correct = opts[ans]
        others = [o for k, o in enumerate(opts) if k != ans]
        rng.shuffle(others)
        new_opts = [None] * 4
        new_opts[target] = correct
        feed = iter(others)
        for pos in range(4):
            if new_opts[pos] is None:
                new_opts[pos] = next(feed)
        assert new_opts[target] == correct
        assert sorted(new_opts) == sorted(opts)
        data[i] = [sec, cat, q, new_opts, target]
    return data, stats

def apply_answer_fixes(set_no, data):
    """Apply reviewed answer-key corrections from explanations.ANSWER_FIXES."""
    for qno, correct in ANSWER_FIXES.get(set_no, {}).items():
        assert 1 <= qno <= len(data), f"Set {set_no}: fix for missing Q{qno}"
        old = data[qno - 1][4]
        assert old != correct, (
            f"Set {set_no} Q{qno}: answer fix is a no-op (already {correct}); "
            "remove the stale entry from ANSWER_FIXES")
        assert 0 <= correct < 4, f"Set {set_no} Q{qno}: bad fix index {correct}"
        data[qno - 1][4] = correct
    return data

def prepare(set_no, data, questions_expected):
    """Validate, apply key fixes, then balance one set's question data.

    Returns (data, stats).
    """
    assert len(data) == questions_expected, \
        f"Set {set_no} count wrong: {len(data)} (expected {questions_expected})"
    for i, row in enumerate(data, 1):
        assert len(row) == 5, f"Set {set_no} Q{i}: malformed row"
        assert len(row[3]) == 4, f"Set {set_no} Q{i}: {len(row[3])} options, need 4"
        assert len(set(row[3])) == 4, f"Set {set_no} Q{i}: duplicate options"
        assert 0 <= row[4] < 4, f"Set {set_no} Q{i}: answer index {row[4]} out of range"
    data = [list(r) for r in data]
    apply_answer_fixes(set_no, data)
    return balance_options(data, seed=set_no)

# Code and pseudocode are split out of the stem at build time so the page can
# render them in a monospace block that scrolls sideways, instead of letting a
# proportional font reflow them and break tokens on a narrow screen.
_CODE_START = re.compile(
    r'^\s*(#\s*include|#\s*define|SET\b|int\s|void\s|char\s|float\s|double\s'
    r'|class\s|union\s|struct\s|unsigned\s|long\s|short\s)')
_CODE_KW = re.compile(r'^\s*(SET|FOR|WHILE|IF|ELSE|END|PRINT|REPEAT|UNTIL|DO)\b')

def _codey(line):
    """True if the line belongs to a code or pseudocode block."""
    if not line.strip():
        return True
    return bool(re.search(r'[;{}()]', line) or _CODE_KW.match(line)
                or _CODE_START.match(line))

def split_code(stem):
    """Split a stem into (prose_before, code, prose_after).

    The code block is contiguous; a few stems put the prompt after it."""
    lines = stem.split('\n')
    a = next((i for i, l in enumerate(lines) if _CODE_START.match(l)), None)
    if a is None:
        return stem, '', ''
    b = a
    for i in range(a, len(lines)):
        if _codey(lines[i]):
            b = i
    code = '\n'.join(lines[a:b + 1]).strip('\n')
    return ('\n'.join(lines[:a]).strip('\n'), code,
            '\n'.join(lines[b + 1:]).strip('\n'))

def qs_to_js(set_no, questions):
    """Serialise one set's questions, attaching its written explanations."""
    expl = EXPL.get(set_no, {})
    missing = [i for i in range(1, len(questions) + 1) if not expl.get(i, '').strip()]
    assert not missing, f"Set {set_no}: no explanation written for Q{missing}"
    extra = [i for i in expl if i > len(questions)]
    assert not extra, f"Set {set_no}: explanation for nonexistent Q{extra}"
    items = []
    for idx, (sec, cat, q, opts, ans) in enumerate(questions, 1):
        text = expl[idx].strip()
        assert not re.search(r'\boption\s+[ABCD]\b|\banswer\s+is\s+[ABCD]\b', text, re.I), \
            f"Set {set_no} Q{idx}: explanation refers to an option letter"
        before, code, after = split_code(q)
        d = {"id": idx, "s": sec, "cat": cat, "q": before, "o": opts, "exp": text}
        if code:
            d["code"] = code
            if after:
                d["q2"] = after
        items.append(json.dumps(d, ensure_ascii=False))
    return ',\n  '.join(items)

# ================================================================
#  SET 1 — Normal (100 questions)
# ================================================================
s1_data = [
  ['A','English – Vocabulary','Choose the SYNONYM of BENEVOLENT',['Kind','Cruel','Indifferent','Arrogant'],0],
  ['A','English – Vocabulary','Choose the ANTONYM of VERBOSE',['Concise','Lengthy','Wordy','Talkative'],0],
  ['A','English – Vocabulary','Choose the SYNONYM of DILIGENT',['Lazy','Hardworking','Careless','Reckless'],1],
  ['A','English – Grammar','Fill in the blank: She ______ to the market yesterday.',['go','goes','went','gone'],2],
  ['A','English – Grammar','Identify the error: "He do not knows the answer."',['He','do not','knows','the answer'],1],
  ['A','English – Grammar','Fill in the blank: Neither the students nor the teacher ______ present.',['were','are','was','been'],2],
  ['A','English – Reading Comprehension','Read the following passage:\n\nCloud computing is the delivery of computing services including servers, storage, databases, networking, software, analytics and intelligence over the Internet to offer faster innovation, flexible resources and economies of scale. Users typically pay only for the services they use, helping to lower operating costs, run infrastructure more efficiently, and scale as business needs change. Cloud computing can be broadly divided into three models: Infrastructure as a Service (IaaS), Platform as a Service (PaaS), and Software as a Service (SaaS). These models differ in the level of control, flexibility, and management the cloud provider handles. Major providers include Amazon Web Services, Microsoft Azure, and Google Cloud Platform.\n\nWhat is the main topic of the passage?',['Internet security','Cloud computing services and models','Database management','Network infrastructure'],1],
  ['A','English – Reading Comprehension','According to the passage, which of the following is NOT mentioned as a cloud computing service?',['Storage','Networking','Artificial Intelligence','Analytics'],2],
  ['A','English – Reading Comprehension','What are the three cloud service models mentioned in the passage?',['IaaS, PaaS, SaaS','Public, Private, Hybrid','AWS, Azure, GCP','Server, Client, Peer'],0],
  ['A','English – Reading Comprehension','According to the passage, how do users typically pay for cloud services?',['Monthly subscription only','Only for the services they use','Annual flat fee','Per user license'],1],
  ['A','English – Reading Comprehension','Which of the following is cited as a benefit of cloud computing in the passage?',['Increased hardware costs','Slower innovation','Economies of scale','Fixed resource allocation'],2],
  ['A','English – Para-jumble & One-word Substitution','One word substitution: A person who hates mankind',['Misogynist','Philanthropist','Misanthrope','Narcissist'],2],
  ['A','English – Para-jumble & One-word Substitution','Arrange the sentences in order:\nP: He opened the door.\nQ: He heard a knock.\nR: A stranger stood outside.\nS: He was reading a book.',['SQPR','SPQR','SQRP','PQRS'],0],
  ['A','Quantitative Aptitude','A can do a work in 10 days and B can do it in 15 days. In how many days can they finish it together?',['5','6','8','12'],1],
  ['A','Quantitative Aptitude','A shopkeeper buys an item for Rs.400 and sells it for Rs.500. Find the profit percentage.',['20%','25%','15%','10%'],1],
  ['A','Quantitative Aptitude','Find the Simple Interest on Rs.5000 at 8% per annum for 3 years.',['Rs.1000','Rs.1200','Rs.1400','Rs.1500'],1],
  ['A','Quantitative Aptitude','The ratio of two numbers is 3:5. If their sum is 160, find the larger number.',['60','80','100','120'],2],
  ['A','Quantitative Aptitude','What is 15% of 240?',['36','32','40','24'],0],
  ['A','Quantitative Aptitude','A train 120m long passes a pole in 12 seconds. Find its speed in km/h.',['36','40','42','48'],0],
  ['A','Quantitative Aptitude','In how many ways can 5 books be arranged on a shelf?',['60','100','120','24'],2],
  ['A','Quantitative Aptitude','What is the probability of getting at least one head when a fair coin is tossed twice?',['1/4','1/2','3/4','1'],2],
  ['A','Quantitative Aptitude','Find the Compound Interest on Rs.1000 at 10% per annum for 2 years.',['Rs.200','Rs.210','Rs.220','Rs.100'],1],
  ['A','Quantitative Aptitude','A mixture of 60 litres has milk and water in ratio 2:1. How much water must be added to make ratio 1:1?',['10','20','30','60'],1],
  ['A','Quantitative Aptitude','If the cost price of 12 items equals the selling price of 10 items, find the profit percentage.',['15%','20%','25%','16.67%'],1],
  ['A','Quantitative Aptitude','Two pipes A and B can fill a tank in 20 and 30 minutes. Both open together, when will the tank be full?',['10 min','12 min','15 min','25 min'],1],
  ['A','Quantitative Aptitude','A number when divided by 5 gives remainder 3 and when divided by 7 gives remainder 4. Find the smallest such number.',['18','53','32','28'],0],
  ['A','Reasoning','Find the next number: 2, 6, 12, 20, 30, ?',['42','40','44','36'],0],
  ['A','Reasoning','Find the next in series: AZ, BY, CX, DW, ?',['EV','EU','FV','EW'],0],
  ['A','Reasoning','If CAT = 3120, then what does DOG equal using same position scheme?',['4715','4175','41514','4157'],3],
  ['A','Reasoning','A is the brother of B. B is the mother of C. What is A to C?',['Father','Uncle','Grandfather','Brother'],1],
  ['A','Reasoning','Ravi walks 5 km North, turns right and walks 3 km, then turns right and walks 5 km. How far is he from start?',['3 km','5 km','8 km','0 km'],0],
  ['A','Reasoning','All roses are flowers. Some flowers are red. Which conclusion follows?\nI. Some roses are red.\nII. All flowers are roses.',['Only I','Only II','Both I and II','Neither I nor II'],3],
  ['A','Reasoning','Find the odd one out: 8, 27, 64, 100, 125',['27','100','125','64'],1],
  ['A','Reasoning','Pointing to a photo, Mohan says "She is the daughter of my grandfather\'s only son." Who is she to Mohan?',['Sister','Cousin','Mother','Daughter'],0],
  ['A','Reasoning','A clock shows 3:15. What is the angle between the minute and hour hands?',['0°','7.5°','15°','22.5°'],1],
  ['A','Reasoning','Find next: 1, 4, 9, 16, 25, ?',['30','36','49','35'],1],
  ['A','Reasoning','BDFH : ACEG :: JLNP : ?',['IKMO','KLMN','IKMQ','HIJK'],0],
  ['A','Reasoning','If FRIEND is coded as HUMJTK, how is CANDLE coded?',['EDRIRL','ECPFNG','EDRJRL','DCPFNG'],1],
  ['A','Computer Fundamentals & Concepts of Programming','What is the decimal equivalent of binary 11010?',['24','26','28','30'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Convert hexadecimal 2F to decimal.',['45','47','49','51'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Which gate outputs 1 only when all inputs are 1?',['OR','AND','NAND','NOR'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Simplify the Boolean expression: A + A\'B',['A + B','AB','A\'','A'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is the universal gate?',['AND','OR','NAND','XOR'],2],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','What is the 8-bit two’s complement representation of -5?',['11111011','10000101','11111010','00000101'],0],  # new: two’s complement
  ['A','Computer Fundamentals & Concepts of Programming','How many distinct values can be represented using 10 bits?',['1024','512','100','2048'],0],  # new: bit combinations
  ['A','Computer Fundamentals & Concepts of Programming','Which translator converts assembly language into machine code?',['Assembler','Compiler','Interpreter','Loader'],0],  # new: assembler
  ['A','Computer Fundamentals & Concepts of Programming','According to De Morgan’s theorem, (A . B)’ is equivalent to:',['A’ + B’','A’ . B’','A + B','(A + B)’'],0],  # new: De Morgan
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following has the FASTEST access time?',['CPU register','Cache memory','Main memory','Solid-state drive'],0],  # new: memory hierarchy
  ['A','Computer Fundamentals & Concepts of Programming','What is the job of a linker?',['It combines object modules and library code into a single executable','It translates source code into object code','It loads an executable into main memory for execution','It removes syntax errors from the source program'],0],  # new: linker
  ['A','Computer Fundamentals & Concepts of Programming','Convert the octal number 57 to binary.',['101111','110111','101011','111101'],0],  # new: octal to binary
  ['B','C Programming','What is the output?\n#include<stdio.h>\nint main(){\n  int x=5;\n  printf("%d", x++);\n  return 0;\n}',['5','6','4','Error'],0],  # prompt moved above the code, as in every other code question
  ['B','C Programming','What is the output?\n#include<stdio.h>\nint main(){\n  int a=10, b=3;\n  printf("%d", a%b);\n  return 0;\n}',['3','1','0','2'],1],  # prompt moved above the code, as in every other code question
  ['B','C Programming','What will be the output?\n#include<stdio.h>\n#define SQ(x) x*x\nint main(){\n  printf("%d", SQ(3+1));\n  return 0;\n}',['16','7','13','10'],1],
  ['B','C Programming','What is the size of an int pointer on a 64-bit system?',['2 bytes','4 bytes','8 bytes','16 bytes'],2],
  ['B','C Programming','What will be the output?\nint a[]={1,2,3,4,5};\nprintf("%d", *(a+2));',['1','2','3','4'],2],
  ['B','C Programming','Which storage class has a lifetime throughout the program execution?',['auto','register','static','extern'],2],
  ['B','C Programming','What does malloc() return if memory allocation fails?',['0','NULL','-1','Garbage value'],1],
  ['B','C Programming','What is the output?\nint x=5;\nint *p=&x;\n*p=10;\nprintf("%d",x);',['5','10','Address of x','Error'],1],
  ['B','C Programming','Which bitwise operator can be used to check if a number is even or odd?',['&','|','^','~'],0],
  ['B','C Programming','What is the output of: printf("%d", (int)3.9);',['3','4','3.9','Error'],0],
  ['B','Data Structures','Which data structure uses LIFO principle?',['Queue','Stack','Array','Linked List'],1],
  ['B','Data Structures','What is the time complexity of binary search?',['O(n)','O(log n)','O(n log n)','O(1)'],1],
  ['B','Data Structures','A full binary tree with n leaves has how many internal nodes?',['n','n-1','n+1','2n'],1],
  ['B','Data Structures','Which traversal of a BST gives elements in sorted order?',['Preorder','Postorder','Inorder','Level order'],2],
  ['B','Data Structures','Time complexity of inserting an element at the beginning of a singly linked list?',['O(1)','O(n)','O(log n)','O(n²)'],0],
  ['B','Data Structures','Which data structure is used for BFS of a graph?',['Stack','Queue','Priority Queue','Array'],1],
  ['B','Data Structures','What is the average-case time complexity of quicksort?',['O(n²)','O(n log n)','O(n)','O(log n)'],1],
  ['B','Data Structures','In a circular queue with size 5, if front=2 and rear=4, how many elements are present?',['2','3','4','5'],1],
  ['B','OOP in C++','Which concept of OOP wraps data and functions together?',['Inheritance','Polymorphism','Encapsulation','Abstraction'],2],
  ['B','OOP in C++','What is the default access specifier for members of a class in C++?',['public','protected','private','none'],2],
  ['B','OOP in C++','Which function is automatically called when an object is created?',['Destructor','Constructor','main()','init()'],1],
  ['B','OOP in C++','What does the keyword "virtual" enable in C++?',['Compile-time polymorphism','Runtime polymorphism','Encapsulation','Data hiding'],1],
  ['B','OOP in C++','Which type of inheritance acquires features from more than one base class?',['Single','Multi-level','Multiple','Hierarchical'],2],
  ['B','OOP in C++','Which operator cannot be overloaded in C++?',['+ operator',':: (scope resolution)','<< operator','== operator'],1],
  ['B','OOP in C++','What is a template in C++?',['A blueprint for creating generic classes/functions','A type of constructor','A virtual function','An access specifier'],0],
  ['B','OOP in C++','Destructor in C++ has which of the following features?',['Can be overloaded','Returns a value','Has no parameters and cannot be overloaded','Is called explicitly only'],2],
  ['B','Operating Systems','Which scheduling algorithm may cause starvation?',['Round Robin','FCFS','Priority Scheduling','SJF (non-preemptive)'],2],
  ['B','Operating Systems','Deadlock cannot occur if which condition is prevented?',['Mutual Exclusion','Hold and Wait','No Preemption','Any one of the above'],3],
  ['B','Operating Systems','In paging, internal fragmentation occurs because:',['Pages are of variable size','The last page may not be fully used','Segments overlap','Page table is too large'],1],
  ['B','Operating Systems','What does a semaphore with initial value 1 act as?',['Counting semaphore','Binary semaphore / Mutex','Spinlock','Monitor'],1],
  ['B','Operating Systems','Which IPC mechanism allows processes to share memory directly?',['Pipes','Message Queues','Shared Memory','Sockets'],2],
  ['B','Operating Systems','Which file system is natively used by Linux?',['FAT32','NTFS','ext4','HFS+'],2],
  ['B','Operating Systems','The process state that indicates waiting for I/O completion is:',['Running','Ready','Blocked/Waiting','Terminated'],2],
  ['B','Networking','How many layers are in the OSI model?',['4','5','7','6'],2],
  ['B','Networking','Which protocol is used to assign IP addresses automatically?',['DNS','FTP','DHCP','HTTP'],2],
  ['B','Networking','What is the default subnet mask for a Class C IP address?',['255.0.0.0','255.255.0.0','255.255.255.0','255.255.255.128'],2],
  ['B','Networking','Which layer of OSI is responsible for end-to-end communication?',['Network','Data Link','Transport','Session'],2],
  ['B','Networking','What does DNS stand for and what does it do?',['Domain Name System – maps domain names to IP addresses','Data Network Service – encrypts data','Dynamic Name Server – assigns MAC addresses','Direct Network System – routes packets'],0],
  ['B','Big Data & AI Basics','What does Hadoop HDFS stand for?',['Hadoop Distributed File System','High Definition File Storage','Hierarchical Data Filing System','Hadoop Data Formatting Standard'],0],
  ['B','Big Data & AI Basics','MapReduce is a programming model used for:',['Web development','Processing large datasets in parallel across a cluster','Real-time database transactions','Mobile app development'],1],
  ['B','Big Data & AI Basics','Which of the following is a NoSQL database?',['MySQL','Oracle','MongoDB','PostgreSQL'],2],
  ['B','Big Data & AI Basics','Which type of machine learning uses labelled training data?',['Unsupervised Learning','Reinforcement Learning','Supervised Learning','Self-supervised Learning'],2],
  ['B','Big Data & AI Basics','Artificial Intelligence (AI) can best be described as:',['A database management system','The simulation of human intelligence processes by machines','A programming language','A type of computer hardware'],1],
  ['B','Big Data & AI Basics','Which of the following is an example of a Big Data processing framework?',['MS Excel','Apache Hadoop','Oracle Forms','Adobe Photoshop'],1],
  ['B','Big Data & AI Basics','A neural network is inspired by:',['A social network','The structure of the human brain','A relational database','A computer motherboard'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#include <string.h>\nint main() {\n    char s[20] = "C-CAT";\n    printf("%d %d", (int)strlen(s), (int)sizeof(s));\n    return 0;\n}',['5 20','5 5','20 20','6 20'],0],  # new: strlen vs sizeof
  ['B','C Programming','What is the output?\n#include <stdio.h>\nvoid f(void) { static int n = 0; n++; printf("%d", n); }\nint main() { f(); f(); f(); return 0; }',['123','111','000','333'],0],  # new: static local
  ['B','Data Structures','The values 50, 30, 70, 20, 40 are inserted in that order into an initially empty binary\nsearch tree. What does an inorder traversal print?',['20 30 40 50 70','50 30 20 40 70','20 40 30 70 50','50 30 70 20 40'],0],  # new: BST inorder
  ['B','Data Structures','What is the prefix form of the infix expression (A + B) * (C - D)?',['* + A B - C D','+ A B - C D *','* A + B - C D','+ * A B - C D'],0],  # new: prefix form
  ['B','Data Structures','A binary search runs over the sorted array below. What is the output?\n#include <stdio.h>\nint main() {\n    int a[] = {2,5,8,12,16,23,38,56,72,91}, n = 10, key = 23;\n    int lo = 0, hi = n-1, steps = 0, mid;\n    while (lo <= hi) {\n        steps++;\n        mid = (lo + hi) / 2;\n        if (a[mid] == key) break;\n        if (a[mid] < key) lo = mid + 1; else hi = mid - 1;\n    }\n    printf("%d %d", mid, steps);\n    return 0;\n}',['5 3','5 4','4 3','6 3'],0],  # new: binary search trace
]

# ================================================================
#  SET 2 — Advanced (100 questions)
# ================================================================
s2_data = [
  ['A','English – Vocabulary','Choose the SYNONYM of LACONIC',['Verbose','Brief','Eloquent','Detailed'],1],
  ['A','English – Vocabulary','Choose the ANTONYM of FRUGAL',['Thrifty','Wasteful','Economical','Careful'],1],
  ['A','English – Vocabulary','Choose the SYNONYM of TACITURN',['Talkative','Reserved','Cheerful','Angry'],1],
  ['A','English – Grammar','Fill in the blank: By the time he arrived, she ______ already left.',['has','had','have','was'],1],
  ['A','English – Grammar','Spot the error: "The news are very disturbing."',['The','news','are','disturbing'],2],
  ['A','English – Grammar','Fill in the blank: ______ of the two candidates is suitable for this post.',['Either','Neither','Both','None'],1],
  ['A','English – Reading Comprehension','Read the following passage:\n\nNeural networks are computational models inspired by the human brain, consisting of layers of interconnected nodes called neurons. Deep learning refers to neural networks with many layers, enabling them to learn complex representations of data. The training process involves feeding data forward through the network, computing a loss function, and then backpropagating errors to update weights using gradient descent. Convolutional Neural Networks (CNNs) excel at image recognition tasks, while Recurrent Neural Networks (RNNs) handle sequential data like text and speech. Deep learning has revolutionized fields including computer vision, natural language processing, and autonomous driving.\n\nWhat does "deep" in deep learning refer to?',['The complexity of data','Many layers in the neural network','The depth of datasets','The depth of the loss function'],1],
  ['A','English – Reading Comprehension','According to the passage, which network is best suited for image recognition?',['RNN','ANN','CNN','GAN'],2],
  ['A','English – Reading Comprehension','What is backpropagation used for in neural networks?',['Forward pass of data','Updating network weights based on errors','Initializing neuron values','Selecting the activation function'],1],
  ['A','English – Reading Comprehension','Which of the following fields has NOT been mentioned in the passage as being revolutionized by deep learning?',['Computer vision','Autonomous driving','Quantum computing','Natural language processing'],2],
  ['A','English – Reading Comprehension','Which algorithm is mentioned for updating weights during training?',['Backpropagation only','Gradient descent','Adam optimizer','Random search'],1],
  ['A','English – Para-jumble & One-word Substitution','One word substitution: A place where animals are kept',['Aquarium','Aviary','Zoo','Sanctuary'],2],
  ['A','English – Para-jumble & One-word Substitution','Arrange:\nP: He was rushed to hospital.\nQ: The accident happened suddenly.\nR: Doctors operated immediately.\nS: He recovered in a week.',['QPRS','PQRS','RSPQ','SQRP'],0],
  ['A','Quantitative Aptitude','Pipe A fills a tank in 12 hours, pipe B empties it in 18 hours. If both are open, when will the tank be full?',['36 hours','24 hours','30 hours','18 hours'],0],
  ['A','Quantitative Aptitude','A boat goes 18 km upstream in 6 hours and 20 km downstream in 4 hours. Find the speed of the stream.',['1 km/h','2 km/h','3 km/h','4 km/h'],0],  # stem fixed: 24 km gave a 0.5 km/h stream, which was not an option
  ['A','Quantitative Aptitude','Find CI on Rs.8000 at 5% p.a. compounded half-yearly for 1 year.',['Rs.404','Rs.400','Rs.405','Rs.412'],2],  # option fixed: CI is exactly 405, not 408.10
  ['A','Quantitative Aptitude','A sum doubles in 8 years at SI. What is the rate of interest?',['10%','12.5%','8%','15%'],1],
  ['A','Quantitative Aptitude','In a mixture of 80L, alcohol and water are in ratio 3:1. How much water must be added to make ratio 3:2?',['20L','16L','10L','18L'],1],
  ['A','Quantitative Aptitude','A train 200m long crosses a bridge 300m long at 72 km/h. Time taken?',['15 sec','20 sec','25 sec','30 sec'],2],
  ['A','Quantitative Aptitude','A and B can finish work in 18 days, B and C in 24 days, A and C in 36 days. In how many days can all three finish?',['16','18','20','24'],0],
  ['A','Quantitative Aptitude','Rs.1200 is divided among A, B, C in ratio 1:2:3. What is B\'s share?',['Rs.200','Rs.400','Rs.600','Rs.300'],1],
  ['A','Quantitative Aptitude','A sold an article at 20% loss. Had he sold it for Rs.200 more, he would have made 5% profit. Find cost price.',['Rs.600','Rs.700','Rs.800','Rs.1000'],2],
  ['A','Quantitative Aptitude','If 40% of a number is 120, what is 60% of that number?',['180','160','200','240'],0],
  ['A','Quantitative Aptitude','In how many ways can the letters of EXAM be arranged?',['12','24','18','6'],1],
  ['A','Quantitative Aptitude','What is the probability of drawing a red face card from a standard deck?',['3/26','1/13','3/52','1/4'],0],
  ['A','Quantitative Aptitude','A man is 3 times as old as his son. After 10 years, he will be twice as old. Find the son\'s current age.',['5','8','10','12'],2],
  ['A','Reasoning','Find the missing term: 2, 3, 5, 8, 13, 21, ?',['30','34','35','32'],1],
  ['A','Reasoning','Find the next: Z, X, V, T, R, ?',['P','O','Q','S'],0],
  ['A','Reasoning','If HOSPITAL is coded by swapping each pair of adjacent letters, what is the coded form?',['OHSPTIAL','OHPSTILA','OHSITAPL','HSOIATLP'],1],  # option fixed: HO|SP|IT|AL -> OH|PS|TI|LA = OHPSTILA
  ['A','Reasoning','Pointing to a woman, Ram says, "Her mother is the only daughter of my mother." How is Ram related to the woman?',['Brother','Father','Uncle','Son'],1],
  ['A','Reasoning','A man walks 10 km East, then 5 km South, then 10 km West. How far is he from start and in what direction?',['5 km North','5 km South','10 km South','5 km East'],1],
  ['A','Reasoning','Statements: All dogs are animals. No animal is a plant. Conclusions: I. No dog is a plant. II. Some plants are animals.',['Only I','Only II','Both','Neither'],0],
  ['A','Reasoning','Odd one out: 36, 49, 64, 81, 100, 111',['64','81','100','111'],3],
  ['A','Reasoning','A is B\'s sister. B is C\'s brother. C is D\'s son. D is E\'s wife. How is A related to E?',['Granddaughter','Daughter','Niece','Daughter-in-law'],0],
  ['A','Reasoning','What is the angle between clock hands at 6:30?',['0°','15°','3°','5°'],1],
  ['A','Reasoning','Find next: 1, 8, 27, 64, 125, ?',['196','216','256','169'],1],
  ['A','Reasoning','ACEG : BDFH :: IKMO : ?',['JLNP','KLNP','JLMP','ILNP'],0],
  ['A','Reasoning','In a class of 40, Anil ranks 12th from top and Bina ranks 15th from bottom. How many students are between them?',['13','14','15','16'],1],
  ['A','Computer Fundamentals & Concepts of Programming','Convert decimal 255 to hexadecimal.',['EF','FE','FF','F0'],2],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','What is the output of XOR gate when inputs are A=1, B=1?',['0','1','Undefined','Both 0 and 1'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The 1\'s complement of 10110011 is:',['01001100','01001101','10110011','11001100'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The Boolean expression A.(A+B) simplifies to:',['A+B','A','B','AB'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Minimum number of NAND gates needed to implement NOT gate:',['1','2','3','4'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Convert the decimal number 100 to binary.',['1100100','1100010','1010100','1110100'],0],  # new CF: decimal to binary
  ['A','Computer Fundamentals & Concepts of Programming','What is the result of the binary addition 10011 + 1101?',['100000','101000','100100','11000'],0],  # new CF: binary addition
  ['A','Computer Fundamentals & Concepts of Programming','What is the range of values an 8-bit two’s complement number can hold?',['-128 to 127','-127 to 128','-128 to 128','0 to 255'],0],  # new CF: two’s complement range
  ['A','Computer Fundamentals & Concepts of Programming','Simplify the Boolean expression A.B + A.B’',['A','B','A.B','A + B'],0],  # new CF: Boolean simplification
  ['A','Computer Fundamentals & Concepts of Programming','How many rows does the truth table of a Boolean function of 4 variables have?',['16','8','4','32'],0],  # new CF: truth table rows
  ['A','Computer Fundamentals & Concepts of Programming','In a flowchart, what does a parallelogram represent?',['Input or output','A decision','A process step','The start or the end'],0],  # new CF: flowchart symbol
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is an example of utility software?',['Antivirus program','Word processor','Web browser','Spreadsheet package'],0],  # new CF: utility software
  ['B','C Programming','What is the output?\n#include<stdio.h>\nint main(){\n  int x=10;\n  int *p=&x;\n  printf("%d", *p+2);\n  return 0;\n}',['10','12','2','Address'],1],
  ['B','C Programming','What is the output?\n#define MAX(a,b) ((a)>(b)?(a):(b))\nint main(){\n  int x=5,y=10;\n  printf("%d",MAX(x++,y++));\n  return 0;\n}',['10','11','5','6'],1],
  ['B','C Programming','What is the output?\nint i=0;\nwhile(i++<3)\n  printf("%d ",i);\n',['0 1 2 ','1 2 3 ','0 1 2 3 ','1 2 3 4'],1],
  ['B','C Programming','What is the output?\nint a[]={10,20,30};\nint *p=a;\np++;\nprintf("%d",*p);',['10','20','30','Garbage'],1],
  ['B','C Programming','What is the output?\nvoid f(int *x){ *x=*x+10; }\nmain(){ int a=5; f(&a); printf("%d",a); }',['5','10','15','Error'],2],
  ['B','C Programming','What is undefined behaviour in C?',['Accessing array within bounds','Dereferencing a NULL pointer','Using printf with %d for int','Declaring a variable'],1],
  ['B','C Programming','What is the output?\nprintf("%d", sizeof("hello"));',['5','6','4','8'],1],
  ['B','C Programming','What is the output?\nint x=7;\nprintf("%d %d", x>>1, x<<1);',['3 14','4 14','3 16','4 16'],0],
  ['B','C Programming','Which of the following correctly declares a pointer to a function returning int?',['int *f()','int (*f)()','int &f()','*int f()'],1],
  ['B','C Programming','What is the output?\nstatic int x=5;\nvoid f(){x++;}\nmain(){f();f();printf("%d",x);}',['5','6','7','Error'],2],
  ['B','Data Structures','What is the worst-case time complexity of AVL tree insertion?',['O(n)','O(log n)','O(n log n)','O(1)'],1],
  ['B','Data Structures','In a B-tree of order m, each internal node has at most how many children?',['m-1','m','m+1','2m'],1],
  ['B','Data Structures','What is the time complexity of DFS on a graph with V vertices and E edges?',['O(V)','O(E)','O(V+E)','O(V*E)'],2],
  ['B','Data Structures','Which dynamic programming algorithm finds shortest paths between all pairs of vertices?',['Dijkstra','Bellman-Ford','Floyd-Warshall','Prim\'s'],2],
  ['B','Data Structures','In hashing, the technique of using a second hash function to resolve collision is called:',['Linear Probing','Chaining','Quadratic Probing','Double Hashing'],3],
  ['B','Data Structures','What is the space complexity of merge sort?',['O(1)','O(log n)','O(n)','O(n log n)'],2],
  ['B','Data Structures','Postfix expression for A+B*C-D is:',['ABC*+D-','AB+C*D-','ABCD*+-','ABC+*D-'],0],
  ['B','Data Structures','Which of the following sorting algorithms is stable?',['Quick Sort','Heap Sort','Merge Sort','Shell Sort'],2],
  ['B','OOP in C++','Which feature of C++ allows the same function name with different parameters?',['Inheritance','Encapsulation','Function Overloading','Abstraction'],2],
  ['B','OOP in C++','What is a pure virtual function in C++?',['A function with no body','Declared as virtual int f() = 0;','A static member function','A friend function'],1],
  ['B','OOP in C++','In which inheritance type does the diamond problem occur?',['Single','Multi-level','Multiple','Hierarchical'],2],
  ['B','OOP in C++','What is a copy constructor used for?',['Creating object from another object of same class','Destroying an object','Overloading operators','Accessing private members'],0],
  ['B','OOP in C++','Which keyword is used to prevent a class from being inherited in modern C++?',['static','const','final','sealed'],2],
  ['B','OOP in C++','What does "this" pointer refer to in C++?',['Base class','Derived class','Current object','Parent function'],2],
  ['B','OOP in C++','Which of the following cannot be virtual in C++?',['Member function','Destructor','Constructor','Friend function'],2],
  ['B','OOP in C++','What is the difference between struct and class in C++?',['No difference','struct members are public by default; class members are private','class supports inheritance, struct does not','struct has no constructors'],1],
  ['B','Operating Systems','In Banker\'s algorithm, a state is safe if:',['All processes can get their maximum resources','No deadlock exists currently','There exists a sequence in which all processes can finish','Resources are equally distributed'],2],
  ['B','Operating Systems','Which page replacement algorithm suffers from Belady\'s anomaly?',['LRU','Optimal','FIFO','Clock'],2],
  ['B','Operating Systems','Thrashing occurs when:',['CPU utilization is very high','Processes spend more time paging than executing','There is too much free memory','The disk is full'],1],
  ['B','Operating Systems','Which scheduling algorithm gives minimum average waiting time for a given set of processes?',['FCFS','Round Robin','SJF','Priority'],2],
  ['B','Operating Systems','The optimal page replacement algorithm replaces:',['The least recently used page','The page that will not be used for the longest time in future','A random page','The most recently used page'],1],
  ['B','Operating Systems','In the Banker\'s algorithm, the Need matrix is computed as:',['Max – Allocated','Allocated – Max','Max + Allocated','Available – Allocated'],0],
  ['B','Operating Systems','What is a critical section?',['A section of code accessing shared resources','A section causing deadlock','The kernel space of memory','A CPU register'],0],
  ['B','Networking','What is the purpose of the ARP protocol?',['Assign IP addresses dynamically','Map IP addresses to MAC addresses','Encrypt network traffic','Route packets between networks'],1],
  ['B','Networking','Which layer of OSI model does IP operate at?',['Transport','Data Link','Network','Session'],2],
  ['B','Networking','The maximum number of usable hosts in a /26 subnet is:',['30','62','126','254'],1],
  ['B','Networking','Which protocol provides reliable, connection-oriented communication?',['UDP','IP','TCP','ICMP'],2],
  ['B','Networking','The HTTP status code 404 means:',['Server Error','Unauthorized','Not Found','Redirect'],2],
  ['B','Big Data & AI Basics','What is the default block size in HDFS (Hadoop 2.x and later)?',['32 MB','64 MB','128 MB','256 MB'],2],
  ['B','Big Data & AI Basics','Apache Spark\'s main advantage over Hadoop MapReduce is:',['Better security','In-memory processing, making it significantly faster','Cheaper hardware requirements','Better SQL support only'],1],
  ['B','Big Data & AI Basics','What does the term "3 Vs of Big Data" refer to?',['Volume, Velocity, Variety','Vision, Value, Velocity','Volume, Value, Validity','Variety, Validity, Velocity'],0],
  ['B','Big Data & AI Basics','Which of the following best describes Machine Learning?',['Manually coding rules for every decision','A system that explicitly learns patterns from data to make predictions','A type of database query language','A computer network protocol'],1],
  ['B','Big Data & AI Basics','Overfitting in a machine learning model means:',['The model performs poorly on training data','The model performs well on training but poorly on unseen data','The model has too few parameters','The training data is too large'],1],
  ['B','Big Data & AI Basics','Which algorithm is commonly used for classification and regression in ML?',['PageRank','Decision Tree','SHA-256','Bubble Sort'],1],
  ['B','Big Data & AI Basics','What is a neural network inspired by?',['Computer circuits','The structure of the human brain','Social networks','Database tables'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int i = 0, sum = 0;\n    for (i = 0; i < 5; i++) {\n        if (i == 2) continue;\n        if (i == 4) break;\n        sum += i;\n    }\n    printf("%d %d", sum, i);\n    return 0;\n}',['4 4','6 4','10 5','4 5'],0],  # new: continue and break
  ['B','C Programming','What is the output?\n#include <stdio.h>\nvoid swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }\nint main() {\n    int x = 3, y = 8;\n    swap(&x, &y);\n    printf("%d %d", x, y);\n    return 0;\n}',['8 3','3 8','8 8','3 3'],0],  # new: swap through pointers
  ['B','Data Structures','Bubble sort with early termination runs on the array below. How many passes does it make?\n#include <stdio.h>\nint main() {\n    int a[] = {5, 1, 4, 2, 8}, n = 5, i, j, t, passes = 0;\n    for (i = 0; i < n-1; i++) {\n        int swapped = 0;\n        for (j = 0; j < n-1-i; j++)\n            if (a[j] > a[j+1]) { t=a[j]; a[j]=a[j+1]; a[j+1]=t; swapped = 1; }\n        passes++;\n        if (!swapped) break;\n    }\n    printf("%d", passes);\n    return 0;\n}',['3','4','5','2'],0],  # new: bubble sort passes
  ['B','Data Structures','Which traversal of a binary tree visits the root last?',['Postorder','Preorder','Inorder','Level order'],0],  # new: postorder
  ['B','Data Structures','What is the worst-case time complexity of quicksort?',['O(n^2)','O(n log n)','O(n)','O(log n)'],0],  # new: quicksort worst case
]

# ================================================================
#  SET 3 — Advanced + Section C (150 questions)
# ================================================================
s3_data = [
  ['A','English – Vocabulary','Choose the SYNONYM of AUSPICIOUS',['Unfavorable','Promising','Gloomy','Harsh'],1],
  ['A','English – Vocabulary','Choose the ANTONYM of CANDID',['Frank','Secretive','Open','Direct'],1],
  ['A','English – Vocabulary','Choose the SYNONYM of TENACIOUS',['Yielding','Persistent','Flexible','Fragile'],1],
  ['A','English – Grammar','Fill in the blank: The teacher along with her students ______ to the museum.',['go','have gone','goes','were going'],2],
  ['A','English – Grammar','Spot the error: "He is a man of principles and who works hard."',['He is','a man of principles','and who','works hard'],2],
  ['A','English – Grammar','Fill in the blank: No sooner did she see the snake ______ she screamed.',['then','than','when','that'],1],
  ['A','English – Reading Comprehension','Read the following passage:\n\nArtificial Intelligence (AI) and Machine Learning (ML) are increasingly embedded in systems that affect human lives — from loan approvals and hiring decisions to criminal sentencing and medical diagnoses. This raises profound ethical questions. Algorithmic bias, where AI systems reproduce or amplify societal prejudices, is a major concern. For example, facial recognition systems have been found to be less accurate for darker-skinned individuals. Transparency and explainability — the ability to understand why an AI makes a decision — are critical for accountability. Regulatory frameworks like the EU AI Act aim to classify AI systems by risk level and impose obligations accordingly. Ethics in AI is not just a technical challenge but a socio-political one.\n\nWhat is the primary concern about AI described in the passage?',['Speed of computation','Algorithmic bias and ethical issues','Cost of development','Hardware limitations'],1],
  ['A','English – Reading Comprehension','What example of algorithmic bias is given in the passage?',['Loan approval errors','Biased criminal sentencing','Less accurate facial recognition for darker-skinned individuals','Hiring discrimination against women'],2],
  ['A','English – Reading Comprehension','What does the EU AI Act aim to do, according to the passage?',['Ban all AI systems','Classify AI by risk level and impose obligations','Promote AI development without restrictions','Provide AI funding to startups'],1],
  ['A','English – Reading Comprehension','What does "explainability" mean in the context of AI ethics in the passage?',['Making AI faster','Understanding why an AI makes a decision','Reducing AI costs','Training AI on more data'],1],
  ['A','English – Reading Comprehension','According to the passage, ethics in AI is:',['Purely a technical challenge','Only a political issue','Both a technical and socio-political challenge','A hardware problem'],2],
  ['A','English – Para-jumble & One-word Substitution','One word substitution: Fear of open or public places',['Claustrophobia','Agoraphobia','Xenophobia','Hydrophobia'],1],
  ['A','English – Para-jumble & One-word Substitution','One word substitution: One who feeds on flesh',['Herbivore','Omnivore','Carnivore','Insectivore'],2],
  ['A','Quantitative Aptitude','Find the sum of first 20 natural numbers.',['200','210','190','220'],1],
  ['A','Quantitative Aptitude','A train 300m long running at 90 km/h crosses another train 200m long running at 54 km/h in opposite directions. Time taken?',['12.5 sec','15 sec','20 sec','25 sec'],0],  # option fixed: 500 m at 40 m/s closing speed = 12.5 s, not 10
  ['A','Quantitative Aptitude','If 5 men can do a work in 8 days, how many men are needed to complete it in 4 days?',['8','10','12','15'],1],
  ['A','Quantitative Aptitude','A mixture of 100L contains milk and water in ratio 7:3. How much mixture must be removed and replaced with water to make ratio 3:7?',['40L','57.14L','50L','66.67L'],1],
  ['A','Quantitative Aptitude','Find the compound interest on Rs.15000 at 8% p.a. for 3 years (approximate).',['Rs.3895.68','Rs.3600','Rs.4000','Rs.4200'],0],  # options fixed: CI = 15000x1.08^3-15000 = 3895.68; Rs.3600 was also listed twice
  ['A','Quantitative Aptitude','A can do 1/3 of a work in 5 days, B can do 2/5 of the work in 10 days. In how many days will both finish the work together?',['75/8 days','8.5 days','9 days','10 days'],0],
  ['A','Quantitative Aptitude','Two trains start simultaneously from stations A and B, 300 km apart, towards each other at 70 and 80 km/h. When do they meet?',['2 hrs','1.5 hrs','2.5 hrs','3 hrs'],0],
  ['A','Quantitative Aptitude','If the digits of a two-digit number are reversed, the new number is 18 more than the original. The sum of digits is 10. Find the original number.',['46','37','64','73'],0],
  ['A','Quantitative Aptitude','Find the number of ways to select a committee of 3 from 8 people.',['56','24','336','120'],0],
  ['A','Quantitative Aptitude','The difference between CI and SI on Rs.1600 at 5% p.a. for 2 years is:',['Rs.4','Rs.8','Rs.16','Rs.20'],0],
  ['A','Quantitative Aptitude','A shopkeeper gives 20% discount on MRP and still makes 20% profit. If MRP is Rs.600, find the cost price.',['Rs.400','Rs.450','Rs.500','Rs.480'],0],
  ['A','Quantitative Aptitude','A person rows 30 km downstream in 5 hours and 18 km upstream in 6 hours. Find the speed of the current.',['1 km/h','2 km/h','1.5 km/h','0.5 km/h'],2],
  ['A','Quantitative Aptitude','What is the probability that a card drawn from a deck is a King or a Heart?',['13/52','17/52','5/13','16/52'],3],  # fixed: P(King or Heart) = 16/52; the old 4/13 option was that same value
  ['A','Reasoning','Find the odd one out: Mercury, Venus, Earth, Sun, Mars',['Mercury','Venus','Sun','Mars'],2],
  ['A','Reasoning','Find the next term: 3, 6, 11, 18, 27, ?',['36','38','40','42'],1],
  ['A','Reasoning','If all Bloops are Razzies and all Razzies are Lazzies, then:',['All Bloops are Lazzies','All Lazzies are Bloops','Some Lazzies are Bloops','None of the above'],0],
  ['A','Reasoning','Find next in series: B2, D4, F8, H16, ?',['J32','I32','J24','K32'],0],
  ['A','Reasoning','In a row of 25, if Tom is 10th from left and Jerry is 12th from right, how many are between them?',['3','4','5','6'],0],
  ['A','Reasoning','How many times do the hands of a clock coincide in 24 hours?',['22','24','44','48'],2],
  ['A','Reasoning','In a group, A is the husband of B. C is the son of A. D is the brother of C. E is the mother of D. How is E related to B?',['Daughter','Daughter-in-law','They are the same person','Sister'],2],
  ['A','Reasoning','In a certain language, ROPE is coded as SPQF. How is LAKE coded?',['MBLF','MBKF','MALF','KBJD'],0],
  ['A','Reasoning','Find missing number in series: 100, 121, ?, 169, 196',['144','196','100','225'],0],  # stem fixed: old series 4,9,25,49,121,?,169 had no consistent rule
  ['A','Reasoning','Statements: Some cats are dogs. All dogs are horses. Conclusion: Some cats are horses.',['True','False','Cannot be determined','Insufficient data'],0],
  ['A','Reasoning','A clock was set right at 8 AM. It gains 10 minutes in 24 hours. What will it show at 8 PM of the same day?',['8:05 PM','8:10 PM','8:04 PM','8:05:30 PM'],0],
  ['A','Reasoning','Find the next term in series: 144, 121, 100, 81, 64, ?',['49','36','25','16'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the decimal equivalent of binary 111111?',['63','64','62','127'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Convert hexadecimal 1A3 to decimal.',['419','421','423','415'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The minimum number of NOR gates to implement a NOT gate is:',['1','2','3','4'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The result of 1011 AND 1101 in binary is:',['1001','1010','1111','0110'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','De Morgan\'s theorem states that (AB)\' = ?',['A\' + B\'','A\'B\'','A + B','AB'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Convert the binary number 110101 to octal.',['65','53','56','61'],0],  # new CF: binary to octal
  ['A','Computer Fundamentals & Concepts of Programming','Convert the binary number 11011110 to hexadecimal.',['DE','ED','BE','DF'],0],  # new CF: binary to hexadecimal
  ['A','Computer Fundamentals & Concepts of Programming','How many bits are needed to represent 1000 distinct values?',['10','9','11','1000'],0],  # new CF: bits required
  ['A','Computer Fundamentals & Concepts of Programming','What is the output of an XNOR gate when its two inputs are equal?',['1','0','It is undefined','It alternates'],0],  # new CF: XNOR gate
  ['A','Computer Fundamentals & Concepts of Programming','Which register holds the instruction currently being executed?',['Instruction register','Program counter','Accumulator','Memory address register'],0],  # new CF: registers
  ['A','Computer Fundamentals & Concepts of Programming','Which bus carries the location of the memory cell the CPU wants to access?',['Address bus','Data bus','Control bus','System clock'],0],  # new CF: system buses
  ['A','Computer Fundamentals & Concepts of Programming','What is the key idea of the von Neumann architecture?',['Program instructions and data share the same memory','Instructions and data are kept in physically separate memories','Every instruction executes in exactly one clock cycle','Programs must be rewired by hand for each new task'],0],  # new CF: von Neumann
  ['B','C Programming','What is the output?\n#include<stdio.h>\nint main(){\n  int i=1;\n  printf("%d %d %d", i, i++, ++i);\n  return 0;\n}',['1 1 3','3 2 3','Undefined Behaviour','1 2 3'],2],
  ['B','C Programming','What is the output?\nvoid f(int a[]){\n  a[0]=100;\n}\nmain(){\n  int arr[]={1,2,3};\n  f(arr);\n  printf("%d",arr[0]);\n}',['1','100','Error','Garbage'],1],
  ['B','C Programming','What does the following macro do?\n#define SWAP(a,b) {int t=a; a=b; b=t;}',['Swaps two variables using a macro','Swaps two pointers','Causes undefined behaviour','Fails to compile'],0],
  ['B','C Programming','What is the output?\nint x=5;\nprintf("%d", x<<2);',['10','15','20','25'],2],
  ['B','C Programming','What is the output?\nchar *p="Hello";\np[0]=\'h\';\nprintf("%s",p);',['Hello','hello','Undefined Behaviour / Segfault','Error'],2],
  ['B','C Programming','What is the output?\nint a=10,b=5;\nprintf("%d",a^b);',['5','10','15','3'],2],
  ['B','C Programming','How many bytes does int arr[5] occupy on a 32-bit system?',['5','10','20','40'],2],
  ['B','C Programming','What is the output?\nvoid fun(int *ptr){\n  ptr=ptr+1;\n}\nmain(){\n  int a=10;\n  fun(&a);\n  printf("%d",a);\n}',['10','11','Garbage','Error'],0],
  ['B','C Programming','Which function is used to dynamically allocate memory and initialize it to zero?',['malloc','calloc','realloc','alloc'],1],
  ['B','C Programming','What is the output?\nint x=10;\nif(x=0)\n  printf("Zero");\nelse\n  printf("Non-zero");',['Zero','Non-zero','Error','Undefined'],1],
  ['B','Data Structures','What is the time complexity of finding the kth smallest element in a balanced BST?',['O(1)','O(k)','O(log n)','O(n)'],1],
  ['B','Data Structures','In an AVL tree, the balance factor of a node can be:',['−2, −1, 0, 1, 2','−1, 0, 1','0, 1','−1, 0'],1],
  ['B','Data Structures','Which of the following is NOT a property of a B+ tree?',['All data is stored in leaf nodes','Leaf nodes are linked','Internal nodes store only keys','Root can have only one child'],3],
  ['B','Data Structures','What is the time complexity of Bellman-Ford algorithm?',['O(V+E)','O(V*E)','O(V^2)','O(E log V)'],1],
  ['B','Data Structures','In dynamic programming, overlapping subproblems means:',['Subproblems share no solutions','Same subproblems are solved multiple times','Each subproblem is unique','Problems cannot be divided'],1],
  ['B','Data Structures','What is the worst-case time complexity of heapsort?',['O(n^2)','O(n log n)','O(n)','O(log n)'],1],
  ['B','Data Structures','The number of edges in a complete graph of n vertices is:',['n(n-1)','n(n-1)/2','n^2','n(n+1)/2'],1],
  ['B','Data Structures','Which of the following sorting algorithms is NOT comparison-based?',['Merge Sort','Quick Sort','Counting Sort','Heap Sort'],2],
  ['B','OOP in C++','What is the output?\nclass A{\npublic:\n  A(){cout<<"A";}\n  ~A(){cout<<"~A";}\n};\nint main(){\n  A obj;\n  return 0;\n}',['A','~A','A~A','Error'],2],
  ['B','OOP in C++','Which type of polymorphism is resolved at compile time?',['Runtime polymorphism','Dynamic binding','Compile-time polymorphism','Late binding'],2],
  ['B','OOP in C++','What is the purpose of a virtual destructor?',['To prevent object creation','To ensure derived class destructor is called via base pointer','To overload destructors','To make class abstract'],1],
  ['B','OOP in C++','Can constructors be virtual in C++?',['Yes','No','Only in abstract classes','Only with inheritance'],1],
  ['B','OOP in C++','What does the "friend" keyword do in C++?',['Makes a class inherit another','Grants external function access to private members','Creates a virtual function','Overloads operators'],1],
  ['B','OOP in C++','STL stands for:',['Standard Template Library','Static Type Library','System Template Library','Structured Type Library'],0],
  ['B','OOP in C++','Which concept does the following demonstrate?\nvoid draw(Shape *s) { s->render(); }',['Encapsulation','Runtime polymorphism','Compile-time polymorphism','Abstraction'],1],
  ['B','OOP in C++','What is the output of sizeof on a class with no data members?',['0','1','4','Compiler dependent'],1],
  ['B','Operating Systems','What is the purpose of the Translation Lookaside Buffer (TLB)?',['Store page tables','Speed up virtual-to-physical address translation','Cache disk data','Handle interrupts'],1],
  ['B','Operating Systems','What is the difference between paging and segmentation?',['Paging divides into fixed-size pages; segmentation into variable-size logical segments','Paging uses variable-size blocks; segmentation uses fixed','Both are the same','Segmentation is for virtual memory only'],0],
  ['B','Operating Systems','Which of the following conditions is NOT one of the four Coffman conditions for deadlock?',['Mutual Exclusion','Hold and Wait','Starvation','Circular Wait'],2],
  ['B','Operating Systems','In round-robin scheduling, what happens if a process needs burst time less than the time quantum?',['It waits for the full quantum','It releases CPU voluntarily when done','It is preempted after q time','It is sent to blocked state'],1],
  ['B','Operating Systems','What is the role of the page table in an OS?',['Store actual data pages','Map virtual addresses to physical addresses','Schedule processes','Manage disk I/O'],1],
  ['B','Operating Systems','Which system call is used to create a new process in UNIX/Linux?',['exec()','spawn()','fork()','create()'],2],
  ['B','Operating Systems','What is a race condition?',['Two processes running at same speed','Outcome depends on timing of concurrent operations','A process running faster than expected','An OS scheduling error'],1],
  ['B','Networking','What is the difference between TCP and UDP?',['TCP is connectionless, UDP is connection-oriented','TCP provides reliable delivery; UDP does not guarantee delivery','UDP is slower than TCP','TCP is used for streaming, UDP for web browsing'],1],
  ['B','Networking','Which protocol is used for secure web communication?',['HTTP','FTP','HTTPS/TLS','SMTP'],2],
  ['B','Networking','What is the size of an IPv6 address?',['32 bits','64 bits','128 bits','256 bits'],2],
  ['B','Networking','In a /28 subnet, how many usable host addresses are available?',['14','16','30','12'],0],
  ['B','Networking','Which device operates at the Network layer of OSI?',['Hub','Switch','Router','Bridge'],2],
  ['B','Big Data & AI Basics','In Hadoop, what is the role of YARN?',['Store data in HDFS','Provide SQL queries over Hadoop','Cluster resource management and job scheduling','Data replication across nodes'],2],
  ['B','Big Data & AI Basics','Spark RDD stands for:',['Reliable Distributed Dataset','Resilient Distributed Dataset','Replicated Data Directory','Remote Data Descriptor'],1],
  ['B','Big Data & AI Basics','Which of the following is a Spark transformation (not an action)?',['collect()','count()','map()','save()'],2],
  ['B','Big Data & AI Basics','The "bias-variance tradeoff" in machine learning refers to:',['A tradeoff between number of features and dataset size','The balance between underfitting (high bias) and overfitting (high variance)','A CPU vs memory optimization','A tradeoff between accuracy and training speed'],1],
  ['B','Big Data & AI Basics','K-Means clustering is an example of which type of learning?',['Supervised Learning','Unsupervised Learning','Reinforcement Learning','Semi-supervised Learning'],1],
  ['B','Big Data & AI Basics','Which metric is most appropriate for evaluating a classifier on an imbalanced dataset?',['Accuracy','Mean Squared Error','F1-Score','R-squared'],2],
  ['B','Big Data & AI Basics','TF-IDF in NLP stands for:',['Term Frequency-Inverse Document Frequency','Total Features-Integrated Data Format','Token Filter-Index Distance Function','Text Frequency-Inverse Density Factor'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    char c = \'A\';\n    printf("%c%d", c + 2, c + 2);\n    return 0;\n}',['C67','C2','A2','6767'],0],  # new: char arithmetic
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[5] = {1, 2, 3};\n    printf("%d %d", a[3], a[4]);\n    return 0;\n}',['0 0','3 3','Garbage values','Compilation error'],0],  # new: partial initialisation
  ['B','Data Structures','In which case does a singly linked list beat an array?',['Inserting in the middle once the position is known','Accessing the element at a given index','Using less memory per stored element','Making good use of cache locality'],0],  # new: list versus array
  ['B','Data Structures','What is the minimum number of nodes in an AVL tree of height 3?',['7','8','11','15'],0],  # new: AVL minimum nodes
  ['B','Data Structures','A complete binary tree is stored in an array with the root at index 0.\nThe left child of the node at index i sits at which index?',['2i + 1','2i','2i + 2','i / 2'],0],  # new: heap indexing
  ['C','Digital Electronics','The output of a NAND gate is LOW only when:',['All inputs are LOW','Any input is HIGH','All inputs are HIGH','Any input is LOW'],2],
  ['C','Digital Electronics','Minimum number of 2-input NAND gates required to implement a 2-input AND gate:',['1','2','3','4'],1],
  ['C','Digital Electronics','The K-map of F = AB + A\'B simplifies to:',['A','B','A+B','AB'],1],
  ['C','Digital Electronics','A D flip-flop is used to:',['Amplify digital signals','Store 1 bit of data','Add two binary numbers','Multiply binary values'],1],
  ['C','Digital Electronics','A 4-to-1 multiplexer requires how many select lines?',['1','2','3','4'],1],
  ['C','Digital Electronics','XOR of any variable A with 1 gives:',["A","A'","0","1"],1],
  ['C','Digital Electronics','The Gray code representation of decimal 5 is:',['0101','0111','0110','1000'],1],
  ['C','Digital Electronics','An SR latch with S=1, R=1 results in:',['Set state','Reset state','No change','Forbidden/Invalid state'],3],
  ['C','Digital Electronics','A full adder accepts how many inputs?',['1','2','3','4'],2],
  ['C','Digital Electronics','Propagation delay in a logic gate refers to:',['Power consumed by the gate','Time for output to respond after input changes','Voltage level at output','Number of gates in series'],1],
  ['C','8085 Microprocessor','The 8085 microprocessor has a data bus width of:',['4 bits','8 bits','16 bits','32 bits'],1],
  ['C','8085 Microprocessor','Which instruction loads the accumulator directly from a memory address in 8085?',['MOV A,M','LDA addr','MVI A,data','IN port'],1],
  ['C','8085 Microprocessor','The program counter (PC) in 8085 is:',['8-bit register','12-bit register','16-bit register','32-bit register'],2],
  ['C','8085 Microprocessor','In 8085, the TRAP interrupt is:',['Maskable and edge-triggered','Non-maskable and highest priority vectored interrupt','Software interrupt only','Maskable and level-triggered'],1],
  ['C','8085 Microprocessor','The SID and SOD pins of 8085 are used for:',['Interrupt acknowledge','Serial data input/output','Status signals','Power supply'],1],
  ['C','8085 Microprocessor','8085 has how many general-purpose 8-bit registers?',['4','5','6','8'],2],
  ['C','8085 Microprocessor','In 8085, the instruction RNZ stands for:',['Return if Zero','Return if Not Zero','Reset if Non-Zero','Read Non-Zero'],1],
  ['C','8085 Microprocessor','The stack pointer (SP) in 8085 always points to:',['Bottom of the stack','Top of the stack (last pushed byte)','Next empty location in stack','Middle of the stack'],1],
  ['C','8086 Microprocessor','The 8086 microprocessor has an internal data bus width of:',['8 bits','12 bits','16 bits','32 bits'],2],
  ['C','8086 Microprocessor','Physical address in 8086 is calculated as:',['Segment + Offset','Segment × 16 + Offset','Segment × 8 + Offset','Segment × 4 + Offset'],1],
  ['C','8086 Microprocessor','How many segment registers does the 8086 have?',['2','3','4','6'],2],
  ['C','8086 Microprocessor','Which addressing mode in 8086 uses a base register plus a displacement?',['Immediate','Register','Based (Register Indirect with displacement)','Indexed'],2],
  ['C','8086 Microprocessor','The 8086 instruction set follows which architecture?',['RISC','CISC','VLIW','Harvard'],1],
  ['C','Embedded C','The "volatile" keyword in embedded C tells the compiler:',['The variable is a constant','Do not optimize reads/writes; variable may change outside program control','The variable is in ROM','The variable is shared between functions'],1],
  ['C','Embedded C','GPIO stands for:',['General Purpose Input/Output','Global Process I/O','Graphical Processing Interface Output','Generic Peripheral I/O'],0],
  ['C','Embedded C','A watchdog timer in an embedded system is primarily used to:',['Measure elapsed time','Generate PWM signals','Reset the system if software hangs or enters an infinite loop','Synchronize serial communication'],2],
  ['C','Embedded C','PWM (Pulse Width Modulation) is commonly used to:',['Measure temperature','Control motor speed and LED brightness by varying duty cycle','Store data in EEPROM','Communicate over I2C'],1],
  ['C','Embedded C','To set bit 3 of variable x without affecting other bits, the correct C expression is:',['x = x | 3','x = x | (1 << 3)','x = x & (1 << 3)','x = x ^ 3'],1],
  ['C','Embedded C','To clear bit 5 of variable x without affecting other bits, use:',['x = x & ~(1 << 5)','x = x | (1 << 5)','x = x ^ (1 << 5)','x = x – (1 << 5)'],0],
  ['C','Embedded C','In embedded C, a memory-mapped register is typically declared as:',['int reg = 0x40020000;','#define REG 0x40020000','volatile uint32_t *reg = (volatile uint32_t*)0x40020000;','static int *reg;'],2],
  ['C','Embedded C','An ISR (Interrupt Service Routine) should generally:',['Perform lengthy computations','Be as short and fast as possible','Call blocking functions','Disable all interrupts permanently'],1],
  ['C','RTOS','RTOS stands for:',['Real-Time Operating System','Remote Terminal Operating System','Rapid Task Operating System','Run-Time Object System'],0],
  ['C','RTOS','In an RTOS, a task with higher priority:',['Always waits for lower-priority tasks','Preempts lower-priority tasks when it becomes ready','Shares equal time with all tasks','Cannot access shared resources'],1],
  ['C','RTOS','A mutex in RTOS is used to:',['Send messages between tasks','Provide mutual exclusion to protect shared resources','Create new tasks','Measure task execution time'],1],
  ['C','RTOS','Context switching in an RTOS refers to:',['Switching between different CPUs','Saving the state of the current task and restoring the state of the next task','Switching communication protocols','Changing the clock frequency'],1],
  ['C','RTOS','Which of the following is a symptom of priority inversion?',['High-priority task runs faster','High-priority task is blocked by a low-priority task holding a shared resource','All tasks run at equal priority','CPU becomes idle'],1],
  ['C','ARM Architecture','ARM stands for:',['Automatic Register Machine','Advanced RISC Machine','Asynchronous RAM Module','Application Runtime Memory'],1],
  ['C','ARM Architecture','ARM processors are based on which ISA?',['CISC','RISC','VLIW','EPIC'],1],
  ['C','ARM Architecture','The Thumb instruction set on ARM uses:',['32-bit instructions only','16-bit compressed instructions for smaller code size','64-bit instructions','Variable-length instructions'],1],
  ['C','ARM Architecture','ARM Cortex-M series is primarily targeted for:',['Server computing','Microcontrollers and embedded systems','Desktop processors','GPU processing'],1],
  ['C','ARM Architecture','The LDR instruction in ARM assembly is used to:',['Store a register value to memory','Load a value from memory into a register','Perform logical AND','Branch to a subroutine'],1],
  ['C','Serial Interfaces','The I2C protocol uses how many signal wires (excluding power)?',['1','2','3','4'],1],
  ['C','Serial Interfaces','SPI (Serial Peripheral Interface) supports which communication mode?',['Half-duplex only','Asynchronous only','Full-duplex synchronous','Asynchronous serial'],2],
  ['C','Serial Interfaces','UART stands for:',['Universal Asynchronous Receiver-Transmitter','Unified Addressable Register Transfer','Universal Address Routing Table','Unified Asynchronous RAM Transfer'],0],
  ['C','Serial Interfaces','The CAN (Controller Area Network) bus is primarily used in:',['Consumer electronics','Automotive and industrial embedded systems','Wireless sensor networks','Cloud computing infrastructure'],1],
  ['C','Serial Interfaces','Which serial protocol uses a Master-Slave architecture with chip-select (CS) lines for each slave?',['I2C','UART','SPI','RS-232'],2],
  ['C','IoT Basics','An actuator in an IoT system is a device that:',['Senses physical parameters','Converts electrical signals into physical actions (motion, heat, light)','Stores sensor data','Provides wireless connectivity'],1],
  ['C','IoT Basics','MQTT protocol is best described as:',['A file transfer protocol','A lightweight publish-subscribe messaging protocol designed for IoT','A video streaming protocol','A database query language'],1],
  ['C','IoT Basics','OTA (Over-The-Air) update in embedded/IoT systems means:',['Updating firmware/software wirelessly without physical access to the device','Sending data over the air','Connecting sensors via Bluetooth','Broadcasting sensor data'],0],
  ['C','IoT Basics','Which of the following wireless protocols is most commonly used for short-range, low-power IoT communication?',['Wi-Fi 6','4G LTE','Zigbee / Bluetooth Low Energy (BLE)','Ethernet'],2],
]

# ================================================================
#  SET 4 — Advanced (100 questions, Sections A+B)
#  Previously lived only inside index.html and was scraped back out on
#  every run; now a first-class data set like all the others.
# ================================================================
s4_data = [
  ['A','English – Vocabulary','Choose the SYNONYM of the word: METICULOUS',['Careless','Thorough','Hasty','Vague'],1],
  ['A','English – Vocabulary','Choose the SYNONYM of the word: ABATE',['Increase','Subside','Continue','Strengthen'],1],
  ['A','English – Idioms','Meaning of the idiom: \'To cut corners\'.',['To turn sharply','To do something in the cheapest or easiest way','To get lost','To win easily'],1],
  ['A','English – Vocabulary','One-word substitution: A list of items to be discussed at a meeting.',['Minutes','Agenda','Memo','Schedule'],1],
  ['A','English – Grammar','Fill in the blank: No sooner had he arrived ____ it started raining.',['when','than','then','that'],1],
  ['A','English – Grammar','Fill in the blank: I wish I ____ taller.',['am','was','were','will be'],2],
  ['A','English – Error Spotting','Identify the part with the error:\n\'Each of the boys (A) / have submitted (B) / their assignment (C) / on time (D).\'',['Part A','Part B','Part C','Part D'],1],
  ['A','English – Error Spotting','Identify the part with the error:\n\'She is more cleverer (A) / than her (B) / younger sister (C) / in mathematics (D).\'',['Part A','Part B','Part C','Part D'],0],
  ['A','English – Vocabulary','Fill in the blank: The lawyer presented ____ evidence that convinced the jury.',['trivial','compelling','dubious','scanty'],1],
  ['A','English – Para-jumble','Arrange to form a meaningful sentence:\n(P) the entire city  (Q) within hours  (R) the flood had submerged  (S) of heavy rain.',['QSRP','RPQS','QSPR','RQSP'],0],
  ['A','English – Para-jumble','Arrange to form a meaningful sentence:\n(P) before making  (Q) all the options  (R) a final decision  (S) consider carefully.',['SQPR','SPQR','QSPR','SQRP'],0],
  ['A','English – Comprehension','Read the passage: \'The new software reduced processing time, but its high cost deterred many small businesses from adopting it.\'\nWhat can be inferred?',['It was cheap and widely adopted','It was efficient but too costly for many small businesses','Small businesses preferred it','It increased processing time'],1],
  ['A','English – Grammar','Fill in the blank: He was accused ____ stealing the documents.',['for','of','with','about'],1],
  ['A','Quantitative Aptitude','A train running at 54 km/h crosses a 250 m long bridge in 25 seconds.\nThe length of the train is:',['100 m','125 m','150 m','175 m'],1],
  ['A','Quantitative Aptitude','The average age of 5 members is 30 years. A new member joins and the average becomes 28 years.\nThe age of the new member is:',['16 years','18 years','20 years','22 years'],1],
  ['A','Quantitative Aptitude','An article is sold at 15% profit. Had it been bought at 20% less and sold for Rs.36 less, the gain would have been 25%.\nThe cost price is:',['Rs.200','Rs.240','Rs.250','Rs.300'],1],
  ['A','Quantitative Aptitude','Two numbers are in the ratio 5:8. If 9 is added to each, the ratio becomes 8:11.\nThe smaller number is:',['15','24','20','30'],0],
  ['A','Quantitative Aptitude','A sum amounts to Rs.1323 in 2 years at 5% per annum compound interest.\nThe principal is:',['Rs.1100','Rs.1200','Rs.1250','Rs.1300'],1],
  ['A','Quantitative Aptitude','Pipe A fills a tank in 6 hours and pipe B in 8 hours. They are opened alternately for one hour each, starting with A.\nThe tank is full in:',['6¾ hours','7 hours','6½ hours','6 hours'],0],
  ['A','Quantitative Aptitude','A boat covers 16 km downstream in 2 hours and the same distance upstream in 4 hours.\nThe speed of the stream is:',['1 km/h','2 km/h','3 km/h','4 km/h'],1],
  ['A','Quantitative Aptitude','The simple interest on a sum for 3 years at 8% per annum is Rs.1200.\nThe compound interest on the same sum at the same rate for 2 years is:',['Rs.800','Rs.832','Rs.840','Rs.820'],1],
  ['A','Quantitative Aptitude','35% of a number exceeds 20% of the same number by 45.\nThe number is:',['250','300','350','400'],1],
  ['A','Quantitative Aptitude','The sum of four consecutive odd numbers is 80.\nThe smallest of them is:',['15','17','19','21'],1],
  ['A','Quantitative Aptitude','In how many ways can 4 boys and 3 girls sit in a row such that all the girls sit together?',['720','144','5040','120'],0],
  ['A','Quantitative Aptitude','A and B can do a work in 12 days, B and C in 15 days, and A and C in 20 days.\nAll three together can do it in:',['8 days','10 days','12 days','15 days'],1],
  ['A','Quantitative Aptitude','A bag contains 3 white, 4 black and 5 red balls. One ball is drawn at random.\nThe probability that it is NOT red is:',['5/12','7/12','1/2','1/3'],1],
  ['A','Reasoning – Syllogism','Statements: All cups are plates. Some plates are spoons.\nConclusions:\n  I.  Some cups are spoons.\n  II. Some plates are cups.\nWhich conclusion(s) follow?',['Only I follows','Only II follows','Both I and II follow','Neither follows'],1],
  ['A','Reasoning – Syllogism','Statements: All metals are shiny. All shiny things are expensive.\nConclusions:\n  I.  All metals are expensive.\n  II. Some expensive things are metals.\nWhich conclusion(s) follow?',['Only I follows','Only II follows','Both I and II follow','Neither follows'],2],
  ['A','Reasoning – Syllogism','Statements: Some books are pens. No pen is a pencil.\nConclusions:\n  I.  Some books are not pencils.\n  II. No book is a pencil.\nWhich conclusion(s) follow?',['Only I follows','Only II follows','Both I and II follow','Neither follows'],0],
  ['A','Reasoning – Seating Arrangement','Six people J, K, L, M, N and O sit in a row (left to right).\nK is at the extreme left end and L at the extreme right end.\nM is immediately to the right of K.\nO is immediately to the left of J.\nN is immediately to the right of J.\n\nWho sits to the immediate left of N?',['J','O','L','M'],0],
  ['A','Reasoning – Seating Arrangement','[Same arrangement: K, M, O, J, N, L]\n\nHow many persons sit between M and N?',['1','2','3','4'],1],
  ['A','Reasoning – Seating Arrangement','[Same arrangement: K, M, O, J, N, L]\n\nWho are the immediate neighbours of O?',['M and J','K and J','M and N','J and N'],0],
  ['A','Reasoning – Coding','In a certain code, TIGER is written as UJHFS.\nHow is LION written in that code?',['MJPO','MKPO','MJQO','NJPO'],0],
  ['A','Reasoning – Number Series','Find the next number in the series: 5, 11, 23, 47, ?',['95','94','96','93'],0],
  ['A','Reasoning – Analogy','Find the missing term: 3 : 11 :: 5 : ?',['25','27','26','23'],1],
  ['A','Reasoning – Odd One Out','Find the odd one out: 8, 27, 64, 100.',['8','27','64','100'],3],
  ['A','Reasoning – Blood Relations','Q is the sister of R. R is the son of S. S is the wife of T.\nHow is Q related to T?',['Son','Daughter','Wife','Sister'],1],
  ['A','Reasoning – Direction Sense','Starting from a point, Ravi walks 5 km South, turns left and walks 3 km, then turns left again and walks 5 km.\nHow far and in which direction is he from the starting point?',['3 km East','5 km East','3 km West','8 km East'],0],
  ['A','Computer Fundamentals & Concepts of Programming','The binary equivalent of decimal 45 is:',['101101','101011','110101','101110'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The 1\'s complement of the binary number 10110010 is:',['01001101','01001110','10110011','01001100'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','How many bytes are there in 2 KB?',['2000','2048','1024','4096'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The decimal value of the octal number 17 is:',['15','17','23','13'],0],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Which logic gate gives an output of 1 only when both inputs are 1?',['OR','AND','NOT','XOR'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','The Boolean expression  A + A\'.B  simplifies to:',['A','A + B','B','A.B'],1],  # moved to Section A: official syllabus
  ['A','Computer Fundamentals & Concepts of Programming','Convert the hexadecimal number FF to decimal, then add 1. What is the result in hex?',['100','FF','10','1F'],0],  # new CF: hexadecimal carry
  ['A','Computer Fundamentals & Concepts of Programming','How many megabytes are there in 1 gigabyte?',['1024','1000','512','2048'],0],  # new CF: storage units
  ['A','Computer Fundamentals & Concepts of Programming','What is the BCD representation of the decimal number 29?',['0010 1001','0001 1101','1110 1001','0010 1011'],0],  # new CF: BCD
  ['A','Computer Fundamentals & Concepts of Programming','What is the purpose of a parity bit?',['To detect single-bit errors in transmitted data','To correct any number of errors automatically','To compress the data before sending it','To encrypt the data before sending it'],0],  # new CF: parity bit
  ['A','Computer Fundamentals & Concepts of Programming','What is the difference between a syntax error and a logical error?',['A syntax error stops compilation; a logical error compiles but gives wrong results','A syntax error only appears at run time, a logical error at compile time','A logical error stops compilation; a syntax error does not','There is no difference; the two terms mean the same thing'],0],  # new CF: syntax versus logical error
  ['A','Computer Fundamentals & Concepts of Programming','Where is the bootstrap loader normally stored?',['In ROM','In RAM','On the hard disk','In cache memory'],0],  # new CF: booting
  ['B','C Programming','What is the output of the following code?\n\nint a=10, b=20;\na = a+b;\nb = a-b;\na = a-b;\nprintf("%d %d", a, b);',['10 20','20 10','30 10','10 30'],1],
  ['B','C Programming','What is the output of the following code?\n\nint x = 5;\nprintf("%d", x == 5 ? 10 : 20);',['5','10','20','Compilation error'],1],
  ['B','C Programming','What is the output of the following code?\n\nint i = 1;\nwhile(i <= 3)\n    printf("%d", i++);',['123','1234','111','122'],0],
  ['B','C Programming','What is the output of the following code?\n\nchar c = \'A\';\nprintf("%d", c);',['65','97','0','A'],0],
  ['B','C Programming','What is the output of the following code?\n\nint arr[3] = {10, 20, 30};\nprintf("%d", *arr + 1);',['11','20','21','10'],0],
  ['B','C Programming','What is the output of the following code?\n\nint x = 5, y = 10;\nprintf("%d", x & y);',['0','5','10','15'],0],
  ['B','C Programming','What is the output of the following code? (assume sizeof(int) = 4)\n\nint n = 0;\nprintf("%d %d", sizeof(n++), n);',['4 1','4 0','8 0','4 (garbage)'],1],
  ['B','C Programming','What is the output of the following code?\n\nint a = 1;\nif(a = 5)\n    printf("True");\nelse\n    printf("False");',['True','False','5','Compilation error'],0],
  ['B','C Programming','Which storage class makes a local variable retain its value between function calls?',['auto','static','register','extern'],1],
  ['B','C Programming','What is the output of the following code?\n\nprintf("%d", 5 + 3 % 2);',['4','6','0','1'],1],
  ['B','C Programming','What is the output of the following code?\n\nint x = 10;\nprintf("%d", x << 2);',['20','40','12','80'],1],
  ['B','C Programming','The declaration  int (*p)[5];  means p is:',['An array of 5 pointers to int','A pointer to an array of 5 ints','A function pointer','A pointer to int'],1],
  ['B','Data Structures','Evaluate the prefix expression:  + * 2 3 4',['10','14','9','20'],0],
  ['B','Data Structures','Approximately how many comparisons does binary search need in the worst case for 15 sorted elements?',['4','8','15','1'],0],
  ['B','Data Structures','The height of a complete binary tree with 7 nodes (root at height 0) is:',['2','3','7','1'],0],
  ['B','Data Structures','In which binary-tree traversal is the root node visited LAST?',['Preorder','Inorder','Postorder','Level-order'],2],
  ['B','Data Structures','Which data structure is best suited for implementing a priority queue?',['Stack','Queue','Heap','Plain array'],2],
  ['B','Data Structures','The worst-case time complexity of Bubble Sort is:',['O(n)','O(n log n)','O(n²)','O(log n)'],2],
  ['B','Data Structures','With a good hash function, the average-case time complexity of search in a hash table is:',['O(1)','O(n)','O(log n)','O(n²)'],0],
  ['B','Data Structures','How many pointer fields does a node in a doubly linked list typically have?',['1','2','3','0'],1],
  ['B','Data Structures','The maximum number of nodes in a binary tree of height h (root at height 0) is:',['2^h','2^(h+1) − 1','2h','h²'],1],
  ['B','Data Structures','Which binary-tree traversal uses a QUEUE in its standard implementation?',['Inorder','Preorder','Postorder','Level-order'],3],
  ['B','OOP Concepts','Which feature lets the same function call behave differently depending on the object, decided at run time?',['Function overloading','Function overriding (runtime polymorphism)','Encapsulation','Templates'],1],
  ['B','OOP Concepts','A class member declared \'protected\' is accessible:',['Only within the same class','Within the class and its derived classes','Everywhere in the program','Nowhere'],1],
  ['B','OOP Concepts','In inheritance, the order of constructor execution is:',['Derived class first, then base class','Base class first, then derived class','Only the derived constructor runs','Only the base constructor runs'],1],
  ['B','OOP Concepts','Which of the following operators CANNOT be overloaded in C++?',['+ (plus)','[] (subscript)',':: (scope resolution)','() (function call)'],2],
  ['B','OOP Concepts','A friend function of a class:',['Is a member function of the class','Can access the class\'s private members but is not a member','Must be virtual','Is inherited by derived classes'],1],
  ['B','OOP Concepts','Templates in C++ primarily support which concept?',['Inheritance','Generic programming','Encapsulation','Runtime polymorphism'],1],
  ['B','OOP Concepts','If a class declares all its constructors as private, then:',['Objects cannot be created from outside the class','The class becomes abstract','The class cannot have data members','The class must be a template'],0],
  ['B','Operating Systems','Which of the following is NOT an operating system?',['Linux','Windows','Oracle','macOS'],2],
  ['B','Operating Systems','The total time taken from the submission of a process to its completion is called:',['Waiting time','Response time','Turnaround time','Burst time'],2],
  ['B','Operating Systems','Under Round Robin (time quantum = 2), processes P1 (burst 4) and P2 (burst 2) both arrive at time 0 (order: P1 then P2).\nAt what time does P2 complete?',['4','6','2','8'],0],
  ['B','Operating Systems','The \'convoy effect\', where short processes are stuck waiting behind a long one, is most associated with which scheduling algorithm?',['FCFS','SJF','Round Robin','Priority'],0],
  ['B','Operating Systems','In a paging system, the page table maps:',['Physical addresses to logical addresses','Logical page numbers to physical frame numbers','Files to disk blocks','Processes to CPUs'],1],
  ['B','Operating Systems','A semaphore initialized to 1 and used to enforce mutual exclusion is called a:',['Counting semaphore','Mutex (binary semaphore)','Monitor','Spinlock'],1],
  ['B','Operating Systems','If the logical address space is 2¹⁶ bytes and the page size is 2¹⁰ bytes, how many pages are there?',['32','64','128','16'],1],
  ['B','Operating Systems','Which necessary condition for deadlock means a resource cannot be forcibly removed from a process holding it?',['Mutual exclusion','Hold and wait','No preemption','Circular wait'],2],
  ['B','Operating Systems','First-fit, best-fit, and worst-fit are strategies used in:',['CPU scheduling','Page replacement','Memory allocation','Disk scheduling'],2],
  ['B','Operating Systems','Which disk-scheduling algorithm services the request CLOSEST to the current head position first?',['FCFS','SSTF','SCAN','C-SCAN'],1],
  ['B','Operating Systems','A process that has completed execution but still has an entry in the process table is called a:',['Orphan process','Zombie process','Daemon process','Suspended process'],1],
  ['B','Networking','Which OSI layer is responsible for end-to-end reliable delivery and flow control?',['Network layer','Transport layer','Session layer','Data Link layer'],1],
  ['B','Networking','Which protocol is used to transfer email between mail servers?',['SMTP','POP3','FTP','SNMP'],0],
  ['B','Networking','How many bits are there in a MAC address?',['32','48','64','128'],1],
  ['B','Networking','Which class of IPv4 address has the default subnet mask 255.255.0.0?',['Class A','Class B','Class C','Class D'],1],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass A { public: ~A() { cout << "A"; } };\nclass B : public A { public: ~B() { cout << "B"; } };\nint main() { { B b; } return 0; }',['BA','AB','B','A'],0],  # new: destructor order
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass P {\npublic:\n    void greet(int x)    { cout << "i"; }\n    void greet(double x) { cout << "d"; }\n};\nint main() { P p; p.greet(5); p.greet(5.0); return 0; }',['id','ii','dd','Compilation error: ambiguous call'],0],  # new: function overloading
  ['B','Data Structures','Which data structure is used for breadth-first traversal of a graph?',['Queue','Stack','Priority queue','Binary search tree'],0],  # new: BFS queue
  ['B','Basics of Big Data & AI','Which of the following best describes supervised learning?',['The model learns from data already labelled with the correct answers','The model finds structure in data with no labels at all','The model learns by trial and error from rewards','The model is given the rules directly by a programmer'],0],  # new: supervised learning
  ['B','Basics of Big Data & AI','In the MapReduce model, what does the reduce step do?',['It aggregates the values that share a key into a result','It splits the input file into fixed-size blocks','It assigns each task to a node in the cluster','It replicates each block across the cluster'],0],  # new: MapReduce
  ['B','Basics of Big Data & AI','What does overfitting mean?',['The model fits the training data closely but generalises poorly to new data','The model is too simple to capture the pattern in the data','The training data set is larger than the available memory','The model takes too long to train'],0],  # new: overfitting
]

# ================================================================
#  SET 5 — Advanced (100 questions, Sections A+B)
#  Source: CCAT 2026 Mock SET 2 PDF (Mohd Wamique)
# ================================================================
s5_data = [
  ['A','Quantitative Aptitude','A shopkeeper sells an article at a loss of 10%. Had he sold it for Rs.45 more, he would have gained 5%. Find the cost price.',['Rs.350','Rs.300','Rs.250','Rs.400'],1],
  ['A','Quantitative Aptitude','The ratio of two numbers is 3:5 and their HCF is 8. Find their LCM.',['24','120','40','60'],1],
  ['A','Quantitative Aptitude','A sum of Rs.6,000 is invested at 5% per annum compound interest. What is the amount after 2 years?',['Rs.6,615','Rs.6,600','Rs.6,500','Rs.6,630'],0],
  ['A','Quantitative Aptitude','If 8 men can complete a work in 12 days, how many days will 6 men take to complete the same work?',['9 days','16 days','18 days','14 days'],1],
  ['A','Quantitative Aptitude','A car covers 240 km at a uniform speed. If the speed had been 20 km/h more, it would have taken 2 hours less. Find the original speed.',['30 km/h','48 km/h','60 km/h','40 km/h'],3],
  ['A','Quantitative Aptitude','The simple interest on a sum is 1/9 of the principal, and the number of years equals the rate percent per annum. Find the rate percent.',['9%','5%','3%','3 1/3%'],3],
  ['A','Quantitative Aptitude','What is the average of the first 10 odd natural numbers?',['11','19','9','10'],3],
  ['A','Quantitative Aptitude','A number is increased by 20% and then decreased by 20%. What is the net change?',['4% decrease','No change','4% increase','2% decrease'],0],
  ['A','Quantitative Aptitude','The perimeter of a rectangle is 60 cm and its length is twice its breadth. Find its area.',['180 sq cm','100 sq cm','150 sq cm','200 sq cm'],3],
  ['A','Quantitative Aptitude','In an exam, a student scored 30% and failed by 45 marks. Another scored 50% and got 25 marks more than the pass mark. Find the maximum marks.',['400','350','320','300'],1],
  ['A','Quantitative Aptitude','The product of two consecutive positive even numbers is 168. Find the larger number.',['16','12','13','14'],3],
  ['A','Quantitative Aptitude','A sum amounts to Rs.9,800 in 5 years and Rs.12,005 in 8 years at simple interest. Find the principal.',['Rs.6,125','Rs.6,500','Rs.7,000','Rs.5,000'],0],
  ['A','Quantitative Aptitude','If the radius of a circle is increased by 50%, by what percent does its area increase?',['125%','100%','50%','150%'],0],
  ['A','Reasoning','If "A $ B" means A is the father of B, and "A # B" means A is the sister of B, then what does "P $ Q # R" mean?',['P is the grandfather of R','P is the father of R','P is the uncle of R','P is the brother of R'],1],
  ['A','Reasoning','Find the missing term: 7, 14, 28, 56, ?',['112','98','110','120'],0],
  ['A','Reasoning','Find the odd one out: 3, 5, 7, 9, 11, 13',['9','7','5','11'],0],
  ['A','Reasoning','In a code, CAT = 24 and DOG = 26 (sum of alphabet positions). What is the value of COW?',['41','42','40','38'],0],
  ['A','Reasoning','Pointing to a man, a woman said, "His mother is the only daughter of my mother." How is the woman related to the man?',['Mother','Aunt','Grandmother','Sister'],0],
  ['A','Reasoning','A is taller than B but shorter than C. D is taller than A but shorter than C. Who is the tallest?',['A','C','B','D'],1],
  ['A','Reasoning','Find the next term in the series: AZ, BY, CX, DW, ?',['EV','FV','DV','EW'],0],
  ['A','Reasoning','If today is Wednesday, what day will it be after 100 days?',['Saturday','Thursday','Sunday','Friday'],3],
  ['A','Reasoning','Statements: Some books are pens. All pens are tables.\nConclusions: I. Some books are tables. II. All tables are pens.\nWhich follows?',['Only II follows','Only I follows','Neither follows','Both I and II follow'],1],
  ['A','Reasoning','A man walks 4 km north, then turns east and walks 3 km. How far is he from the starting point?',['7 km','5 km','1 km','6 km'],1],
  ['A','Reasoning','Find the next term: 1, 1, 2, 3, 5, 8, ?',['11','15','13','12'],2],
  ['A','Reasoning','P is the mother of Q. Q is the wife of R. S is the son of R. How is P related to S?',['Mother','Grandmother','Aunt','Sister'],1],
  ['A','English – Reading Comprehension','Read the following passage:\n\nThe Internet of Things (IoT) refers to the network of physical devices embedded with sensors and software that connect and exchange data over the internet. From smart thermostats to wearable fitness trackers, IoT devices collect vast amounts of information to automate tasks and improve efficiency. However, this connectivity also raises serious security concerns. Each connected device is a potential entry point for hackers, and many manufacturers prioritise low cost over strong security. As IoT adoption grows, experts stress that building security into devices from the design stage — rather than adding it later — is essential to protect users\' privacy.\n\n(RC-1) According to the passage, what is the primary purpose of IoT devices?',['To replace the internet entirely','To reduce the cost of manufacturing','To act as entry points for hackers','To collect data and automate tasks to improve efficiency'],3],
  ['A','English – Reading Comprehension','(RC-1) Which security concern does the passage highlight?',['Each connected device can be an entry point for hackers','IoT devices are far too expensive for ordinary users','Manufacturers add too much security to devices','IoT devices cannot connect to the internet at all'],0],
  ['A','English – Reading Comprehension','(RC-1) What do experts recommend, according to the passage?',['Adding security only after a hack occurs','Lowering the cost of devices further','Avoiding all IoT devices completely','Building security into devices from the design stage'],3],
  ['A','English – Reading Comprehension','(RC-1) The word "prioritise" in the passage most nearly means:',['give precedence to','ignore completely','reduce sharply','delay indefinitely'],0],
  ['A','English – Reading Comprehension','Read the following passage:\n\nArtificial intelligence has moved from research labs into everyday life. Recommendation systems suggest what we watch and buy, while language models can draft emails and answer questions. Yet AI is only as good as the data it learns from. If the training data contains biases, the system may reproduce or even amplify them. This is why researchers emphasise the importance of diverse, high-quality datasets and ongoing human oversight. AI is a powerful tool, but it is not a substitute for human judgement.\n\n(RC-2) According to the passage, what determines the quality of an AI system?',['The size of the company that builds it','The speed of the computer','The data it learns from','The number of users it has'],2],
  ['A','English – Reading Comprehension','(RC-2) What problem can arise if the training data is biased?',['The training data will delete itself','The system will simply run slower','The system will refuse to function','The system may reproduce or amplify the biases'],3],
  ['A','English – Reading Comprehension','(RC-2) What is the main message of the passage?',['AI is powerful but still needs good data and human oversight','AI should completely replace human judgement','AI works perfectly even without any data','AI is useless in everyday life'],0],
  ['A','English – Vocabulary','Choose the word most similar in meaning to AMPLIFY.',['Conceal','Ignore','Reduce','Intensify'],3],
  ['A','English – Vocabulary','Choose the word most OPPOSITE in meaning to DIVERSE.',['Uniform','Mixed','Assorted','Varied'],0],
  ['A','English – Grammar','Fill in the blank: "If I ______ rich, I would travel the world."',['were','will be','was','am'],0],
  ['A','English – One-word Substitution','Choose the one word for: "A government by the people, for the people."',['Democracy','Anarchy','Aristocracy','Monarchy'],0],
  ['A','English – Idioms','What does the idiom "once in a blue moon" mean?',['Every month','Only at night','Very rarely','Very frequently'],2],
  ['A','English – Punctuation','Which of the following sentences is correctly punctuated?',['She asked \'Where are you going.\'','She asked, \'Where are you going?\'','She asked \'where are you going\'?','She asked, where are you going?'],1],
  ['A','Computer Fundamentals','Which of the following is an OUTPUT device?',['Mouse','Scanner','Keyboard','Monitor'],3],
  ['A','Computer Fundamentals','Which component is often called the "brain" of the computer?',['RAM','CPU','Hard Disk','Monitor'],1],
  ['A','Computer Fundamentals & Concepts of Programming','Convert the decimal fraction 0.625 to binary.',['0.101','0.110','0.011','0.111'],0],  # new CF: binary fractions
  ['A','Computer Fundamentals & Concepts of Programming','How many bits are there in a nibble?',['4','8','16','2'],0],  # new CF: nibble
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is NOT an input device?',['Plotter','Scanner','Joystick','Light pen'],0],  # new CF: input devices
  ['A','Computer Fundamentals & Concepts of Programming','What is firmware?',['Software stored permanently in ROM on a hardware device','Any program written in a low-level language','The physical circuitry of a computer','A program that is still being tested'],0],  # new CF: firmware
  ['A','Computer Fundamentals & Concepts of Programming','Machine language consists of:',['Binary 0s and 1s','Mnemonics such as MOV and ADD','English-like keywords','Hexadecimal digits only'],0],  # new CF: machine language
  ['A','Computer Fundamentals & Concepts of Programming','How does an interpreter report errors?',['One statement at a time, as it runs','All at once, after reading the whole program','Only after the program finishes','It cannot report errors at all'],0],  # new CF: interpreter errors
  ['A','Computer Fundamentals & Concepts of Programming','What is the purpose of virtual memory?',['To let a program use more address space than the installed RAM','To make the CPU run at a higher clock speed','To store data permanently after power is removed','To replace cache memory entirely'],0],  # new CF: virtual memory
  ['A','Computer Fundamentals & Concepts of Programming','What does the term "word size" mean for a processor?',['The number of bits the CPU handles as a single unit','The number of characters in an instruction name','The size of one disk sector','The maximum length of a variable name'],0],  # new CF: word size
  ['A','Computer Fundamentals & Concepts of Programming','What is a recursive function?',['A function that calls itself','A function that returns no value','A function declared inside another function','A function that runs before main()'],0],  # new CF: recursion
  ['A','Computer Fundamentals & Concepts of Programming','What is the main benefit of modular programming?',['A program is split into independent parts that can be tested and reused separately','The program always runs faster','The source file becomes shorter than the machine code','No comments are needed in the code'],0],  # new CF: modular programming
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 5, b = 2;\n    printf("%d", a & b);\n    return 0;\n}',['0','7','2','1'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int i;\n    for (i = 0; i < 3; i++);\n    printf("%d", i);\n    return 0;\n}',['3','0','It is an infinite loop','2'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    char c = \'A\';\n    printf("%d", c + 1);\n    return 0;\n}',['65','66','Letter B','1'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 10;\n    int *p = &x;\n    *p = *p + 5;\n    printf("%d", x);\n    return 0;\n}',['15','10','Compilation error','5'],0],
  ['B','C Programming','What is the value of the expression 5 << 2 in C?',['10','7','25','20'],3],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int arr[3] = {10, 20, 30};\n    printf("%d", *(arr + 1) + 1);\n    return 0;\n}',['21','30','20','11'],0],
  ['B','C Programming','Which format specifier is used to print an unsigned integer in C?',['%c','%u','%d','%f'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int n = 7;\n    printf("%d", n >> 1);\n    return 0;\n}',['3','14','7','4'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nvoid change(int x) { x = 100; }\nint main() {\n    int a = 50;\n    change(a);\n    printf("%d", a);\n    return 0;\n}',['garbage value','100','50','0'],2],
  ['B','C Programming','What does the "const" qualifier indicate when applied to a variable?',['The variable becomes a constant function','Its value cannot be changed after initialization','The variable becomes global','The variable is stored in ROM'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 1;\n    int b = (a == 1) ? 10 : 20;\n    printf("%d", b);\n    return 0;\n}',['1','10','20','0'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int sum = 0;\n    for (int i = 1; i <= 4; i++)\n        sum += i;\n    printf("%d", sum);\n    return 0;\n}',['6','4','10','9'],2],
  ['B','C Programming','Which header file must be included to use printf() and scanf()?',['stdlib.h','stdio.h','string.h','conio.h'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 3, y = 4;\n    printf("%d", x++ + ++y);\n    return 0;\n}',['8','10','9','7'],0],
  ['B','C Programming','What is the purpose of the "break" statement inside a loop?',['It restarts the loop from the beginning','It exits the loop immediately','It skips the current iteration and continues with the next','It pauses the loop temporarily'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[] = {2, 4, 6, 8};\n    int n = sizeof(a) / sizeof(a[0]);\n    printf("%d", n);\n    return 0;\n}',['16','8','1','4'],3],
  ['B','Data Structures','What is the minimum number of stacks required to implement a queue?',['1','2','4','3'],1],
  ['B','Data Structures','Which of the following is a NON-LINEAR data structure?',['Stack','Queue','Array','Tree'],3],
  ['B','Data Structures','In a singly linked list, deleting the last node (with only the head pointer available) takes:',['O(1)','O(n)','O(n^2)','O(log n)'],1],
  ['B','Data Structures','What is the prefix form of the infix expression (A + B) * C?',['+ A B * C','* A + B C','* + A B C','+ * A B C'],2],
  ['B','Data Structures','A binary tree has 15 nodes. What is its minimum possible height (root at height 0)?',['15','4','7','3'],3],
  ['B','Data Structures','In which depth-first traversal is the root node visited BEFORE its subtrees?',['Postorder','Inorder','Preorder','Reverse inorder'],2],
  ['B','Data Structures','Which combination of data structures implements an efficient O(1) LRU cache?',['A hash map plus a doubly linked list','A simple stack','A binary search tree','A single array'],0],
  ['B','Data Structures','The worst-case time complexity of binary search on a sorted array of n elements is:',['O(1)','O(n)','O(log n)','O(n log n)'],2],
  ['B','Data Structures','A circular linked list is one in which:',['Nodes must be physically stored in a circle in memory','There is no head node at all','The last node points back to the first node','Every node points to itself'],2],
  ['B','Data Structures','In a full binary tree where every internal node has exactly 2 children, if there are n internal nodes, the number of leaf nodes is:',['n - 1','2n','n','n + 1'],3],
  ['B','Data Structures','Which sorting algorithm is stable AND has O(n log n) worst-case time complexity?',['Merge sort','Quick sort','Selection sort','Heap sort'],0],
  ['B','OOP in C++','What is it called when a derived class provides its own implementation of a method already defined in the base class?',['Method overloading','Encapsulation','Data hiding','Method overriding'],3],
  ['B','OOP in C++','How is a pure virtual function declared in C++?',['void func() = 0;','virtual void func() {}','virtual void func() = 0;','pure void func();'],2],
  ['B','OOP in C++','A class that contains at least one pure virtual function is called a/an:',['Friend class','Concrete class','Abstract class','Static class'],2],
  ['B','OOP in C++','Which of the following is NOT one of the core principles of Object-Oriented Programming?',['Inheritance','Pointers','Polymorphism','Encapsulation'],1],
  ['B','OOP in C++','In C++, the "this" pointer:',['Points to the current object that invoked the member function','Is a single static pointer shared by all objects','Points to the next object in memory','Points to the base class object'],0],
  ['B','OOP in C++','When an object of a derived class is created, which constructor runs first?',['Only the derived class constructor runs','Only the base class constructor runs','The derived class constructor, then the base class constructor','The base class constructor, then the derived class constructor'],3],
  ['B','OOP in C++','The ability of different classes to respond to the same function call in their own way is called:',['Encapsulation','Inheritance','Polymorphism','Abstraction'],2],
  ['B','Operating Systems','The technique that allows execution of a program larger than the available physical memory is called:',['Caching','Virtual memory','Spooling','Multiprogramming'],1],
  ['B','Operating Systems','Which of the following is NOT a necessary condition for a deadlock?',['Preemption of resources is allowed','Mutual exclusion','Circular wait','Hold and wait'],0],
  ['B','Operating Systems','In Round Robin scheduling, which parameter most directly affects performance?',['The time quantum (time slice)','The number of CPUs','The process priority number','The burst time only'],0],
  ['B','Operating Systems','A program in execution is called a:',['Process','Program','Function','Thread'],0],
  ['B','Operating Systems','Which memory allocation strategy chooses the smallest free block that is large enough for a process?',['Worst fit','Best fit','Next fit','First fit'],1],
  ['B','Operating Systems','The core part of the operating system that is loaded at boot time and stays resident in memory is the:',['Compiler','Kernel','Shell','Loader'],1],
  ['B','Networking','Which protocol is used to SEND email from a client to a mail server?',['POP3','IMAP','SMTP','HTTP'],2],
  ['B','Networking','In the TCP/IP model, the IP address is used at which layer?',['The Internet (Network) layer','The Link layer','The Transport layer','The Application layer'],0],
  ['B','Networking','How many bits are there in a MAC address?',['64','48','32','16'],1],
  ['B','Networking','Which of the following is a valid PRIVATE IPv4 address range?',['8.8.8.0 to 8.8.8.255','172.0.0.0 to 172.15.255.255','192.168.0.0 to 192.168.255.255','11.0.0.0 to 11.255.255.255'],2],
  ['B','Networking','How many usable host addresses are there in a /24 IPv4 subnet?',['510','256','254','255'],2],
  ['B','Big Data & AI Basics','The original "three Vs" used to characterize Big Data are:',['Velocity, Volume, Visualization','Variety, Validity, Volume','Volume, Value, Veracity','Volume, Velocity, Variety'],3],
  ['B','Big Data & AI Basics','In the Hadoop ecosystem, which component provides distributed STORAGE?',['MapReduce','HDFS','YARN','Pig'],1],
  ['B','Big Data & AI Basics','Which type of machine learning uses LABELLED training data to learn an input-to-output mapping?',['Supervised learning','Unsupervised learning','Clustering','Reinforcement learning'],0],
  ['B','Big Data & AI Basics','In machine learning, "overfitting" describes a model that:',['Cannot be trained at all','Performs poorly on both training and test data','Performs well on training data but poorly on unseen data','Has far too few parameters to learn'],2],
  ['B','Big Data & AI Basics','Which programming model does Hadoop use to process large datasets in parallel?',['ZooKeeper','MapReduce','HBase','HDFS'],1],
]

# ================================================================
#  SET 6 — Advanced Pro (100 questions, Sections A+B)
#  Harder questions tuned to C-CAT exam boundary
# ================================================================
s6_data = [
  ['A','Quantitative Aptitude','A train 200 m long passes a platform 300 m long in 25 seconds. Find its speed in km/h.',['60 km/h','72 km/h','80 km/h','90 km/h'],1],
  ['A','Quantitative Aptitude','Two pipes A and B can fill a tank in 12 and 18 hours respectively. Pipe C can empty it in 9 hours. If all three are opened simultaneously, how long will it take to fill the tank?',['36 hours','24 hours','18 hours','72 hours'],0],
  ['A','Quantitative Aptitude','A boat goes 48 km upstream and 72 km downstream in 12 hours. It also goes 36 km upstream and 108 km downstream in 12 hours. Find the speed of the stream.',['3 km/h','4 km/h','6 km/h','8 km/h'],2],
  ['A','Quantitative Aptitude','The compound interest on a sum at 20% per annum for 3 years is Rs.7,280. Find the principal.',['Rs.8,000','Rs.12,000','Rs.10,000','Rs.9,000'],2],
  ['A','Quantitative Aptitude','In a mixture of 80 litres the ratio of milk to water is 3:1. How much water must be added to make the ratio 2:3?',['60 litres','70 litres','80 litres','40 litres'],1],
  ['A','Quantitative Aptitude','A and B together complete a work in 8 days, B and C in 12 days, and A, B and C together in 6 days. In how many days can A and C together finish it?',['10 days','8 days','6 days','12 days'],1],
  ['A','Quantitative Aptitude','Two trains start simultaneously from two stations 600 km apart, heading towards each other. Their speeds are in the ratio 2:3. How far from the first station do they meet?',['200 km','240 km','300 km','360 km'],1],
  ['A','Quantitative Aptitude','Find the smallest number that, when divided by 3, 4, 5, and 6, leaves remainders 2, 3, 4, and 5 respectively.',['59','61','55','119'],0],
  ['A','Quantitative Aptitude','A person invests Rs.5,000 at 10% p.a. and Rs.4,000 at 12% p.a., both at simple interest. What is the total interest after 3 years?',['Rs.2,700','Rs.3,000','Rs.2,940','Rs.2,880'],2],
  ['A','Quantitative Aptitude','A circular path has a circumference of 300 m. Two persons start from the same point and walk in opposite directions at 5 m/s and 7 m/s. After how many seconds do they meet for the first time?',['20 s','25 s','30 s','35 s'],1],
  ['A','Quantitative Aptitude','A sells a bicycle to B at 25% gain; B sells it to C at 20% loss. If C pays Rs.1,800, what was A\'s original cost price?',['Rs.1,440','Rs.1,600','Rs.1,800','Rs.2,000'],2],
  ['A','Quantitative Aptitude','The ages of A, B, and C are in the ratio 2:3:5. Six years later the ratio becomes 3:4:6. Find the sum of their present ages.',['50','55','60','65'],2],
  ['A','Quantitative Aptitude','A box has 6 red, 4 blue, and 5 green balls. Two balls are drawn at random. What is the probability they are of different colours?',['74/105','31/105','8/15','2/3'],0],
  ['A','Reasoning','Find the next term in the series: 5, 11, 23, 47, 95, ?',['189','191','193','187'],1],
  ['A','Reasoning','A person starts at P, walks 6 km North, turns right and walks 8 km, turns right and walks 15 km, then turns left and walks 4 km. How far is he from P?',['15 km, South-East','13 km, East','15 km, East','17 km, South-East'],0],
  ['A','Reasoning','In a code, MANGO is written as NBOHP. How is APPLE coded?',['BQPLE','BQQMF','CQRMG','BQQNF'],1],
  ['A','Reasoning','Statements: All books are pens. No pen is a pencil. Some pencils are erasers.\nConclusion I: No book is a pencil.\nConclusion II: Some erasers are pens.\nWhich conclusion(s) follow?',['Only I','Only II','Neither','Both I and II'],0],
  ['A','Reasoning','Find the missing number in the series: 3, 8, 15, 24, 35, ?',['46','47','48','49'],2],
  ['A','Reasoning','Sudha is older than Priya but younger than Riya. Meena is older than Riya. Tina is older than Sudha but younger than Riya. Who is the second oldest?',['Sudha','Meena','Tina','Riya'],3],
  ['A','Reasoning','What is the angle between the hour and minute hands of a clock at 8:30?',['90°','75°','60°','80°'],1],
  ['A','Reasoning','An Euler path through a graph exists only if the number of vertices with odd degree is:',['Exactly 4','Any even number','0 or 2','1'],2],
  ['A','Reasoning','In a group of 50 students, 30 play Cricket, 25 play Football, and 10 play both. How many play neither?',['5','10','15','20'],0],
  ['A','Reasoning','Statements: All engineers are graduates. Some graduates are scientists.\nWhich conclusion is definitely true?',['Some engineers are scientists','Some scientists are graduates','All scientists are graduates','None of the above'],1],
  ['A','Reasoning','A cube is painted red on all faces and cut into 27 equal smaller cubes. How many small cubes have exactly 2 faces painted?',['8','12','6','24'],1],
  ['A','Reasoning','An input sequence 74 36 89 12 56 41 is sorted by repeatedly moving the smallest unsorted element to the front. What does Step 3 produce?',['12 36 41 89 56 74','12 36 41 74 89 56','12 36 41 56 74 89','12 36 41 74 56 89'],1],
  ['A','English – Reading Comprehension','Read the following passage:\n\nBlockchain is a distributed ledger technology that records transactions across a network of computers, ensuring that no single entity controls the entire chain. Each block contains a cryptographic hash of the previous block, a timestamp, and transaction data. Once recorded, data in any block cannot be altered retroactively without altering all subsequent blocks, which requires consensus from the network majority. Originally devised for the digital currency Bitcoin, blockchain now finds applications in supply chain management, healthcare records, and smart contracts. However, critics argue that public blockchains consume enormous amounts of energy, with Bitcoin mining alone consuming more electricity than some entire countries.\n\n(RC-1) What makes it difficult to alter data in a blockchain?',['All data is stored in a central server','Blocks have no timestamps','Altering one block requires altering all subsequent blocks and network consensus','The chain is managed by a single administrator'],2],
  ['A','English – Reading Comprehension','(RC-1) According to the passage, what was blockchain originally developed for?',['Supply chain management','Healthcare records','Smart contracts','Digital currency (Bitcoin)'],3],
  ['A','English – Reading Comprehension','(RC-1) What criticism do opponents of public blockchains raise?',['They are too centralised','They are easy to hack','They consume enormous amounts of energy','They cannot store transaction data'],2],
  ['A','English – Reading Comprehension','(RC-1) What does each block in a blockchain contain, according to the passage?',['A cryptographic hash of the previous block, a timestamp, and transaction data','Only transaction data and user IDs','A list of all future transactions','Just the hash of the next block'],0],
  ['A','English – Reading Comprehension','Read the following passage:\n\nQuantum computing harnesses the principles of quantum mechanics — superposition and entanglement — to process information in fundamentally different ways from classical computers. A classical bit is always either 0 or 1, whereas a quantum bit (qubit) can exist in both states simultaneously through superposition. This allows quantum computers to evaluate many possible solutions to a problem at once. Entanglement enables qubits that are physically separated to be correlated, so that the state of one instantly influences the other. While quantum computers hold immense promise for cryptography, drug discovery, and optimisation, they are extremely sensitive to environmental interference (decoherence) and currently operate reliably only at temperatures close to absolute zero.\n\n(RC-2) What is the key difference between a classical bit and a qubit?',['A classical bit is faster than a qubit','A qubit can exist in both 0 and 1 states simultaneously through superposition','Qubits only work with binary code','Classical bits require quantum entanglement'],1],
  ['A','English – Reading Comprehension','(RC-2) What does quantum entanglement enable?',['Qubits to function without electricity','Faster classical computation','Correlated qubits such that the state of one instantly influences the other','A qubit to stay at a fixed temperature'],2],
  ['A','English – Reading Comprehension','(RC-2) What is the main practical challenge facing quantum computers, according to the passage?',['They are too large to fit in a building','They require too many classical bits','They are extremely sensitive to environmental interference and need near-absolute-zero temperatures','Qubits cannot be manufactured at scale'],2],
  ['A','English – Vocabulary','Choose the word most similar in meaning to UBIQUITOUS.',['Rare','Found everywhere','Ancient','Transparent'],1],
  ['A','English – Vocabulary','Choose the word most OPPOSITE in meaning to EPHEMERAL.',['Temporary','Fleeting','Permanent','Fragile'],2],
  ['A','English – Grammar','Fill in the blank: "Neither the manager nor the employees ______ aware of the new policy."',['was','is','were','has been'],2],
  ['A','English – Idioms','What does the idiom "bite the bullet" mean?',['To eat quickly','To endure a painful situation with courage','To shoot someone','To make a hasty decision'],1],
  ['A','English – One-word Substitution','Which word means "a disease that spreads from animals to humans"?',['Epidemic','Endemic','Pandemic','Zoonosis'],3],
  ['A','English – Sentence Improvement','Improve the sentence: "The news are very shocking."',['No improvement needed','The news were very shocking','The news is very shocking','The news have been very shocking'],2],
  ['A','Computer Fundamentals','What does RAM stand for?',['Read Access Memory','Random Access Memory','Rapid Allocation Memory','Read Allocation Module'],1],
  ['A','Computer Fundamentals & Concepts of Programming','What is the Gray code equivalent of the binary number 1011?',['1110','1101','1010','0111'],0],  # new CF: Gray code
  ['A','Computer Fundamentals & Concepts of Programming','Convert the decimal number 4095 to hexadecimal.',['FFF','FF','FFFF','EEE'],0],  # new CF: decimal to hexadecimal
  ['A','Computer Fundamentals & Concepts of Programming','How many hexadecimal digits are needed to write a 16-bit value?',['4','2','8','16'],0],  # new CF: hex digits per word
  ['A','Computer Fundamentals & Concepts of Programming','In a half adder, which gate produces the SUM output?',['XOR','AND','OR','NAND'],0],  # new CF: half adder
  ['A','Computer Fundamentals & Concepts of Programming','How many select lines does a 4-to-1 multiplexer need?',['2','1','4','3'],0],  # new CF: multiplexer
  ['A','Computer Fundamentals & Concepts of Programming','Which law of Boolean algebra states that A + A.B = A?',['Absorption law','Idempotent law','Distributive law','Associative law'],0],  # new CF: absorption law
  ['A','Computer Fundamentals & Concepts of Programming','Which pair of gates are BOTH universal gates?',['NAND and NOR','AND and OR','XOR and XNOR','NOT and AND'],0],  # new CF: universal gates
  ['A','Computer Fundamentals & Concepts of Programming','What is the difference between data and information?',['Data are raw facts; information is data processed into a meaningful form','Information is raw; data is the processed result','They mean the same thing','Data is numeric and information is always text'],0],  # new CF: data versus information
  ['A','Computer Fundamentals & Concepts of Programming','Which memory can normally be read but not written during ordinary operation?',['ROM','RAM','Cache','Register'],0],  # new CF: ROM
  ['A','Computer Fundamentals & Concepts of Programming','What does "booting" a computer mean?',['Loading the operating system into main memory and starting it','Shutting the machine down safely','Installing new application software','Clearing the contents of the hard disk'],0],  # new CF: booting
  ['A','Computer Fundamentals & Concepts of Programming','In programming, what is the scope of a variable?',['The region of the program in which the variable can be referred to','The range of values the variable can hold','The number of bytes the variable occupies','The time the variable takes to be initialised'],0],  # new CF: scope
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 2, b = 3;\n    int c = a++ * ++b;\n    printf("%d %d %d", a, b, c);\n    return 0;\n}',['3 4 8','2 4 8','3 3 6','3 4 6'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nvoid swap(int *a, int *b) {\n    *a = *a ^ *b;\n    *b = *a ^ *b;\n    *a = *a ^ *b;\n}\nint main() {\n    int x = 4, y = 7;\n    swap(&x, &y);\n    printf("%d %d", x, y);\n    return 0;\n}',['4 7','7 7','7 4','4 4'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[5] = {1,2,3,4,5};\n    int *p = a + 2;\n    printf("%d\\n", *(p-1) + *(p+1));\n    return 0;\n}',['5','6','7','8'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    char s[] = "HELLO";\n    printf("%d\\n", sizeof(s));\n    return 0;\n}',['5','6','7','Depends on system'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int i = 1;\n    while (i++ <= 3)\n        printf("%d ", i);\n    return 0;\n}',['1 2 3','2 3 4','1 2 3 4','2 3 4 5'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint f(int n) {\n    if (n <= 1) return 1;\n    return n * f(n - 2);\n}\nint main() {\n    printf("%d", f(5));\n    return 0;\n}',['120','15','8','6'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 10;\n    int *p = &x, **q = &p;\n    **q = 20;\n    printf("%d", x);\n    return 0;\n}',['10','Address of x','20','Compilation error'],2],
  ['B','C Programming','Which of the following correctly declares a function pointer that accepts an int argument and returns a float?',['float (*fp)(int)','float *fp(int)','int (*fp)(float)','float fp(int*)'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#include <string.h>\nint main() {\n    char s1[20] = "Hello";\n    char s2[] = "World";\n    strcat(s1, s2);\n    printf("%d", strlen(s1));\n    return 0;\n}',['5','10','11','12'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 0x0F & 0xF0;\n    printf("%d", x);\n    return 0;\n}',['255','0','15','240'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 5;\n    int b = a>3 ? a>4 ? 10 : 20 : 30;\n    printf("%d", b);\n    return 0;\n}',['10','20','30','5'],0],
  ['B','C Programming','What is the key difference between malloc() and calloc()?',['malloc initialises memory to zero; calloc does not','calloc takes two arguments and initialises memory to zero; malloc takes one and does not initialise','calloc allocates on the stack; malloc on the heap','There is no difference'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int arr[3][3] = {{1,2,3},{4,5,6},{7,8,9}};\n    printf("%d", *(*(arr+1)+2));\n    return 0;\n}',['3','5','6','8'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = -1;\n    printf("%u\\n", x);\n    return 0;\n}',['−1','0','4294967295','1'],2],
  ['B','C Programming','Which storage class makes a local variable retain its value between successive function calls?',['auto','register','extern','static'],3],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int i, arr[] = {10,20,30,40,50};\n    for(i=0; i<5; i++) {\n        if(i==3) continue;\n        printf("%d ", arr[i]);\n    }\n    return 0;\n}',['10 20 30 40 50','10 20 30 50','10 20 30','20 30 50'],1],
  ['B','Data Structures','In an AVL tree, the balance factor of a node is defined as:',['Height of right subtree minus height of left subtree','Height of left subtree minus height of right subtree','Number of nodes in left subtree minus right subtree','Depth of right minus left child'],1],
  ['B','Data Structures','Dijkstra\'s single-source shortest-path algorithm CANNOT be used when the graph contains:',['Directed edges','Weighted edges','Negative weight edges','Disconnected components'],2],
  ['B','Data Structures','What is the worst-case time complexity of QuickSort?',['O(n log n)','O(n²)','O(n)','O(log n)'],1],
  ['B','Data Structures','Which data structure provides O(log n) insertion and extraction of the minimum element, making it ideal for a priority queue?',['Linked List','Stack','Heap','Array'],2],
  ['B','Data Structures','In a B-tree of order m, the minimum number of keys in any non-root node is:',['⌊m/2⌋ - 1','⌈m/2⌉ - 1','m - 1','m/2'],1],
  ['B','Data Structures','The time complexity of finding all strongly connected components using Kosaraju\'s algorithm is:',['O(V²)','O(V+E)','O(V log V)','O(E log V)'],1],
  ['B','Data Structures','Which of the following is TRUE about a min-heap?',['The root contains the maximum element','Every parent is greater than or equal to its children','Every parent is less than or equal to its children','It is always a binary search tree'],2],
  ['B','Data Structures','In a hash table using linear probing, if a key is deleted using lazy deletion (marked as "deleted"), how should the search for a subsequent key treat that slot?',['Stop searching immediately','Treat it as empty and stop','Treat it as occupied and continue probing','Remove all keys after it'],2],
  ['B','Data Structures','The number of structurally distinct binary trees with n nodes is given by the:',['n-th Fibonacci number','n-th factorial','n-th Catalan number','2ⁿ permutations'],2],
  ['B','Data Structures','Topological sorting of a graph is possible only when the graph is a:',['Complete graph','Directed acyclic graph (DAG)','Undirected connected graph','Weighted graph'],1],
  ['B','Data Structures','Which sorting algorithm is most efficient for sorting a singly linked list?',['Quick sort','Heap sort','Merge sort','Bubble sort'],2],
  ['B','OOP in C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass A {\npublic:\n    virtual void show() { cout << "A"; }\n};\nclass B : public A {\npublic:\n    void show() { cout << "B"; }\n};\nint main() {\n    A *p = new B();\n    p->show();\n    return 0;\n}',['A','B','AB','Compilation error'],1],
  ['B','OOP in C++','What is object slicing in C++?',['Cutting an object\'s memory allocation in half','When a derived-class object is assigned to a base-class object, losing the derived-class-specific data','Splitting a class definition across multiple files','Deleting part of an object\'s member variables'],1],
  ['B','OOP in C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass Base {\npublic:\n    Base()  { cout << "B"; }\n    ~Base() { cout << "~B"; }\n};\nclass Derived : public Base {\npublic:\n    Derived()  { cout << "D"; }\n    ~Derived() { cout << "~D"; }\n};\nint main() { Derived d; return 0; }',['BD~B~D','BD~D~B','DB~B~D','BD~BD'],1],
  ['B','OOP in C++','Which keyword in C++11 prevents a class from being used as a base class?',['private','final','sealed','static'],1],
  ['B','OOP in C++','A copy constructor is invoked when:',['A new object is created from an existing object of the same class','An existing object\'s members are reassigned','A pointer to an object is created','A static member is first accessed'],0],
  ['B','OOP in C++','What is the diamond problem in C++ and how is it resolved?',['Ambiguity from multiple inheritance resolved using virtual inheritance','A runtime error in deep copy resolved using smart pointers','A memory leak from cyclic references resolved using destructors','A template specialisation issue resolved using explicit instantiation'],0],
  ['B','OOP in C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass X {\n    int val;\npublic:\n    X(int v): val(v){}\n    int operator+(X& o){ return val + o.val; }\n};\nint main() {\n    X a(3), b(4);\n    cout << a + b;\n    return 0;\n}',['34','7','Compilation error','0'],1],
  ['B','Operating Systems','In the Banker\'s Algorithm for deadlock avoidance, a resource request is granted only if:',['The system is already in an unsafe state','The resulting state is a safe state','All other processes are blocked','The requesting process has the highest priority'],1],
  ['B','Operating Systems','Which page replacement algorithm can suffer from Belady\'s anomaly (more frames causing more page faults)?',['LRU','Optimal','FIFO','LFU'],2],
  ['B','Operating Systems','In a paging system with a 32-bit logical address space and a page size of 4 KB, how many entries does the page table have?',['2¹⁰','2¹²','2²⁰','2³²'],2],
  ['B','Operating Systems','Which of the following scheduling algorithms is NON-preemptive?',['Round Robin','SRTF (Shortest Remaining Time First)','FCFS (First Come First Served)','Priority with preemption'],2],
  ['B','Operating Systems','Which scheduler moves a process from the ready queue to the running state?',['Short-term (CPU) scheduler','Long-term scheduler','Medium-term scheduler','Device driver'],0],
  ['B','Operating Systems','What is thrashing in an operating system?',['When a process uses 100% CPU continuously','When the CPU remains idle for extended periods','When excessive page swapping causes the system to spend more time paging than executing','When multiple processes compete for the same I/O device'],2],
  ['B','Networking','Which OSI layer is responsible for end-to-end error detection, flow control, and reliable data delivery?',['Network','Data Link','Transport','Session'],2],
  ['B','Networking','How many usable host addresses are available in the subnet 192.168.10.0/26?',['30','62','126','254'],1],
  ['B','Networking','What is the correct sequence of a TCP three-way handshake?',['SYN → SYN-ACK → ACK','ACK → SYN → SYN-ACK','SYN → ACK → SYN-ACK','SYN-ACK → SYN → ACK'],0],
  ['B','Networking','What is the primary function of ARP (Address Resolution Protocol)?',['Resolve domain names to IP addresses','Resolve IP addresses to MAC addresses','Resolve MAC addresses to IP addresses','Dynamically assign IP addresses'],1],
  ['B','Networking','Which transport-layer protocol provides reliable, connection-oriented communication?',['UDP','IP','TCP','ICMP'],2],
  ['B','Big Data & AI Basics','In MapReduce, what is the role of the Shuffle and Sort phase?',['Split input data into chunks for Mappers','Group all values sharing the same key and sort them before sending to Reducers','Execute the user-defined Map function','Write the final output directly to HDFS'],1],
  ['B','Big Data & AI Basics','Which activation function is most commonly used in hidden layers of deep neural networks to mitigate the vanishing gradient problem?',['Sigmoid','Tanh','ReLU','Softmax'],2],
  ['B','Big Data & AI Basics','In the bias-variance tradeoff, which statement is correct?',['High bias and high variance together produce the best model','Reducing bias always reduces variance','High bias causes underfitting; high variance causes overfitting; a balance is essential','Variance measures accuracy and bias measures speed'],2],
  ['B','Big Data & AI Basics','What is the role of the NameNode in HDFS?',['Store the actual data blocks','Manage the file system namespace and metadata, including block locations','Perform MapReduce computations','Replicate data blocks across DataNodes'],1],
  ['B','Big Data & AI Basics','Which algorithm computes the gradient of the loss function with respect to every weight in a neural network in order to update them during training?',['Gradient Descent','K-Means Clustering','Backpropagation','Forward propagation'],2],
]

# ================================================================
#  SET 7 — Advanced Pro Max (100 questions, Sections A+B)
#  Maximum difficulty within C-CAT boundaries
# ================================================================
s7_data = [
  ['A','Quantitative Aptitude','A sum of money doubles itself at compound interest in 3 years. In how many years will it become 8 times?',['6 years','9 years','12 years','27 years'],1],
  ['A','Quantitative Aptitude','A can do 1/3 of a work in 5 days; B can do 2/5 of the same work in 6 days. In how many days will both together finish it?',['6 days','7.5 days','8 days','9 days'],1],
  ['A','Quantitative Aptitude','Find the difference between the compound interest and simple interest on Rs.20,000 at 10% p.a. for 2 years.',['Rs.100','Rs.200','Rs.400','Rs.500'],1],
  ['A','Quantitative Aptitude','A cistern has a leak that can empty it in 8 hours. A tap fills it in 6 hours. The cistern is 3/4 full and both are open simultaneously. After how many hours will it be full?',['4 hours','5 hours','6 hours','8 hours'],2],
  ['A','Quantitative Aptitude','A merchant mixes tea costing Rs.40/kg and Rs.70/kg in the ratio 2:1 and sells the mixture at Rs.65/kg. Find his profit percent.',['20%','25%','30%','35%'],2],
  ['A','Quantitative Aptitude','In an examination 60% passed in English, 70% passed in Maths, and 10% failed in both subjects. What percent passed in both?',['30%','35%','40%','45%'],2],
  ['A','Quantitative Aptitude','A and B run around a circular track of 600 m. A runs at 10 m/s and B at 15 m/s in the same direction from the same point. After how many seconds do they first meet?',['60 s','90 s','120 s','150 s'],2],
  ['A','Quantitative Aptitude','The sum of three consecutive multiples of 7 is 630. Find the largest of the three.',['203','210','217','224'],2],
  ['A','Quantitative Aptitude','How many 4-digit numbers divisible by 5 can be formed using the digits 0, 1, 2, 3, 4, 5 without repetition?',['96','100','108','120'],2],
  ['A','Quantitative Aptitude','A hemispherical bowl of radius 9 cm is full of liquid. It is poured into cylindrical bottles of radius 3 cm and height 4 cm. How many complete bottles are filled?',['13','14','15','27'],1],
  ['A','Quantitative Aptitude','Find the number of trailing zeros in 100!',['20','22','24','25'],2],
  ['A','Quantitative Aptitude','A boat\'s speed in still water is 12 km/h. It covers 36 km downstream in the same time as 24 km upstream. Find the speed of the stream.',['2 km/h','2.4 km/h','3 km/h','4 km/h'],1],
  ['A','Quantitative Aptitude','Two numbers are in ratio 3:4. If 6 is subtracted from each, the ratio becomes 2:3. Find the larger number.',['18','20','24','28'],2],
  ['A','Reasoning','Find the next term in the series: 2, 6, 12, 20, 30, 42, ?',['54','56','58','60'],1],
  ['A','Reasoning','A is the only son of B\'s mother\'s only sister. C is A\'s father\'s brother\'s only daughter. How is C related to A?',['Sister','Cousin','Niece','Aunt'],1],
  ['A','Reasoning','How many squares of all sizes (1×1, 2×2, … 5×5) are there in a 5×5 grid?',['25','50','55','60'],2],
  ['A','Reasoning','Find the smallest number that, when divided by 3, 4, and 5, leaves remainders 1, 2, and 3 respectively.',['54','57','58','59'],2],
  ['A','Reasoning','If A=1, B=2, …, Z=26, and a word\'s score = Σ(position × letter value), what is the score of "CAT"?\n(C is the 1st letter, A the 2nd, T the 3rd.)',['24','44','65','86'],2],
  ['A','Reasoning','Find the missing value in the pattern:\n2  4  8\n3  9  27\n4  ?  64',['12','16','32','48'],1],
  ['A','Reasoning','A father is three times as old as his son. Five years ago the father was four times as old as the son. What is the son\'s present age?',['10','12','15','20'],2],
  ['A','Reasoning','Six people E, C, D, A, B, F are ranked by height: A is taller than B but shorter than C; D is shorter than E but taller than A; F is shortest; E is tallest; C is taller than D. Who is the 3rd tallest?',['C','D','A','E'],1],
  ['A','Reasoning','Three unbiased dice are thrown simultaneously. What is the probability that the sum is NOT equal to 18?',['1/216','35/36','215/216','5/6'],2],
  ['A','Reasoning','In a code language, CLOCK is coded by reversing the word. What is the code for INDIA?',['AIDNI','NIDIA','ADNII','AIDAI'],0],
  ['A','Reasoning','In a code: 15 → 6, 36 → 9, 45 → 9, 22 → 4 (digits are summed repeatedly until a single digit). What is the code for 76?',['4','11','13','76'],0],
  ['A','Reasoning','Statements: Some professors are doctors. All doctors are scientists. No scientist is a poet.\nConclusions: I. Some professors are scientists. II. No doctor is a poet. III. Some scientists are professors.\nHow many conclusions follow?',['Only I','I and II only','II and III only','All three (I, II, and III)'],3],
  ['A','English – Reading Comprehension','Read the following passage:\n\nMachine learning is a branch of artificial intelligence in which systems learn from data to improve performance without being explicitly programmed. The key categories are supervised learning (trained on labelled data), unsupervised learning (finds patterns in unlabelled data), and reinforcement learning (learns via reward signals). Neural networks — inspired by the brain — have shown remarkable success in image recognition, natural language processing, and game playing. However, training large neural networks demands substantial computational power, often requiring GPUs running for days or weeks. Interpretability remains a significant challenge: deep networks are called "black boxes" because their internal decision-making is opaque, raising concerns about their use in high-stakes domains such as healthcare and criminal justice.\n\n(RC-1) Which of the following best describes unsupervised learning?',['Learning from labelled training data','Finding patterns in data without any labels','Using reward signals to guide learning','Copying the structure of the human brain directly'],1],
  ['A','English – Reading Comprehension','(RC-1) Why are deep neural networks sometimes called "black boxes"?',['They are painted black','They run only on proprietary hardware','Their internal decision-making process is difficult to understand','They are too expensive to share openly'],2],
  ['A','English – Reading Comprehension','(RC-1) What resource challenge does the passage mention for training large neural networks?',['Shortage of labelled data','High computational power requirements (GPUs for days or weeks)','Lack of programming languages','Regulatory barriers'],1],
  ['A','English – Reading Comprehension','(RC-1) In which domains is the lack of interpretability of deep networks particularly concerning, according to the passage?',['Gaming and entertainment','Weather forecasting only','High-stakes domains such as healthcare and criminal justice','Basic arithmetic and sorting tasks'],2],
  ['A','English – Reading Comprehension','Read the following passage:\n\nCloud computing centralises processing in remote data centres, giving organisations virtually unlimited capacity on demand. However, sending data from devices to the cloud introduces latency — unacceptable for applications requiring real-time responses, such as autonomous vehicles, industrial robots, and augmented reality. Edge computing addresses this by moving computation to devices at the network edge, close to the data source. This slashes latency and also reduces bandwidth usage, since raw data need not travel to the cloud. The two approaches are increasingly viewed as complementary: edge handles time-sensitive processing locally while the cloud aggregates data for large-scale analytics and model training.\n\n(RC-2) What is the main limitation of cloud computing highlighted in the passage?',['High cost','Limited storage capacity','Latency caused by sending data to remote data centres','Frequent security breaches'],2],
  ['A','English – Reading Comprehension','(RC-2) Which of the following is NOT cited as a real-time application in the passage?',['Autonomous vehicles','Industrial robots','Email processing','Augmented reality'],2],
  ['A','English – Reading Comprehension','(RC-2) How does the passage describe the relationship between cloud and edge computing?',['Edge computing is replacing cloud computing','They are competing technologies with no overlap','They are complementary — edge for real-time, cloud for large-scale analytics','Cloud computing is a subset of edge computing'],2],
  ['A','English – Vocabulary','Choose the meaning of RECALCITRANT.',['Enthusiastic','Obedient','Stubbornly resistant to authority','Forgetful'],2],
  ['A','English – Vocabulary','Choose the word most OPPOSITE in meaning to LOQUACIOUS.',['Talkative','Verbose','Taciturn','Eloquent'],2],
  ['A','English – Grammar','Fill in the blank: "Each of the students ______ required to submit an assignment."',['are','were','is','have been'],2],
  ['A','English – Idioms','What does "the ball is in your court" mean?',['You are playing tennis','It is now your responsibility to take action','You have won the game','The situation is hopeless'],1],
  ['A','English – One-word Substitution','One who studies the origin and history of words.',['Philatelist','Lexicologist','Etymologist','Bibliophile'],2],
  ['A','English – Figures of Speech','Identify the figure of speech in: "The wind whispered through the trees."',['Simile','Metaphor','Personification','Hyperbole'],2],
  ['A','Computer Fundamentals','What does BIOS stand for?',['Basic Input/Output System','Binary Input/Output Storage','Base Internal Operating Software','Basic Integrated Operating System'],0],
  ['A','Computer Fundamentals & Concepts of Programming','How many gigabytes are there in 1 terabyte?',['1024','1000','512','2048'],0],  # new CF: storage units
  ['A','Computer Fundamentals & Concepts of Programming','How many outputs does a 3-to-8 decoder have?',['8','3','6','16'],0],  # new CF: decoder
  ['A','Computer Fundamentals & Concepts of Programming','What does SOP stand for in Boolean algebra?',['Sum of Products','Set of Primitives','Sequence of Operations','Sum of Parities'],0],  # new CF: SOP form
  ['A','Computer Fundamentals & Concepts of Programming','What is the function of the ALU in a CPU?',['It performs arithmetic and logical operations','It stores the program permanently','It decodes and sequences instructions','It connects peripherals to the processor'],0],  # new CF: ALU
  ['A','Computer Fundamentals & Concepts of Programming','In which unit is a processor’s clock speed measured?',['Hertz','Bytes','Bits per second','Watts'],0],  # new CF: clock speed
  ['A','Computer Fundamentals & Concepts of Programming','What does a compiler produce as its output?',['Object code','A flowchart','Pseudocode','A truth table'],0],  # new CF: compiler output
  ['A','Computer Fundamentals & Concepts of Programming','What is the main advantage of a solid-state drive over a hard disk drive?',['It has no moving parts, so access is faster and it is more shock-resistant','It stores data without needing any power at all for the first year','It can hold an unlimited number of files','It never suffers from data corruption'],0],  # new CF: SSD versus HDD
  ['A','Computer Fundamentals & Concepts of Programming','What is the purpose of Unicode?',['To give every character of every writing system a unique code','To compress text files before storage','To encrypt text so it cannot be read','To check the spelling of text automatically'],0],  # new CF: Unicode
  ['A','Computer Fundamentals & Concepts of Programming','What is pseudocode used for?',['Describing an algorithm in structured English before it is coded','Running a program without compiling it','Encrypting source code against copying','Testing a program automatically for errors'],0],  # new CF: pseudocode
  ['A','Computer Fundamentals & Concepts of Programming','Which statement about a function declared as void is correct?',['It returns no value to its caller','It takes no arguments','It cannot contain any loops','It must be the first function in the file'],0],  # new CF: void functions
  ['A','Computer Fundamentals & Concepts of Programming','What is an IDE?',['A single program combining an editor, compiler and debugger','A standard that defines how integers are stored','A type of processor instruction set','A device that connects two networks'],0],  # new CF: IDE
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#define SQUARE(x) x*x\nint main() {\n    int a = 3;\n    printf("%d\\n", SQUARE(a+1));\n    return 0;\n}',['16','7','8','4'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint add(int a, int b) { return a+b; }\nint mul(int a, int b) { return a*b; }\nint main() {\n    int (*op)(int,int) = mul;\n    printf("%d\\n", op(3,4) + add(2,3));\n    return 0;\n}',['12','17','20','14'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nstruct Point { int x, y; };\nint main() {\n    struct Point p = {3,4};\n    struct Point *q = &p;\n    q->x = q->x + q->y;\n    printf("%d %d\\n", p.x, p.y);\n    return 0;\n}',['3 4','7 7','7 4','4 7'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    unsigned int x = 0xFF;\n    x = x >> 4;\n    printf("%d\\n", x);\n    return 0;\n}',['255','240','16','15'],3],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    char *arr[] = {"cat","bat","mat"};\n    printf("%c\\n", *(arr[1]+1));\n    return 0;\n}',['b','a','t','m'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint hanoi(int n) {\n    if (n == 1) return 1;\n    return 2 * hanoi(n-1) + 1;\n}\nint main() {\n    printf("%d\\n", hanoi(4));\n    return 0;\n}',['7','8','15','16'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\ntypedef struct { int x; int y; } Point;\nint area(Point p) { return p.x * p.y; }\nint main() {\n    Point p = {5,6};\n    printf("%d\\n", area(p));\n    return 0;\n}',['11','25','30','36'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nenum Day { SUN=0, MON, TUE, WED=10, THU, FRI, SAT };\nint main() {\n    printf("%d %d\\n", TUE, THU);\n    return 0;\n}',['2 10','2 11','3 11','2 12'],1],
  ['B','C Programming','For which scenario is the volatile qualifier MOST appropriate in C?',['Variables that should be optimised for maximum speed','Hardware-mapped registers or variables modified by external processes that the compiler must not cache or optimise away','Compile-time constants','Variables shared by threads protected by a mutex'],1],
  ['B','C Programming','Consider: int arr[5] = {0}; int *p = arr + 6; — what does the C standard say about this?',['arr[5] can be safely accessed','Accessing arr + 6 is well-defined because pointers can go anywhere','Accessing arr + 6 is undefined behaviour — only one-past-the-end (arr+5) is valid','The compiler silently ignores out-of-bounds pointer arithmetic'],2],
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#include <string.h>\nint main() {\n    char s[] = "abcdef";\n    printf("%d\\n", (int)(strrchr(s,\'c\') - s));\n    return 0;\n}',['1','2','3','4'],1],
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#define MAX(a,b) ((a)>(b)?(a):(b))\nint main() {\n    int x=5, y=3;\n    printf("%d\\n", MAX(x++,y));\n    return 0;\n}',['5','6','7','3'],1],
  ['B','C Programming','In which memory segment are global and static variables stored in a C program?',['Stack','Heap','Code (text) segment','Data segment'],3],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 1;\n    printf("%d\\n", x<<3 | x<<1);\n    return 0;\n}',['6','9','10','16'],2],
  ['B','C Programming','What is the result of the expression int a=10, b=20; a^=b^=a^=b; in C?',['a=20, b=10 (XOR swap)','a=10, b=20 (no change)','a=0, b=0','This expression has undefined behaviour in C'],3],
  ['B','C Programming','Given the structure below (no packing, 4-byte int, 1-byte char), what is sizeof(s)?\nstruct s { char a; int b; char c; };',['6 bytes','9 bytes','12 bytes','8 bytes'],2],
  ['B','Data Structures','What is the worst-case time complexity of searching for a key in a balanced Binary Search Tree with n nodes?',['O(1)','O(log n)','O(n)','O(n log n)'],1],
  ['B','Data Structures','What is the time complexity of the Floyd-Warshall all-pairs shortest paths algorithm on a graph with V vertices?',['O(V²)','O(V² log V)','O(V³)','O(VE)'],2],
  ['B','Data Structures','The principle of "optimal substructure" in dynamic programming means:',['The problem can be divided into equal-sized halves','The optimal solution to the whole problem contains optimal solutions to its subproblems','All subproblems must be solved before any result is used','The problem always has exactly two subproblems'],1],
  ['B','Data Structures','Which algorithm finds the Minimum Spanning Tree of a weighted undirected graph by greedily adding the smallest edge that does not form a cycle?',['Dijkstra\'s algorithm','Prim\'s algorithm','Kruskal\'s algorithm','Bellman-Ford algorithm'],2],
  ['B','Data Structures','Which of the following properties must hold in a Red-Black tree?',['Every root-to-null path has the same number of red nodes','No two consecutive red nodes exist on any path, and every root-to-null path has the same number of black nodes','The tree is always a perfect binary tree','Red nodes may have at most one child'],1],
  ['B','Data Structures','The amortized time complexity per operation for push/pop on a dynamic array that doubles when full is:',['O(n) per operation','O(log n) per operation','O(1) per operation','O(n²) total'],2],
  ['B','Data Structures','How does hash chaining handle collisions?',['It probes the next available slot in the array','It stores multiple values at the same hash index in a linked list','It uses double hashing to find the next slot','It rehashes all existing keys whenever a collision occurs'],1],
  ['B','Data Structures','In which order does Post-order traversal visit nodes?',['Root → Left → Right','Left → Root → Right','Left → Right → Root','Right → Root → Left'],2],
  ['B','Data Structures','A connected undirected graph with exactly n vertices and n−1 edges is called a:',['Complete graph','Tree','Bipartite graph','Planar graph'],1],
  ['B','Data Structures','What is the space complexity of Depth-First Search on a graph with V vertices?',['O(V+E)','O(V²)','O(V)','O(E)'],2],
  ['B','Data Structures','The 0/1 Knapsack problem cannot be solved optimally by a greedy approach; the correct technique is:',['Greedy selection by value-to-weight ratio','Dynamic Programming','Divide and Conquer with merge','Linear programming'],1],
  ['B','OOP in C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass A {\npublic:\n    A() { cout<<"A"; }\n    virtual ~A() { cout<<"~A"; }\n};\nclass B : public A {\npublic:\n    B() { cout<<"B"; }\n    ~B() { cout<<"~B"; }\n};\nint main() { A *p=new B(); delete p; return 0; }',['AB~A','AB~B~A','AB~A~B','B~B'],1],
  ['B','OOP in C++','A virtual function declared as "virtual void f() = 0;" is called a pure virtual function. What does this make the containing class?',['A static class','An abstract class that cannot be instantiated directly','A final class that cannot be inherited','A singleton class'],1],
  ['B','OOP in C++','What does the "explicit" keyword on a single-argument constructor prevent?',['Function overloading','Implicit (automatic) type conversion of a single argument to the class type','Inheritance from the class','Calling the constructor from a derived class'],1],
  ['B','OOP in C++','Class C inherits from both A and B, which both define a method foo(). C does not override foo(). What happens when you call c.foo()?',['C uses A\'s foo() by default','C uses B\'s foo() by default','The call is ambiguous and causes a compilation error','C gets no foo() at all'],2],
  ['B','OOP in C++','What is the output?\n#include <iostream>\nusing namespace std;\ntemplate<typename T>\nT square(T x) { return x*x; }\nint main() {\n    cout << square(3) << " " << square(2.5);\n    return 0;\n}',['9 6','9 6.25','3 2.5','9.0 6.25'],1],
  ['B','OOP in C++','Which of the following correctly catches ALL exceptions in C++?',['catch(Exception e)','catch(error)','catch(...)','catch(all)'],2],
  ['B','OOP in C++','What is the output of the Singleton pattern code below?\nclass Singleton {\n    static Singleton* inst; Singleton(){}\npublic:\n    static Singleton* getInstance(){\n        if(!inst) inst=new Singleton(); return inst; }\n    void show(){ cout<<"Singleton"; }\n};\nSingleton* Singleton::inst=nullptr;\nint main(){ Singleton::getInstance()->show(); }',['NULL','Singleton','Compilation error','Runtime error'],1],
  ['B','Operating Systems','What is internal fragmentation in memory management?',['Wasted memory outside allocated blocks (gaps between allocations)','Wasted memory inside allocated blocks due to fixed-size allocation being larger than needed','Memory shared between processes','Memory that is allocated but never freed'],1],
  ['B','Operating Systems','Which page is replaced by the LRU (Least Recently Used) page replacement algorithm?',['The page used most recently','The page in memory the longest','The page not used for the longest time in the future','The page that was used least recently'],3],
  ['B','Operating Systems','In the semaphore-based producer-consumer solution with a buffer of size N, which semaphore tracks the number of FULL buffer slots?',['mutex','full','empty','block'],1],
  ['B','Operating Systems','Which of the following is a defining characteristic of a Real-Time Operating System (RTOS)?',['Maximises throughput for batch jobs','Provides a GUI for user interaction','Guarantees a response to events within a predetermined bounded time','Runs only on single-core processors'],2],
  ['B','Operating Systems','What is the key difference between a process and a thread?',['Threads have separate memory; processes share memory','A thread is a unit of execution within a process; threads in the same process share memory and resources','Processes run faster than threads','A process can only contain one thread'],1],
  ['B','Operating Systems','Which scheduling algorithm minimises average waiting time for a known set of processes?',['FCFS','Round Robin','SJF (Shortest Job First)','Priority Scheduling'],2],
  ['B','Networking','What is the primary purpose of NAT (Network Address Translation)?',['Encrypting all outgoing traffic','Translating private IP addresses to a public IP for internet access, thereby conserving IPv4 address space','Dynamically assigning MAC addresses','Routing packets between network topologies'],1],
  ['B','Networking','What is the size of an IPv6 address?',['32 bits','64 bits','128 bits','256 bits'],2],
  ['B','Networking','What is the role of the TTL (Time to Live) field in an IP packet?',['Sets a timer for connection establishment','Specifies the maximum lifetime of a packet in seconds','Is decremented by each router; when it reaches zero the packet is discarded, preventing infinite routing loops','Determines the QoS priority of the packet'],2],
  ['B','Networking','Which routing protocol uses the Bellman-Ford algorithm for distance-vector routing?',['OSPF','BGP','RIP','EIGRP'],2],
  ['B','Networking','What is the purpose of TCP\'s sliding window protocol?',['Data encryption','Flow control — allowing multiple packets to be sent before waiting for acknowledgement','Error detection using checksums only','Packet fragmentation at the IP layer'],1],
  ['B','Big Data & AI Basics','What distinguishes supervised learning from reinforcement learning?',['Supervised uses rewards; reinforcement uses labels','Supervised learning trains on labelled input-output pairs; reinforcement learning uses trial-and-error with a reward signal','They are identical approaches','Reinforcement learning requires labelled data only'],1],
  ['B','Big Data & AI Basics','In a neural network, what does a dropout layer do?',['Removes the network\'s final output','Randomly deactivates a fraction of neurons during training to act as a regulariser and prevent overfitting','Compresses intermediate feature maps','Performs max-pooling on spatial features'],1],
  ['B','Big Data & AI Basics','The CAP theorem states that a distributed data store can simultaneously guarantee at most how many of Consistency, Availability, and Partition tolerance?',['All three simultaneously','Two out of three — it cannot guarantee all three at once','Only one, chosen at design time','None — it is a theoretical impossibility'],0],
  ['B','Big Data & AI Basics','What is Apache Spark\'s main advantage over Hadoop MapReduce for iterative machine learning algorithms?',['Spark uses more disk I/O than MapReduce','Spark processes data in-memory, avoiding repeated disk reads and making it significantly faster for iterative workloads','Spark cannot process structured data','Spark is limited to batch processing only'],1],
  ['B','Big Data & AI Basics','In a Convolutional Neural Network (CNN), what is the primary role of a pooling layer?',['Add more trainable parameters to the network','Apply learned filters to detect spatial features','Reduce the spatial dimensions of feature maps, decreasing computation and providing translational invariance','Fully connect all neurons to all output nodes'],2],
]

assert len(s6_data) == 100, f"Set 6 count wrong: {len(s6_data)}"
assert len(s7_data) == 100, f"Set 7 count wrong: {len(s7_data)}"

# ================================================================
#  SET 8 — Section A only (50 questions, 1 hour)
#  Mirrors the official C-CAT Section A topic list from C-DAC's
#  Admission Booklet, Table 6a: English, Quantitative Aptitude,
#  Reasoning, Computer Fundamentals & Concepts of Programming.
# ================================================================
s8_data = [
  # ---- English (Q1-13) ----
  ['A','English – Vocabulary','Choose the SYNONYM of ALLEVIATE',['Relieve','Aggravate','Prolong','Intensify'],0],
  ['A','English – Vocabulary','Choose the ANTONYM of OBSOLETE',['Current','Outdated','Archaic','Antiquated'],0],
  ['A','English – Vocabulary','Choose the SYNONYM of PRAGMATIC',['Practical','Idealistic','Theoretical','Impractical'],0],
  ['A','English – Grammar','Fill in the blank: Hardly had the meeting begun ______ the power failed.',['when','than','then','that'],0],
  ['A','English – Grammar','Spot the error: "One of the students have forgotten his notebook."',['have','One of','the students','his notebook'],0],
  ['A','English – Grammar','Choose the correct passive form of: "The committee has approved the proposal."',['The proposal has been approved by the committee.','The proposal is approved by the committee.','The proposal was approved by the committee.','The proposal has approved by the committee.'],0],
  ['A','English – Reading Comprehension','Read the following passage:\n\nOpen-source software is distributed with its source code made available for anyone to inspect, modify and redistribute. Its advocates argue that this openness produces more secure software, because a large community of reviewers can find and report defects that a small in-house team might miss. Critics counter that visibility alone guarantees nothing: a project with few active maintainers may leave serious flaws unexamined for years, and several widely used libraries have been maintained by a single unpaid volunteer. The practical lesson is that the health of an open-source project depends less on the licence it carries than on the size and activity of the community behind it.\n\nWhat is the central argument of the passage?',['The health of an open-source project depends on its community, not merely on its licence','All open-source software is more secure than proprietary software','Open-source licences should be abolished','Proprietary software has no security defects'],0],
  ['A','English – Reading Comprehension','According to the passage, what do critics of open source point out?',['Visibility alone does not guarantee that defects are found','Source code is impossible to read','Open-source software cannot be redistributed','Volunteers are never competent'],0],
  ['A','English – Reading Comprehension','As used in the passage, the word "defects" most nearly means:',['Flaws','Features','Licences','Reviewers'],0],
  ['A','English – Reading Comprehension','Which of the following can be inferred from the passage?',['A popular library may still be poorly reviewed','Every open-source project has many maintainers','Unpaid volunteers write the most secure code','Closed-source code is never inspected'],0],
  ['A','English – Idioms','What does the idiom "to let the cat out of the bag" mean?',['To reveal a secret unintentionally','To release an animal','To start an argument','To avoid responsibility'],0],
  ['A','English – One-word Substitution','One word substitution: A list of books referred to in a scholarly work',['Bibliography','Biography','Anthology','Catalogue'],0],
  ['A','English – Spelling','Pick the correctly spelled word.',['Occurrence','Occurence','Ocurrence','Occurrance'],0],
  # ---- Quantitative Aptitude (Q14-26) ----
  ['A','Quantitative Aptitude','A number increased by 25% becomes 250. Find the original number.',['200','195','225','210'],0],
  ['A','Quantitative Aptitude','An article is sold for Rs.960 at a profit of 20%. Find its cost price.',['Rs.800','Rs.768','Rs.820','Rs.850'],0],
  ['A','Quantitative Aptitude','Find the simple interest on Rs.7,200 at 7.5% per annum for 2 years.',['Rs.1,080','Rs.1,020','Rs.1,140','Rs.1,200'],0],
  ['A','Quantitative Aptitude','Find the compound interest on Rs.12,000 at 10% per annum for 2 years.',['Rs.2,520','Rs.2,400','Rs.2,640','Rs.2,500'],0],
  ['A','Quantitative Aptitude','A can complete a work in 20 days and B in 30 days. Working together, in how many days will they finish it?',['12 days','10 days','15 days','25 days'],0],
  ['A','Quantitative Aptitude','Pipe A fills a tank in 15 hours while pipe B empties it in 20 hours. If both are opened together, how long will the tank take to fill?',['60 hours','35 hours','45 hours','30 hours'],0],
  ['A','Quantitative Aptitude','A train 180 m long crosses a platform 270 m long in 18 seconds. Find its speed in km/h.',['90 km/h','72 km/h','80 km/h','100 km/h'],0],
  ['A','Quantitative Aptitude','The average of 5 numbers is 27. If one of the numbers, 35, is removed, what is the average of the remaining numbers?',['25','24','26','27'],0],
  ['A','Quantitative Aptitude','Rs.6,300 is divided among A, B and C in the ratio 2:3:4. Find C\'s share.',['Rs.2,800','Rs.2,100','Rs.1,400','Rs.3,150'],0],
  ['A','Quantitative Aptitude','40 litres of a solution contains 20% acid. How much water must be added to reduce the acid concentration to 16%?',['10 litres','8 litres','12 litres','5 litres'],0],
  ['A','Quantitative Aptitude','In how many distinct ways can the letters of the word LEVEL be arranged?',['30','60','120','20'],0],
  ['A','Quantitative Aptitude','Two fair dice are thrown together. What is the probability that the sum of the numbers shown is 9?',['1/9','1/6','1/12','5/36'],0],
  ['A','Quantitative Aptitude','Find the area of a circle whose radius is 14 cm. (Take pi = 22/7)',['616 sq cm','308 sq cm','88 sq cm','154 sq cm'],0],
  # ---- Reasoning (Q27-38) ----
  ['A','Reasoning','Find the next term in the series: 7, 12, 19, 28, 39, ?',['52','50','48','54'],0],
  ['A','Reasoning','Find the next term in the series: ACF, BDG, CEH, ?',['DFI','DEI','EFJ','DFJ'],0],
  ['A','Reasoning','If PENCIL is coded as MBKZFI, how is BOOK coded in the same language?',['YLLH','YLLG','XKKH','ZMMI'],0],
  ['A','Reasoning','Pointing to a boy, Seema said, "He is the son of my father\'s only daughter." How is the boy related to Seema?',['Son','Brother','Nephew','Cousin'],0],
  ['A','Reasoning','A man walks 3 km east, then 4 km north, then 6 km west. How far is he from his starting point?',['5 km','7 km','3 km','13 km'],0],
  ['A','Reasoning','Statements: All pens are books. Some books are red.\nConclusions:\nI. Some pens are red.\nII. Some books are pens.\nWhich conclusion(s) follow?',['Only II follows','Only I follows','Both I and II follow','Neither follows'],0],
  ['A','Reasoning','Find the odd one out: 13, 17, 19, 21, 23',['21','17','19','23'],0],
  ['A','Reasoning','If 15 August 2026 is a Saturday, what day of the week is 15 September 2026?',['Tuesday','Monday','Wednesday','Sunday'],0],
  ['A','Reasoning','In a row of 30 students, A is 12th from the left and B is 9th from the right. How many students stand between them?',['9','8','10','7'],0],
  ['A','Reasoning','Doctor : Hospital :: Teacher : ?',['School','Student','Book','Lesson'],0],
  ['A','Reasoning','A cube is painted on all its faces and then cut into 64 identical smaller cubes. How many of the small cubes have no face painted?',['8','16','24','27'],0],
  ['A','Reasoning','If 5 # 3 = 34 and 7 # 2 = 53, then what is 6 # 4?',['52','50','48','40'],0],
  # ---- Computer Fundamentals & Concepts of Programming (Q39-50) ----
  ['A','Computer Fundamentals & Concepts of Programming','What is the decimal equivalent of the binary number 1101101?',['109','105','111','93'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is NOT system software?',['Spreadsheet package','Operating system','Device driver','Compiler'],0],
  ['A','Computer Fundamentals & Concepts of Programming','One kilobyte (KB) is equal to how many bytes?',['1024','1000','512','2048'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which language translator converts the entire source program into machine code before execution?',['Compiler','Interpreter','Assembler','Loader'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following memories is volatile?',['RAM','ROM','Hard disk','Flash memory'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Standard ASCII encodes each character using how many bits?',['7','8','16','4'],0],
  ['A','Computer Fundamentals & Concepts of Programming','In a flowchart, the diamond-shaped symbol represents:',['A decision','A process step','Input or output','The start or end'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is a high-level programming language?',['Python','Assembly language','Machine code','Microcode'],0],
  ['A','Computer Fundamentals & Concepts of Programming','The process of locating and correcting errors in a program is called:',['Debugging','Compiling','Linking','Executing'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which is the smallest unit of data in a computer?',['Bit','Byte','Nibble','Word'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Cache memory is placed between:',['The CPU and main memory','Main memory and the hard disk','The keyboard and the CPU','Two hard disks'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is NOT a required property of an algorithm?',['It must be written in a specific programming language','It must terminate after a finite number of steps','Each step must be unambiguous','It must produce at least one output'],0],
]

# ================================================================
#  SET 9 — Section B only (50 questions, 1 hour)
#  Mirrors the official C-CAT Section B topic list from C-DAC's
#  Admission Booklet, Table 6a: C Programming, Data Structures,
#  Object Oriented Programming Concepts using C++, Operating
#  Systems & Networking, Basics of Big Data & Artificial Intelligence.
# ================================================================
s9_data = [
  # ---- C Programming (Q1-12) ----
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 15, y = 4;\n    printf("%d %d", x / y, x % y);\n    return 0;\n}',['3 3','3 4','4 3','3.75 3'],0],
  ['B','C Programming','Which storage class restricts the visibility of a global variable to the file in which it is declared?',['static','extern','auto','register'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#include <string.h>\nint main() {\n    char s[] = "C-CAT";\n    printf("%d", (int)strlen(s));\n    return 0;\n}',['5','6','4','7'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[2][5] = {{1,2,3,4,5},{6,7,8,9,10}};\n    int (*p)[5] = a;\n    printf("%d", *(*(p+1)+2));\n    return 0;\n}',['8','3','7','Compilation error'],0],  # code: pointer to array of 5 ints
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[] = {1,2,3,4,5};\n    printf("%d", *(a+3) - *(a+1));\n    return 0;\n}',['2','3','4','1'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint f(int n) { return n ? n + f(n-1) : 0; }\nint main() {\n    printf("%d", f(4));\n    return 0;\n}',['10','16','24','4'],0],
  ['B','C Programming','Which header file declares malloc() and free()?',['stdlib.h','stdio.h','string.h','memory.h'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 0;\n    if (x = 5) printf("A");\n    else printf("B");\n    return 0;\n}',['A','B','AB','Nothing is printed'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 5, b = 0;\n    int r = a++ || ++b;\n    printf("%d %d %d", r, a, b);\n    return 0;\n}',['1 6 0','1 6 1','1 5 1','0 6 0'],0],  # code: || short-circuits, ++b never runs
  ['B','C Programming','On a typical 64-bit system where int is 4 bytes and double is 8 bytes, what is the output?\n#include <stdio.h>\nunion U { int i; char c; double d; };\nstruct S { int i; char c; double d; };\nint main() {\n    printf("%d %d", (int)sizeof(union U), (int)sizeof(struct S));\n    return 0;\n}',['8 16','13 13','8 13','16 16'],0],  # code: union sized by largest member, struct padded
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#define CUBE(x) ((x)*(x)*(x))\nint main() {\n    printf("%d", CUBE(2+1));\n    return 0;\n}',['27','7','9','12'],0],
  ['B','C Programming','A dangling pointer is one that:',['Points to memory that has already been freed','Has never been declared','Points to the first element of an array','Holds the value NULL'],0],
  # ---- Data Structures (Q13-23) ----
  ['B','Data Structures','The maximum number of nodes at level k of a binary tree (root at level 0) is:',['2^k','2^(k-1)','2k','k^2'],0],
  ['B','Data Structures','An array-based stack is used as follows. What is the output?\n#include <stdio.h>\nint main() {\n    int s[5], top = -1;\n    s[++top] = 10; s[++top] = 20; s[++top] = 30;\n    printf("%d ", s[top--]);\n    s[++top] = 40;\n    printf("%d", s[top]);\n    return 0;\n}',['30 40','30 30','20 40','10 40'],0],  # code: stack pop then push overwrites
  ['B','Data Structures','Which data structure does a compiler use to implement recursive function calls?',['Stack','Queue','Linked list','Hash table'],0],
  ['B','Data Structures','What is the postfix form of the infix expression A * (B + C) / D?',['A B C + * D /','A B + C * D /','A B C * + D /','A B C D + * /'],0],
  ['B','Data Structures','A circular queue of capacity 5 is used as follows. What is the output?\n#include <stdio.h>\n#define N 5\nint main() {\n    int q[N], f = 0, r = 0, count = 0;\n    int in[] = {10, 20, 30, 40};\n    for (int k = 0; k < 4; k++) { q[r] = in[k]; r = (r + 1) % N; count++; }\n    f = (f + 1) % N; count--;              /* dequeue */\n    f = (f + 1) % N; count--;              /* dequeue */\n    q[r] = 50; r = (r + 1) % N; count++;   /* enqueue 50 */\n    printf("%d %d", q[f], count);\n    return 0;\n}',['30 3','10 3','30 2','50 3'],0],  # code: circular queue front and count
  ['B','Data Structures','What is the minimum number of edges in a connected undirected graph with n vertices?',['n - 1','n','n + 1','n(n-1)/2'],0],
  ['B','Data Structures','Which sorting algorithm runs in O(n) time in its best case?',['Insertion sort','Selection sort','Heap sort','Merge sort'],0],
  ['B','Data Structures','Keys are inserted into a hash table of size 7 using h(k) = k % 7 with linear probing.\nWhat is the output?\n#include <stdio.h>\nint main() {\n    int t[7], keys[] = {15, 11, 27, 8}, i, h;\n    for (i = 0; i < 7; i++) t[i] = -1;\n    for (i = 0; i < 4; i++) {\n        h = keys[i] % 7;\n        while (t[h] != -1) h = (h + 1) % 7;\n        t[h] = keys[i];\n    }\n    for (i = 0; i < 7; i++) printf("%d ", t[i]);\n    return 0;\n}',['-1 15 8 -1 11 -1 27','-1 15 -1 -1 11 8 27','8 15 -1 -1 11 -1 27','-1 15 27 -1 11 -1 8'],0],  # code: linear probing, 8 collides with 15 and lands at index 2
  ['B','Data Structures','Which of the following is NOT a self-balancing search tree?',['Binary search tree','AVL tree','Red-Black tree','B-tree'],0],
  ['B','Data Structures','The maximum number of nodes in a binary tree of height h (root at height 0) is:',['2^(h+1) - 1','2^h - 1','2^(h+1)','2h + 1'],0],
  ['B','Data Structures','A queue is implemented in a circular array of size n, keeping one slot empty to distinguish full from empty. How many elements can it hold at most?',['n - 1','n','n + 1','n / 2'],0],
  # ---- Object Oriented Programming Concepts using C++ (Q24-32) ----
  ['B','OOP Concepts using C++','Which OOP principle hides implementation detail and exposes only the essential interface?',['Abstraction','Inheritance','Polymorphism','Overloading'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass A { public: A(){ cout<<1; } };\nclass B : public A { public: B(){ cout<<2; } };\nint main() { B b; return 0; }',['12','21','2','1'],0],
  ['B','OOP Concepts using C++','Which of the following is NOT inherited by a derived class in C++?',['Constructors','Public member functions','Protected data members','Public data members'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass Base {\npublic:\n    void show()         { cout << "B"; }\n    virtual void draw() { cout << "b"; }\n};\nclass Derived : public Base {\npublic:\n    void show()          { cout << "D"; }\n    void draw() override { cout << "d"; }\n};\nint main() {\n    Base *p = new Derived();\n    p->show();\n    p->draw();\n    return 0;\n}',['Bd','Dd','Bb','Db'],0],  # code: non-virtual binds statically, virtual dynamically
  ['B','OOP Concepts using C++','How does a C++ reference differ from a pointer?',['A reference must be initialised when declared and cannot later refer to another object','A reference can be null while a pointer cannot','A reference occupies more memory than a pointer','A reference can be reassigned but a pointer cannot'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass A {\nprotected:\n    int v = 7;\n};\nclass B : public A {\npublic:\n    int reveal() { return v * 2; }\n};\nint main() {\n    B b;\n    cout << b.reveal();\n    return 0;\n}',['14','7','0','Compilation error: v is not accessible'],0],  # code: protected member reachable from a derived class
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nint main() {\n    int x = 5;\n    int &r = x;\n    r = 10;\n    cout << x;\n    return 0;\n}',['10','5','0','Compilation error'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass Counter {\n    static int count;\n    int id;\npublic:\n    Counter() { id = ++count; }\n    int getId() const { return id; }\n    static int total() { return count; }\n};\nint Counter::count = 0;\nint main() {\n    Counter a, b, c;\n    cout << a.getId() << b.getId() << c.getId() << Counter::total();\n    return 0;\n}',['1233','1231','3333','1232'],0],  # code: static member shared across objects
  ['B','OOP Concepts using C++','Which of these operators MUST be overloaded as a non-static member function?',['=','+','<<','=='],0],
  # ---- Operating Systems & Networking (Q33-42) ----
  ['B','Operating Systems & Networking','Which of the following is NOT a function of an operating system?',['Compiling source code into machine code','Process scheduling','Memory management','Device management'],0],
  ['B','Operating Systems & Networking','A process that has completed execution but still has an entry in the process table is called a:',['Zombie process','Orphan process','Daemon process','Suspended process'],0],
  ['B','Operating Systems & Networking','Which CPU scheduling algorithm is most suitable for an interactive time-sharing system?',['Round Robin','First Come First Served','Shortest Job First (non-preemptive)','Priority without preemption'],0],
  ['B','Operating Systems & Networking','In demand paging, a page fault occurs when:',['The referenced page is not present in main memory','The page table is full','A process exceeds its time quantum','Two processes access the same page'],0],
  ['B','Operating Systems & Networking','The degree of multiprogramming is controlled by the:',['Long-term scheduler','Short-term scheduler','Dispatcher','Interrupt handler'],0],
  ['B','Operating Systems & Networking','Which OSI layer is responsible for framing and physical (MAC) addressing?',['Data Link layer','Network layer','Transport layer','Physical layer'],0],
  ['B','Operating Systems & Networking','Which port number does HTTPS use by default?',['443','80','21','25'],0],
  ['B','Operating Systems & Networking','What is the subnet mask of a /30 network?',['255.255.255.252','255.255.255.240','255.255.255.248','255.255.255.192'],0],
  ['B','Operating Systems & Networking','Which protocol translates a domain name into an IP address?',['DNS','DHCP','ARP','NAT'],0],
  ['B','Operating Systems & Networking','In TCP, which flag is used to begin the graceful termination of a connection?',['FIN','SYN','RST','PSH'],0],
  # ---- Basics of Big Data & Artificial Intelligence (Q43-50) ----
  ['B','Basics of Big Data & AI','Which "V" of Big Data refers to the trustworthiness and quality of the data?',['Veracity','Volume','Velocity','Variety'],0],
  ['B','Basics of Big Data & AI','What is the default replication factor in HDFS?',['3','1','2','5'],0],
  ['B','Basics of Big Data & AI','Which YARN component is responsible for allocating cluster resources to applications?',['ResourceManager','NodeManager','NameNode','JobTracker'],0],
  ['B','Basics of Big Data & AI','In Apache Spark, an operation that triggers computation and returns a result to the driver is called:',['An action','A transformation','A partition','A lineage'],0],
  ['B','Basics of Big Data & AI','Which machine learning task predicts a continuous numeric value?',['Regression','Classification','Clustering','Dimensionality reduction'],0],
  ['B','Basics of Big Data & AI','A confusion matrix is used to evaluate:',['The performance of a classification model','The speed of a database query','The size of a Hadoop cluster','The depth of a neural network'],0],
  ['B','Basics of Big Data & AI','Which technique repeatedly splits the data into training and validation parts to estimate how well a model will generalise?',['Cross-validation','Normalisation','Backpropagation','One-hot encoding'],0],
  ['B','Basics of Big Data & AI','In a neural network, which component introduces non-linearity into the model?',['The activation function','The loss function','The learning rate','The bias term'],0],
]

# ================================================================
#  SET 10 — Section C only (50 questions)
#  Computer Architecture, Digital Electronics, Microprocessors:
#  the three topics C-DAC lists for Section C.
# ================================================================
s10_data = [
  ['C','Computer Architecture','How many address lines are needed to address 1 KB of memory?',['10','8','12','1024'],0],
  ['C','Computer Architecture','A processor has 16 address lines and an 8-bit word. What is its maximum memory capacity?',['64 KB','16 KB','128 KB','1 MB'],0],
  ['C','Computer Architecture','A cache has a 10 ns access time and main memory 100 ns. With a hit ratio of 0.9, what is the average access time?',['19 ns','10 ns','55 ns','100 ns'],0],
  ['C','Computer Architecture','What is the ideal speedup of a k-stage instruction pipeline over a non-pipelined design?',['k','k - 1','2k','log k'],0],
  ['C','Computer Architecture','A branch instruction whose outcome is not yet known causes which kind of pipeline hazard?',['Control hazard','Data hazard','Structural hazard','Nothing: branches do not stall a pipeline'],0],
  ['C','Computer Architecture','In a write-through cache policy, when is main memory updated?',['On every write to the cache','Only when the cache line is evicted','Only when the program ends','Main memory is never updated'],0],
  ['C','Computer Architecture','What does the TLB in a paged memory system hold?',['Recently used page-table entries','The most recently executed instructions','A copy of the whole page table','The free-frame list'],0],
  ['C','Computer Architecture','Which addressing mode holds the operand value inside the instruction itself?',['Immediate addressing','Direct addressing','Indirect addressing','Indexed addressing'],0],
  ['C','Computer Architecture','Which statement about RISC compared with CISC is correct?',['RISC has a smaller instruction set with mostly fixed-length instructions','RISC instructions are longer and more varied than CISC instructions','RISC requires microcode for every instruction','RISC cannot be pipelined'],0],
  ['C','Computer Architecture','In the Harvard architecture, instructions and data are:',['Held in separate memories with separate buses','Held in the same memory with one bus','Both stored only in CPU registers','Stored only on secondary storage'],0],
  ['C','Computer Architecture','On a little-endian machine, where is the least significant byte of a multi-byte value stored?',['At the lowest address','At the highest address','In a CPU register only','It is split evenly across both ends'],0],
  ['C','Computer Architecture','What is the purpose of memory interleaving?',['To allow several memory banks to be accessed in parallel','To compress data before it is stored','To protect memory against unauthorised access','To convert virtual addresses into physical ones'],0],
  ['C','Computer Architecture','Which unit decodes an instruction and generates the control signals for it?',['Control unit','Arithmetic and logic unit','Accumulator','Memory address register'],0],
  ['C','Computer Architecture','In a direct-mapped cache with 128 lines, which cache line does main-memory block 260 map to?',['4','2','128','260'],0],
  ['C','Computer Architecture','According to Amdahl’s law, what limits the speedup from parallelising a program?',['The fraction of the work that must remain sequential','The clock speed of a single processor','The size of the cache','The width of the data bus'],0],
  ['C','Computer Architecture','What does DMA allow a peripheral to do?',['Transfer data to or from memory without the CPU moving each byte','Execute instructions on behalf of the CPU','Increase the processor clock rate','Translate virtual addresses to physical addresses'],0],
  ['C','Computer Architecture','Which sequence correctly describes an instruction cycle?',['Fetch, decode, execute','Decode, fetch, execute','Execute, fetch, decode','Fetch, execute, decode'],0],
  ['C','Digital Electronics','How many flip-flops are required to build a divide-by-16 counter?',['4','8','16','2'],0],
  ['C','Digital Electronics','A JK flip-flop with J = K = 1 does what on the next clock edge?',['It toggles its output','It holds its output','It sets the output to 1','It enters an invalid state'],0],
  ['C','Digital Electronics','Which input combination is invalid for an SR latch built from NOR gates?',['S = 1, R = 1','S = 0, R = 0','S = 1, R = 0','S = 0, R = 1'],0],
  ['C','Digital Electronics','How many flip-flops are needed for a MOD-10 (decade) counter?',['4','3','10','5'],0],
  ['C','Digital Electronics','What is the value of the Boolean expression A XOR A?',['0','1','A','A\''],0],
  ['C','Digital Electronics','What is the borrow output of a half subtractor computing A - B?',['A\'.B','A.B','A.B\'','A + B'],0],
  ['C','Digital Electronics','What is the carry-out expression of a full adder with inputs A, B and Cin?',['A.B + B.Cin + A.Cin','A.B.Cin','A XOR B XOR Cin','A + B + Cin'],0],
  ['C','Digital Electronics','What is the main difference between a combinational and a sequential circuit?',['A sequential circuit’s output depends on past inputs as well as present ones','A combinational circuit needs a clock but a sequential one does not','A sequential circuit cannot contain logic gates','A combinational circuit can store data'],0],
  ['C','Digital Electronics','What does an encoder do?',['It converts an active input line into a coded binary output','It converts a coded binary input into one active output line','It selects one of several inputs to pass to a single output','It stores one bit of data'],0],
  ['C','Digital Electronics','What is the purpose of a Karnaugh map?',['To simplify a Boolean expression by grouping adjacent minterms','To measure the propagation delay of a gate','To convert decimal numbers to binary','To test a flip-flop for correct operation'],0],
  ['C','Digital Electronics','What does a tri-state buffer add beyond a normal buffer?',['A high-impedance state that disconnects its output','The ability to invert its input','The ability to store a bit','A built-in clock input'],0],
  ['C','Digital Electronics','A demultiplexer does what?',['Routes a single input to one of several outputs','Selects one of several inputs to pass to one output','Adds two binary numbers','Converts analogue signals into digital ones'],0],
  ['C','Digital Electronics','How many flip-flops does a 4-bit shift register contain?',['4','2','8','16'],0],
  ['C','Digital Electronics','Compared with TTL, CMOS logic is known for:',['Much lower static power consumption','Much higher static power consumption','Being unable to work above 1 MHz','Requiring no supply voltage at all'],0],
  ['C','Digital Electronics','In a ripple counter, why does the maximum counting speed fall as stages are added?',['Each stage is clocked by the previous one, so delays accumulate','The flip-flops need more supply voltage','The count sequence becomes non-binary','The counter switches to decimal counting'],0],
  ['C','Digital Electronics','Subtraction in digital systems is usually performed by:',['Adding the two’s complement of the subtrahend','Using a dedicated subtract-only circuit with no adder','Converting both numbers to decimal first','Shifting both operands right'],0],
  ['C','Digital Electronics','The output of a two-input NAND gate is 0 only when:',['Both inputs are 1','Both inputs are 0','Exactly one input is 1','The inputs are different'],0],
  ['C','Microprocessors','What is the width of the 8085 data bus?',['8 bits','16 bits','20 bits','4 bits'],0],
  ['C','Microprocessors','How much memory can the 8085 address directly?',['64 KB','1 MB','16 KB','4 GB'],0],
  ['C','Microprocessors','How many flags does the 8085 flag register hold?',['5','4','8','6'],0],
  ['C','Microprocessors','What is the width of the 8085 program counter?',['16 bits','8 bits','20 bits','4 bits'],0],
  ['C','Microprocessors','Which 8085 interrupt is non-maskable?',['TRAP','RST 7.5','RST 6.5','INTR'],0],
  ['C','Microprocessors','What does the 8085 instruction NOP do?',['Nothing, apart from consuming one machine cycle','Halts the processor until a reset','Clears the accumulator','Disables all interrupts'],0],
  ['C','Microprocessors','What does the 8085 HLT instruction do?',['Stops execution and leaves the buses in a high-impedance state','Skips the next instruction','Resets the program counter to zero','Saves all registers on the stack'],0],
  ['C','Microprocessors','What is the width of the 8086 data bus?',['16 bits','8 bits','20 bits','32 bits'],0],
  ['C','Microprocessors','How much memory can the 8086 address?',['1 MB','64 KB','16 MB','4 GB'],0],
  ['C','Microprocessors','How does the 8086 compute a physical address?',['Segment value shifted left by 4 bits, plus the offset','Segment value plus the offset, with no shift','Segment value multiplied by the offset','Offset shifted left by 4 bits, plus the segment value'],0],
  ['C','Microprocessors','How many segment registers does the 8086 have?',['4','2','6','8'],0],
  ['C','Microprocessors','In the 8086, which unit fetches instructions ahead of time into a queue?',['The bus interface unit','The execution unit','The arithmetic and logic unit','The segment register file'],0],
  ['C','Microprocessors','What is a T-state in 8085 terminology?',['One clock period, the smallest unit of processor timing','The time taken by a complete instruction','The time taken to fetch one full instruction','The delay before an interrupt is recognised'],0],
  ['C','Microprocessors','In the 8085, what is the ALE signal used for?',['To latch the lower address byte from the multiplexed bus','To signal that an interrupt has been accepted','To select between memory and I/O','To reset the processor'],0],
  ['C','Microprocessors','Which 8085 register pair is used by default as the memory pointer for instructions such as MOV A, M?',['HL','BC','DE','SP'],0],
  ['C','Microprocessors','What does the 8085 stack pointer do during a PUSH operation?',['It is decremented before each byte is stored','It is incremented before each byte is stored','It stays fixed while the data is written','It is reset to zero'],0],
]

# ================================================================
#  SET 11 — Sections A + B (100 questions)
#  Laid out to the blueprint of a third-party 2027 practice paper:
#  Section A  English 12, Quant 13, Reasoning 13, Comp Fundamentals 12
#  Section B  C 13, DS 10, OOP 10, OS & Networking 11, Big Data & AI 6
#  The questions themselves are our own.
# ================================================================
s11_data = [
  ['A','English','Read the following passage and answer the questions that follow.\n\nWhen a team ships software in a hurry, it often takes shortcuts: a function is copied instead\nof being generalised, a test is skipped, a configuration value is hard-coded. Each shortcut buys\ntime now and charges for it later, because the next change to that part of the system costs more\nthan it should have. Developers call this technical debt. The analogy is deliberate: like a\nfinancial debt, it carries interest, and the interest is paid in the slower delivery of every\nsubsequent feature. What makes the metaphor imperfect is that the lender is invisible. No one\nsends a statement, so a team can accumulate debt for years without noticing, until the day a\nroutine change takes a fortnight. The prudent response is neither to refuse all shortcuts nor to\ntake them freely, but to record each one and repay it before the interest compounds.\n\nWhat is the central point of the passage?',['Shortcuts taken to save time make later changes more expensive, so they should be tracked and repaid','Software teams should never take shortcuts under any circumstances','Technical debt is identical in every respect to a financial debt','Hard-coding configuration values is the main cause of project failure'],0],
  ['A','English','(Passage above) As used in the passage, "interest" most nearly means:',['The extra cost paid over time','Curiosity about a subject','A share in ownership','An advantage gained'],0],
  ['A','English','(Passage above) Why does the author call the metaphor "imperfect"?',['Because no lender sends a statement, so the debt can go unnoticed','Because software teams never actually borrow money','Because interest rates on real loans change over time','Because the debt can always be repaid instantly'],0],
  ['A','English','(Passage above) The word "prudent" in the last sentence is closest in meaning to:',['Sensible','Reluctant','Generous','Hasty'],0],
  ['A','English','Choose the SYNONYM of CANDID.',['Frank','Secretive','Hesitant','Elaborate'],0],
  ['A','English','Choose the SYNONYM of CURTAIL.',['Reduce','Extend','Complicate','Postpone'],0],
  ['A','English','Choose the ANTONYM of SCARCE.',['Abundant','Rare','Limited','Sparse'],0],
  ['A','English','Fill in the blank: The server crashed during the demonstration; ______, the audience was understanding.',['nevertheless','therefore','because','hence'],0],
  ['A','English','Fill in the blank: She has worked here ______ 2019.',['since','for','from','during'],0],
  ['A','English','Identify the part that contains the error:\n"Neither the manager / nor the engineers / was aware / of the change."',['was aware','Neither the manager','nor the engineers','of the change'],0],  # options were bare letters A-D, which read badly next to the option labels
  ['A','English','What does the idiom "to move the goalposts" mean?',['To change the rules or targets after work has begun','To make rapid progress towards a target','To abandon a project entirely','To share a task between two teams'],0],
  ['A','English','Choose the grammatically correct sentence.',['If he had tested the code, he would have found the bug.','If he would have tested the code, he would have found the bug.','If he has tested the code, he would have found the bug.','If he tested the code, he would have found the bug.'],0],
  ['A','Quantitative Aptitude','A’s salary is 25% less than B’s. By what percent is B’s salary more than A’s?',['33 1/3%','25%','20%','30%'],0],
  ['A','Quantitative Aptitude','A can finish a task in 12 days and B in 24 days. Working together, how long will they take?',['8 days','6 days','18 days','36 days'],0],
  ['A','Quantitative Aptitude','A train 150 m long crosses a platform 350 m long in 20 seconds. Find its speed in km/h.',['90 km/h','72 km/h','100 km/h','80 km/h'],0],
  ['A','Quantitative Aptitude','Find the compound interest on Rs.10,000 at 12% per annum for 2 years.',['Rs.2,544','Rs.2,400','Rs.2,520','Rs.2,644'],0],
  ['A','Quantitative Aptitude','An article is marked 25% above cost and then sold at a 12% discount. What is the profit percent?',['10%','13%','12%','15%'],0],
  ['A','Quantitative Aptitude','The average of five consecutive even numbers is 36. What is the largest of them?',['40','38','42','44'],0],
  ['A','Quantitative Aptitude','A fair coin is tossed three times. What is the probability of getting at least two heads?',['1/2','3/8','1/4','5/8'],0],
  ['A','Quantitative Aptitude','In how many ways can a team of 4 be chosen from 9 players?',['126','36','3024','84'],0],
  ['A','Quantitative Aptitude','The HCF of two numbers is 15 and their LCM is 450. If one number is 90, find the other.',['75','60','100','45'],0],
  ['A','Quantitative Aptitude','What is the remainder when 3^20 is divided by 5?',['1','2','3','4'],0],
  ['A','Quantitative Aptitude','60 litres of a mixture contains milk and water in the ratio 5:1. How much water must be added to make the ratio 5:2?',['10 litres','12 litres','6 litres','15 litres'],0],
  ['A','Quantitative Aptitude','A pipe fills a tank in 10 hours while a leak at the bottom empties it in 15 hours. With both acting, how long does the tank take to fill?',['30 hours','25 hours','6 hours','12 hours'],0],
  ['A','Quantitative Aptitude','The present ages of A and B are in the ratio 4:5. After 8 years the ratio becomes 6:7. What is A’s present age?',['16 years','12 years','20 years','24 years'],0],
  ['A','Reasoning','Find the next term in the series: 3, 7, 15, 31, 63, ?',['127','95','115','125'],0],
  ['A','Reasoning','Find the next term in the series: 5, 8, 14, 26, 50, ?',['98','86','100','94'],0],
  ['A','Reasoning','Find the next term in the series: C, E, H, L, Q, ?',['W','V','X','U'],0],
  ['A','Reasoning','In a code each letter is replaced by its opposite in the alphabet (A becomes Z, B becomes Y, and so on). How is WARM written in that code?',['DZIN','DZRN','CZIM','DYIN'],0],
  ['A','Reasoning','Pointing to a girl, Raj said, "She is the only daughter of my mother’s brother." How is the girl related to Raj?',['Cousin','Sister','Niece','Aunt'],0],
  ['A','Reasoning','A man walks 6 km east, turns left and walks 8 km, then turns left again and walks 6 km. Where is he with respect to his starting point?',['8 km north','8 km south','6 km east','14 km north'],0],
  ['A','Reasoning','Statements: All compilers are tools. Some tools are expensive.\nConclusions:\n  I.  Some compilers are expensive.\n  II. Some tools are compilers.\nWhich conclusion(s) follow?',['Only II follows','Only I follows','Both I and II follow','Neither follows'],0],
  ['A','Reasoning','Find the odd one out: Linux, Windows, Oracle, macOS',['Oracle','Linux','Windows','macOS'],0],
  ['A','Reasoning','Nibble : 4 :: Byte : ?',['8','16','2','32'],0],
  ['A','Reasoning','If 1 January 2027 is a Friday, what day of the week is 26 January 2027?',['Tuesday','Monday','Wednesday','Sunday'],0],
  ['A','Reasoning','What is the angle between the hour and minute hands of a clock at 4:20?',['10 degrees','20 degrees','0 degrees','30 degrees'],0],
  ['A','Reasoning','Five friends P, Q, R, S and T sit in a row facing north.\nR sits at the extreme right. P sits third from the left.\nQ sits immediately to the left of P. T is not at either end.\nWho sits at the extreme left?',['S','Q','T','P'],0],
  ['A','Reasoning','In a class of 45 students, Mohan ranks 18th from the top. What is his rank from the bottom?',['28th','27th','29th','26th'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the binary equivalent of the decimal number 58?',['111010','110110','111100','101110'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the decimal value of the hexadecimal number 2C?',['44','42','46','28'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the 8-bit two’s complement representation of -34?',['11011110','11011101','00100010','10100010'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following memories retains its contents when power is switched off?',['ROM','RAM','Cache','CPU register'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the main purpose of cache memory?',['To hold recently used data so the CPU waits less often for main memory','To store files permanently when the machine is switched off','To increase the total addressable memory of the system','To hold the operating system kernel for the whole session'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which statement describes an interpreter correctly?',['It translates and executes the program one statement at a time','It translates the whole program into an executable file before running it','It converts assembly mnemonics into machine code','It combines object files into a single executable'],0],
  ['A','Computer Fundamentals & Concepts of Programming','In a flowchart, what does an oval represent?',['The start or the end of the flow','A decision','A process step','Input or output'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What is the worst-case time complexity of linear search over n elements?',['O(n)','O(log n)','O(1)','O(n^2)'],0],
  ['A','Computer Fundamentals & Concepts of Programming','Which of the following is application software?',['A spreadsheet package','A device driver','An assembler','A disk defragmenter'],0],
  ['A','Computer Fundamentals & Concepts of Programming','According to De Morgan’s law, NOT (A OR B) is equivalent to:',['(NOT A) AND (NOT B)','(NOT A) OR (NOT B)','A AND B','NOT (A AND B)'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What does the following pseudocode print?\n\nSET s = 0\nFOR i = 1 TO 5 DO\n    IF i MOD 2 = 1 THEN\n        SET s = s + i\n    END IF\nEND FOR\nPRINT s',['9','15','6','25'],0],
  ['A','Computer Fundamentals & Concepts of Programming','What does the following pseudocode print when n = 407?\n\nSET rev = 0\nWHILE n > 0 DO\n    SET rev = rev * 10 + (n MOD 10)\n    SET n = n DIV 10\nEND WHILE\nPRINT rev',['704','407','74','11'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 23, b = 4;\n    printf("%d %d", a / b, a % b);\n    return 0;\n}',['5 3','5 4','4 3','5.75 3'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#include <string.h>\nint main() {\n    char s[] = "DATA";\n    printf("%d %d", (int)sizeof(s), (int)strlen(s));\n    return 0;\n}',['5 4','4 4','5 5','4 5'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a[] = {10, 20, 30, 40, 50};\n    int *p = a + 1;\n    printf("%d", *(p + 2) + *p);\n    return 0;\n}',['60','50','70','40'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint f(void) {\n    static int c = 10;\n    c += 5;\n    return c;\n}\nint main() {\n    printf("%d ", f());\n    printf("%d ", f());\n    printf("%d", f());\n    return 0;\n}',['15 20 25','15 15 15','10 15 20','25 25 25'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int s = 0;\n    for (int i = 1; i <= 12; i++)\n        if (i % 4) s += i;\n    printf("%d", s);\n    return 0;\n}',['54','78','42','66'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main(){\n    int n=2;\n    switch(n){\n        case 1: printf("P");\n        case 2: printf("Q");\n        case 3: printf("R"); break;\n        case 4: printf("S");\n    }\n    return 0;\n}',['QR','Q','QRS','PQR'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int x = 12, y = 10;\n    printf("%d", x & y | 3);\n    return 0;\n}',['11','8','15','3'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint f(int n){ return n<=1 ? 1 : n*f(n-2); }\nint main(){ printf("%d", f(6)); return 0; }',['48','720','36','120'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int i = 0;\n    while (i++ < 4);\n    printf("%d", i);\n    return 0;\n}',['5','4','6','0'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','Which standard library function allocates memory and clears it to zero?',['calloc()','malloc()','realloc()','memset()'],0],
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    char c = \'P\';\n    c += 5;\n    printf("%c %d", c, c);\n    return 0;\n}',['U 85','P 85','U 80','V 85'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\n#define SQ(x) x*x\nint main() {\n    printf("%d", SQ(3+2));\n    return 0;\n}',['11','25','13','10'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','C Programming','What is the output?\n#include <stdio.h>\nint main() {\n    int a = 0, b = 7;\n    if (a && ++b) ;\n    printf("%d %d", a, b);\n    return 0;\n}',['0 7','0 8','1 8','0 0'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','Data Structures','Evaluate the postfix expression: 6 2 / 5 3 - *',['6','9','4','12'],0],
  ['B','Data Structures','What is the postfix form of the infix expression A + B * C - D?',['A B C * + D -','A B + C * D -','A B C + * D -','A B C D * + -'],0],
  ['B','Data Structures','In a circular queue of capacity n implemented with front and rear indices and one slot left empty, what indicates that the queue is full?',['(rear + 1) % n == front','rear == front','rear == n - 1','front == 0'],0],
  ['B','Data Structures','How many edges does a tree with n nodes have?',['n - 1','n','n + 1','2n'],0],
  ['B','Data Structures','The values 40, 20, 60, 10, 30 are inserted in that order into an empty binary search tree. What does a postorder traversal print?',['10 30 20 60 40','10 20 30 40 60','40 20 10 30 60','10 20 30 60 40'],0],
  ['B','Data Structures','Which of the following sorting algorithms is stable?',['Merge sort','Quicksort','Heap sort','Selection sort'],0],
  ['B','Data Structures','Keys 18, 25, 11 and 32 are inserted in that order into a hash table of size 7 using h(k) = k % 7 with linear probing. At which index does 32 end up?',['0','6','5','3'],0],
  ['B','Data Structures','What is the time complexity of inserting a node at the head of a singly linked list?',['O(1)','O(n)','O(log n)','O(n log n)'],0],
  ['B','Data Structures','Which data structure does breadth-first traversal of a graph use?',['Queue','Stack','Priority queue','Hash table'],0],
  ['B','Data Structures','What is the maximum number of comparisons a binary search makes on a sorted array of 2000 elements?',['11','10','12','2000'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass X {\npublic:\n    X() { cout << "1"; }\n    ~X() { cout << "2"; }\n};\nclass Y : public X {\npublic:\n    Y() { cout << "3"; }\n    ~Y() { cout << "4"; }\n};\nint main() {\n    { Y y; }\n    cout << ".";\n    return 0;\n}',['1342.','1324.','3142.','1234.'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass B {\npublic:\n    virtual void f() { cout << "Bf"; }\n    void g() { cout << "Bg"; }\n};\nclass D : public B {\npublic:\n    void f() override { cout << "Df"; }\n    void g() { cout << "Dg"; }\n};\nint main() {\n    B *p = new D();\n    p->f();\n    p->g();\n    return 0;\n}',['DfBg','BfBg','DfDg','BfDg'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','OOP Concepts using C++','A C++ class containing at least one pure virtual function is called:',['An abstract class','A friend class','A static class','A template class'],0],
  ['B','OOP Concepts using C++','Which of the following is an example of compile-time polymorphism?',['Function overloading','Virtual functions','Function overriding','Dynamic binding'],0],
  ['B','OOP Concepts using C++','In C++, what is the default access specifier for members of a class declared with the keyword class?',['private','public','protected','There is no default'],0],
  ['B','OOP Concepts using C++','Why must a copy constructor take its parameter by reference?',['Passing by value would require a copy, which would call the copy constructor endlessly','Because references use less memory than values','Because a copy constructor cannot have any parameters','Because the compiler forbids value parameters in constructors'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nclass C {\npublic:\n    static int n;\n    C() { n++; }\n};\nint C::n = 0;\nint main() {\n    C a, b, c, d;\n    cout << C::n;\n    return 0;\n}',['4','1','0','3'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','OOP Concepts using C++','Which of the following operators CANNOT be overloaded in C++?',['::','+','[]','<<'],0],
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nint area(int l, int b = 5) {\n    return l * b;\n}\nint main() {\n    cout << area(4) << " " << area(4, 3);\n    return 0;\n}',['20 12','20 20','12 12','9 12'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','OOP Concepts using C++','What is the output?\n#include <iostream>\nusing namespace std;\nvoid f(int &a, int b) {\n    a = a + b;\n    b = a + b;\n}\nint main() {\n    int x = 3, y = 4;\n    f(x, y);\n    cout << x << " " << y;\n    return 0;\n}',['7 4','7 11','3 4','3 11'],0],  # code reflowed to fit a phone screen; output re-verified
  ['B','Operating Systems & Networking','Which of the following is NOT one of the four necessary conditions for deadlock?',['Starvation','Mutual exclusion','Hold and wait','Circular wait'],0],
  ['B','Operating Systems & Networking','What is the purpose of the Banker’s algorithm?',['To avoid deadlock by granting a request only if the system stays in a safe state','To detect deadlock after it has already occurred','To schedule processes by shortest remaining time','To decide which page to replace on a page fault'],0],
  ['B','Operating Systems & Networking','Four processes arrive together with CPU bursts of 12, 4, 8 and 16 ms. Under non-preemptive shortest-job-first scheduling, what is the average waiting time?',['10 ms','12 ms','8 ms','15 ms'],0],
  ['B','Operating Systems & Networking','A process references pages 1, 2, 3, 4, 1, 2, 5, 1, 2, 3 with three frames and FIFO replacement. How many page faults occur?',['8','7','9','10'],0],
  ['B','Operating Systems & Networking','When does thrashing occur in a virtual memory system?',['When processes spend more time paging than executing','When two processes write to the same page at once','When the page table grows larger than one frame','When a process exceeds its CPU time quantum'],0],
  ['B','Operating Systems & Networking','How many times is "hi" printed by the following program?\n#include <stdio.h>\n#include <unistd.h>\nint main() {\n    fork(); fork(); fork();\n    printf("hi\\n");\n    return 0;\n}',['8','3','6','4'],0],
  ['B','Operating Systems & Networking','Which OSI layer is responsible for routing packets between networks?',['Network layer','Data link layer','Transport layer','Session layer'],0],
  ['B','Operating Systems & Networking','Which port does HTTPS use by default?',['443','80','22','8080'],0],
  ['B','Operating Systems & Networking','How many usable host addresses does a /26 subnet provide?',['62','64','30','126'],0],
  ['B','Operating Systems & Networking','Which protocol maps an IPv4 address to a MAC address on the local network?',['ARP','DNS','DHCP','ICMP'],0],
  ['B','Operating Systems & Networking','What is the correct order of segments in the TCP three-way handshake?',['SYN, SYN-ACK, ACK','SYN, ACK, SYN-ACK','ACK, SYN, SYN-ACK','SYN, FIN, ACK'],0],
  ['B','Basics of Big Data & AI','In the three Vs of Big Data, what does "velocity" refer to?',['The speed at which new data arrives and must be processed','The total volume of stored data','The variety of formats the data arrives in','The trustworthiness of the data'],0],
  ['B','Basics of Big Data & AI','What is the default HDFS block size in Hadoop 2 and later?',['128 MB','64 MB','256 MB','512 MB'],0],
  ['B','Basics of Big Data & AI','In MapReduce, which step groups all values belonging to the same key before reduce runs?',['Shuffle and sort','Map','Split','Commit'],0],
  ['B','Basics of Big Data & AI','Which of the following is a supervised learning task?',['Predicting tomorrow’s temperature from past labelled records','Grouping customers into segments without any labels','Reducing a data set from 50 features to 2','Learning to play a game from rewards and penalties'],0],
  ['B','Basics of Big Data & AI','A model that performs well on its training data but poorly on unseen data is said to be:',['Overfitted','Underfitted','Normalised','Regularised'],0],
  ['B','Basics of Big Data & AI','MongoDB is an example of which kind of NoSQL database?',['Document store','Key-value store','Column-family store','Graph database'],0],
]

# ================================================================
#  PREPARE SETS — validate, apply key fixes, balance option order
# ================================================================
EXPECTED = {1: 100, 2: 100, 3: 150, 4: 100, 5: 100, 6: 100, 7: 100,
            10: 50, 11: 100,
            8: 50, 9: 50}
RAW = {1: s1_data, 2: s2_data, 3: s3_data, 4: s4_data,
       5: s5_data, 6: s6_data, 7: s7_data, 8: s8_data, 9: s9_data,
       10: s10_data, 11: s11_data}

_prepared = {n: prepare(n, RAW[n], EXPECTED[n]) for n in sorted(RAW)}
SET_DATA = {n: d for n, (d, _) in _prepared.items()}
STATS = {n: s for n, (_, s) in _prepared.items()}

for n, data in SET_DATA.items():
    dist = [0, 0, 0, 0]
    num_dist = [0, 0, 0, 0]
    for row in data:
        dist[row[4]] += 1
        if not is_pinned(row[3]) and numeric_values(row[3]) is not None:
            num_dist[row[4]] += 1
    s = STATS[n]
    print(f"Set {n}: {len(data):3d} questions | key A/B/C/D = "
          f"{dist[0]}/{dist[1]}/{dist[2]}/{dist[3]} | "
          f"{s['numeric']} numeric ascending ({num_dist[0]}/{num_dist[1]}/{num_dist[2]}/{num_dist[3]}), "
          f"{s['positional']} positional, {s['free']} rebalanced")
    spread = max(dist) - min(dist)
    assert spread <= 1, (
        f"Set {n}: answer key is uneven ({dist}); the free questions could not "
        "absorb the fixed ones")

# ================================================================
#  ENCODE ANSWER KEYS
# ================================================================
AK = {n: encode_ak([row[4] for row in data]) for n, data in SET_DATA.items()}

# ================================================================
#  BUILD QUESTION JS
# ================================================================
QS = {n: qs_to_js(n, data) for n, data in SET_DATA.items()}
print(f"Explanations attached: {sum(len(d) for d in SET_DATA.values())} questions")

# ================================================================
#  READ EXISTING HTML
#
#  index.html is a pure output now. It is still read in so that the
#  hand-written page shell (head, screens, modals) survives a rebuild,
#  but no question data is ever scraped back out of it.
# ================================================================
with open(HTML_PATH, 'r', encoding='utf-8') as f:
    html = f.read()

# ================================================================
#  NEW CSS
# ================================================================
NEW_CSS = """
/* ===== CREATOR CARD ===== */
.creator-card {
  background:linear-gradient(135deg,#f8f9ff 0%,#eef2ff 100%);
  border-radius:14px; border:1px solid #c5cae9;
  padding:22px 28px 22px 32px; margin:0 0 24px 0;
  display:flex; align-items:center; justify-content:space-between; gap:20px;
  box-shadow:0 4px 18px rgba(26,35,126,0.09); position:relative; overflow:hidden;
}
.creator-card::before {
  content:''; position:absolute; left:0; top:0; bottom:0; width:5px;
  background:linear-gradient(180deg,#0077b5,#1a237e);
}
.creator-label { font-size:0.7rem; font-weight:700; text-transform:uppercase; letter-spacing:1.2px; color:#5c6bc0; margin-bottom:3px; }
.creator-name  { font-size:1.22rem; font-weight:800; color:#1a237e; letter-spacing:-0.3px; }
.creator-tag   { font-size:0.8rem; color:#0077b5; font-weight:500; margin:4px 0 10px; }
.creator-msg   { font-size:0.86rem; color:#546e7a; line-height:1.6; max-width:440px; }
.creator-li-btn {
  display:inline-flex; align-items:center; gap:9px;
  background:linear-gradient(135deg,#0077b5,#005a8e); color:white; text-decoration:none;
  padding:12px 24px; border-radius:10px; font-size:0.92rem; font-weight:700;
  white-space:nowrap; flex-shrink:0; letter-spacing:0.2px;
  box-shadow:0 4px 12px rgba(0,119,181,0.3); transition:all 0.2s;
}
.creator-li-btn:hover { background:linear-gradient(135deg,#005a8e,#004170); transform:translateY(-1px); box-shadow:0 6px 16px rgba(0,119,181,0.4); }
@media(max-width:600px){
  .creator-card { flex-direction:column; align-items:flex-start; }
}
/* ===== SET SELECTOR ===== */
.set-cards-grid {
  display: grid; grid-template-columns: repeat(2, 1fr);
  gap: 14px; max-width: 660px; width: 100%; margin: 16px 0;
}
@media(max-width:540px){ .set-cards-grid { grid-template-columns: 1fr; } }
.set-card {
  background: rgba(255,255,255,0.12); border: 2px solid rgba(255,255,255,0.2);
  border-radius: 12px; padding: 16px 20px; cursor: pointer; position: relative;
  text-align: left; transition: all 0.15s;
}
.set-card:hover { background: rgba(255,255,255,0.22); border-color: rgba(255,255,255,0.5); transform: translateY(-2px); }
.set-card.selected { background: rgba(255,255,255,0.25); border-color: #fff; box-shadow: 0 0 0 3px rgba(255,255,255,0.3); }
.sc-num  { font-size: 0.73rem; opacity: 0.7; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 3px; }
.sc-name { font-size: 1rem; font-weight: 700; margin-bottom: 4px; }
.sc-meta { font-size: 0.76rem; opacity: 0.8; }
.sc-badge {
  position: absolute; top: 10px; right: 12px;
  font-size: 0.65rem; padding: 2px 9px; border-radius: 10px;
  font-weight: 700; letter-spacing: 0.5px; background: rgba(255,255,255,0.2);
}
.set-card.selected .sc-badge { background: #43a047; }
#set-info-panel { text-align: center; width: 100%; max-width: 660px; }

/* ===== CODE BLOCKS =====
   Code keeps its own monospace block. white-space:pre plus overflow-x:auto
   means a long line scrolls sideways instead of being reflowed or broken
   mid-token, which would change what the code means. */
.code-block {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  font-size: 0.88rem; line-height: 1.5;
  background: #1e1e2e; color: #e6e6f0;
  border-radius: 8px; padding: 12px 14px; margin: 10px 0;
  white-space: pre; overflow-x: auto; word-break: normal; overflow-wrap: normal;
  -webkit-overflow-scrolling: touch; tab-size: 4;
}
.sol-q .code-block { font-size: 0.82rem; padding: 10px 12px; }
@media(max-width:600px){
  .code-block { font-size: 0.76rem; padding: 10px 11px; line-height: 1.45; }
  .sol-q .code-block { font-size: 0.72rem; }
}
@media print {
  /* Light on white: readable on paper and far less ink. */
  .code-block {
    background: #f5f5f5 !important; color: #111 !important;
    border: 1px solid #ccc; white-space: pre-wrap; overflow-x: visible;
  }
}
"""

# ================================================================
#  NEW WAITING SCREEN HTML
# ================================================================
NEW_WAITING = """<div id="waiting-screen">
  <h1>CDAC C-CAT Mock Test</h1>
  <div class="subtitle">Select a Practice Set to Begin</div>
  <div class="set-cards-grid">
    <div class="set-card" id="card-1" onclick="selectSet('1')">
      <div class="sc-badge">Normal</div>
      <div class="sc-num">Practice Set 1</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">English, Quant, Reasoning + CS Fundamentals</div>
    </div>
    <div class="set-card" id="card-2" onclick="selectSet('2')">
      <div class="sc-badge">Advanced</div>
      <div class="sc-num">Practice Set 2</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Harder Quant, Reasoning + Advanced CS Topics</div>
    </div>
    <div class="set-card" id="card-3" onclick="selectSet('3')">
      <div class="sc-badge">Advanced</div>
      <div class="sc-num">Practice Set 3</div>
      <div class="sc-name">Section A + B + C</div>
      <div class="sc-meta">150 Questions &nbsp;&middot;&nbsp; 3 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Sec C: Digital Electronics, Microprocessors &amp; Embedded Systems</div>
    </div>
    <div class="set-card" id="card-4" onclick="selectSet('4')">
      <div class="sc-badge">Advanced</div>
      <div class="sc-num">Practice Set 4</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Original Sample Paper &mdash; Advanced Level</div>
    </div>
    <div class="set-card" id="card-5" onclick="selectSet('5')">
      <div class="sc-badge">Advanced</div>
      <div class="sc-num">Practice Set 5</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">IoT, AI Passages + Advanced CS Topics</div>
    </div>
    <div class="set-card" id="card-6" onclick="selectSet('6')">
      <div class="sc-badge" style="background:#7b1fa2;">Advanced Pro</div>
      <div class="sc-num">Practice Set 6</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Blockchain, Quantum, AVL, Banker\'s, Backprop</div>
    </div>
    <div class="set-card" id="card-7" onclick="selectSet('7')">
      <div class="sc-badge" style="background:#b71c1c;">Advanced Pro Max</div>
      <div class="sc-num">Practice Set 7</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Push your limits — maximum C-CAT difficulty</div>
    </div>
    <div class="set-card" id="card-8" onclick="selectSet('8')">
      <div class="sc-badge" style="background:#00695c;">Section A</div>
      <div class="sc-num">Section A Paper</div>
      <div class="sc-name">Section A only</div>
      <div class="sc-meta">50 Questions &nbsp;&middot;&nbsp; 1 Hour</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">English, Quant, Reasoning, Computer Fundamentals</div>
    </div>
    <div class="set-card" id="card-11" onclick="selectSet('11')">
      <div class="sc-badge" style="background:#0277bd;">Full Mock</div>
      <div class="sc-num">Practice Set 11</div>
      <div class="sc-name">Section A + B</div>
      <div class="sc-meta">100 Questions &nbsp;&middot;&nbsp; 2 Hours</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Built to the official section blueprint</div>
    </div>
    <div class="set-card" id="card-10" onclick="selectSet('10')">
      <div class="sc-badge" style="background:#ad1457;">Section C</div>
      <div class="sc-num">Section C Paper</div>
      <div class="sc-name">Section C only</div>
      <div class="sc-meta">50 Questions &nbsp;&middot;&nbsp; 1 Hour</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">Computer Architecture, Digital Electronics, Microprocessors</div>
    </div>
    <div class="set-card" id="card-9" onclick="selectSet('9')">
      <div class="sc-badge" style="background:#4527a0;">Section B</div>
      <div class="sc-num">Section B Paper</div>
      <div class="sc-name">Section B only</div>
      <div class="sc-meta">50 Questions &nbsp;&middot;&nbsp; 1 Hour</div>
      <div class="sc-meta" style="font-size:0.7rem;opacity:0.65;margin-top:3px;">C, Data Structures, C++/OOP, OS &amp; Networking, Big Data/AI</div>
    </div>
  </div>
  <div id="set-info-panel" style="display:none">
    <div class="info-grid" id="set-info-grid"></div>
    <button id="start-now-btn" onclick="startExam()" style="display:none;margin-top:18px;">Start Exam Now &#x25B6;</button>
  </div>
  <div style="margin-top:32px;opacity:0.45;font-size:0.75rem;letter-spacing:0.5px;">Prepared by &nbsp;<strong style="opacity:1;letter-spacing:1px;">Mohd Wamique (ex-CDACian)</strong></div>
</div>"""

# ================================================================
#  NEW JAVASCRIPT
# ================================================================
NEW_JS = r"""// ================================================================
//  CONFIG
// ================================================================
const CFG = {
  startTime: null,
  secDuration: 3600,
  marking: { correct: 3, wrong: -1 },
  submitEndpoint: 'https://formspree.io/f/xvzjgery'
};

// ================================================================
//  PRACTICE SETS
// ================================================================
const _K = [0x4D,0x77,0x51,0x7C,0x63,0x58,0x4F,0x52,0x71,0x39];

const SETS = {
  '1': { name:'Practice Set 1', level:'Normal', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S1_AK__', questions:[
  __S1_Q__
  ]},
  '2': { name:'Practice Set 2', level:'Advanced', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S2_AK__', questions:[
  __S2_Q__
  ]},
  '3': { name:'Practice Set 3', level:'Advanced + Section C', totalQ:150, sections:['A','B','C'], maxScore:450,
         ak:'__S3_AK__', questions:[
  __S3_Q__
  ]},
  '4': { name:'Practice Set 4', level:'Advanced', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S4_AK__', questions:[
  __S4_Q__
  ]},
  '5': { name:'Practice Set 5', level:'Advanced', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S5_AK__', questions:[
  __S5_Q__
  ]},
  '6': { name:'Practice Set 6', level:'Advanced Pro', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S6_AK__', questions:[
  __S6_Q__
  ]},
  '7': { name:'Practice Set 7', level:'Advanced Pro Max', totalQ:100, sections:['A','B'], maxScore:300,
         ak:'__S7_AK__', questions:[
  __S7_Q__
  ]},
  '8': { name:'Section A Paper', level:'Section A only', totalQ:50, sections:['A'], maxScore:150,
         ak:'__S8_AK__', questions:[
  __S8_Q__
  ]},
  '9': { name:'Section B Paper', level:'Section B only', totalQ:50, sections:['B'], maxScore:150,
         ak:'__S9_AK__', questions:[
  __S9_Q__
  ]},
  '10': { name:'Section C Paper', level:'Section C only', totalQ:50, sections:['C'], maxScore:150,
          ak:'__S10_AK__', questions:[
  __S10_Q__
  ]},
  '11': { name:'Practice Set 11', level:'Full mock, official blueprint', totalQ:100, sections:['A','B'], maxScore:300,
          ak:'__S11_AK__', questions:[
  __S11_Q__
  ]}
};

// Largest question count across all sets — sizes the state arrays.
const MAXQ = Math.max.apply(null, Object.keys(SETS).map(k => SETS[k].totalQ));

let CQ = [], CAK = [];

function initCurrentSet() {
  const set = SETS[S.selectedSet];
  CQ = set.questions;
  const b = atob(set.ak);
  CAK = Array.from(b).map((c,i) => (c.charCodeAt(0) ^ _K[i % _K.length]) - 65);
}

// ================================================================
//  STATE
// ================================================================
// v6: the answer keys were rebalanced, so older saved attempts are not
// comparable and are deliberately not resumed.
const SK = 'ccat_v6_' + (CFG.startTime || 'open');
let S = {
  selectedSet: null,
  sec: 'A', cur: 0,
  ans: new Array(MAXQ).fill(null),
  vis: new Array(MAXQ).fill(false),
  mrk: new Array(MAXQ).fill(false),
  tA: CFG.secDuration, tB: CFG.secDuration, tC: CFG.secDuration,
  doneSecs: [], done: false,
  nickname: '', startedAt: null
};
let ticker = null;

// ================================================================
//  HELPERS
// ================================================================
// The sections this set actually contains, in order. Single-section papers
// (Section A only, Section B only) rely on these rather than on a fixed
// A -> B -> C progression.
function setSections() { return SETS[S.selectedSet].sections; }
function firstSection()  { return setSections()[0]; }
function nextSection(sec) {
  const secs = setSections();
  const i = secs.indexOf(sec);
  return (i >= 0 && i + 1 < secs.length) ? secs[i + 1] : null;
}
function secTimeLeft(sec) { return sec === 'A' ? S.tA : sec === 'B' ? S.tB : S.tC; }

// Derived from the loaded questions rather than hardcoded at 50 per section,
// so a future set is free to use a different section size.
function getSectionRange(sec) {
  let start = -1, end = -1;
  for (let i = 0; i < CQ.length; i++) {
    if (CQ[i].s === sec) { if (start < 0) start = i; end = i; }
  }
  return start < 0 ? [0, -1] : [start, end];
}

function sectionCount(sec) {
  const [start, end] = getSectionRange(sec);
  return end < start ? 0 : end - start + 1;
}

function renderQText(s) {
  return s.replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>');
}

// A question's prose, its code block and any trailing prompt, in that order.
// escH keeps the code verbatim; the <pre> keeps its spacing and lets it scroll.
function renderStem(q) {
  let html = q.q ? renderQText(q.q) : '';
  if (q.code) html += '<pre class="code-block">' + escH(q.code) + '</pre>';
  if (q.q2)   html += renderQText(q.q2);
  return html;
}

function escH(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// ================================================================
//  SET SELECTION
// ================================================================
function selectSet(id) {
  document.querySelectorAll('.set-card').forEach(c => c.classList.remove('selected'));
  const card = document.getElementById('card-' + id);
  if (card) card.classList.add('selected');
  // Always reset state when user picks a set from the home screen
  S = { selectedSet: id, sec: SETS[id].sections[0], cur: 0,
        ans: new Array(MAXQ).fill(null), vis: new Array(MAXQ).fill(false), mrk: new Array(MAXQ).fill(false),
        tA: CFG.secDuration, tB: CFG.secDuration, tC: CFG.secDuration,
        doneSecs: [], done: false, nickname: '', startedAt: null };
  initCurrentSet();
  saveS();
  showSetInfoPanel(id);
  document.getElementById('start-now-btn').style.display = 'inline-block';
}

function showSetInfoPanel(id) {
  const set = SETS[id];
  document.getElementById('set-info-grid').innerHTML =
    '<div class="info-tile"><div class="val">'+set.totalQ+'</div><div class="lbl">Questions</div></div>' +
    '<div class="info-tile"><div class="val">'+set.sections.length+' Hr'+(set.sections.length>1?'s':'')+'</div><div class="lbl">Duration</div></div>' +
    '<div class="info-tile"><div class="val">+3 / −1</div><div class="lbl">Marking</div></div>' +
    '<div class="info-tile"><div class="val">Sec '+set.sections.join('+')+'</div><div class="lbl">Sections</div></div>';
  document.getElementById('set-info-panel').style.display = 'block';
}

// ================================================================
//  BOOT
// ================================================================
window.addEventListener('load', () => {
  loadS();
  if (S.selectedSet) initCurrentSet();

  // Only resume a session that was actively in progress (nickname was entered and exam started)
  const inProgress = S.startedAt !== null && S.selectedSet;
  if (inProgress) {
    if (S.done) { showResults(); return; }
    // Resume at the first section of this set that has not been submitted.
    const doneSecs = S.doneSecs || [];
    const pending = setSections().find(s => doneSecs.indexOf(s) === -1);
    if (pending) { enterSection(pending); return; }
    showResults(); return;
  }

  // No active session — show home screen clean; remember which set was last picked
  const lastSet = S.selectedSet;
  S = { selectedSet: lastSet || null, sec: lastSet ? SETS[lastSet].sections[0] : 'A', cur: 0,
        ans: new Array(MAXQ).fill(null), vis: new Array(MAXQ).fill(false), mrk: new Array(MAXQ).fill(false),
        tA: CFG.secDuration, tB: CFG.secDuration, tC: CFG.secDuration,
        doneSecs: [], done: false, nickname: '', startedAt: null };
  if (lastSet) saveS();

  if (lastSet) {
    document.querySelectorAll('.set-card').forEach(c => c.classList.remove('selected'));
    const card = document.getElementById('card-' + lastSet);
    if (card) card.classList.add('selected');
    showSetInfoPanel(lastSet);
    document.getElementById('start-now-btn').style.display = 'inline-block';
  }
});

function startExam() {
  if (!S.selectedSet) { alert('Please select a practice set first.'); return; }
  document.getElementById('waiting-screen').style.display = 'none';
  const sub = document.getElementById('name-screen-sub');
  if (sub) {
    const set = SETS[S.selectedSet];
    sub.textContent = set.name+' ('+set.level+') | '+set.totalQ+' Questions | '+set.sections.length+' Hour'+(set.sections.length>1?'s':'');
  }
  document.getElementById('name-screen').style.display = 'flex';
}

function checkProceed() {
  const name = document.getElementById('nickname-input').value.trim();
  const checked = document.getElementById('consent-chk').checked;
  document.getElementById('proceed-btn').classList.toggle('ready', name.length > 0 && checked);
}

function proceedToExam() {
  const name = document.getElementById('nickname-input').value.trim();
  if (!name) return;
  S.nickname = name; S.startedAt = Date.now(); saveS(true);
  document.getElementById('name-screen').style.display = 'none';
  enterSection(firstSection());
}

function enterSection(sec) {
  S.sec = sec;
  const [start] = getSectionRange(sec);
  S.cur = start; S.vis[start] = true;
  document.getElementById('waiting-screen').style.display = 'none';
  document.getElementById('name-screen').style.display   = 'none';
  document.getElementById('exam-screen').style.display   = 'flex';
  const nn = document.getElementById('header-nickname');
  if (nn) nn.textContent = S.nickname ? 'Candidate: '+S.nickname : '';
  buildPalette(); renderQ(); runTimer(); saveS();
}

// ================================================================
//  TIMER
// ================================================================
function runTimer() {
  if (ticker) clearInterval(ticker);
  updateTimerUI();
  ticker = setInterval(() => {
    let timeUp = false;
    if      (S.sec==='A') { S.tA--; if (S.tA<=0) { S.tA=0; timeUp=true; } }
    else if (S.sec==='B') { S.tB--; if (S.tB<=0) { S.tB=0; timeUp=true; } }
    else                  { S.tC--; if (S.tC<=0) { S.tC=0; timeUp=true; } }
    if (timeUp) {
      clearInterval(ticker); saveS(true);
      endSection(S.sec, true);
      return;
    }
    const left = S.sec==='A' ? S.tA : S.sec==='B' ? S.tB : S.tC;
    if (left<=300) document.getElementById('timer-display').classList.add('warning');
    updateTimerUI(); saveS();
  }, 1000);
}

function updateTimerUI() {
  const secs = S.sec==='A' ? S.tA : S.sec==='B' ? S.tB : S.tC;
  const m = String(Math.floor(secs/60)).padStart(2,'0');
  const s = String(secs%60).padStart(2,'0');
  document.getElementById('timer-display').textContent = m+':'+s;
  const labels = {
    'A':'Section A — English, Quantitative Aptitude & Reasoning',
    'B':'Section B — Computer Fundamentals, C, DS, OOP, OS, Networking & Big Data/AI',
    'C':'Section C — Digital Electronics, Microprocessors & Embedded Systems'
  };
  const [start, end] = getSectionRange(S.sec);
  const range = end >= start ? ' (Q'+(start+1)+'–'+(end+1)+')' : '';
  document.getElementById('section-label').textContent = (labels[S.sec]||'') + range;
  const total = sectionCount(S.sec);
  const answered = S.ans.slice(start, end+1).filter(x=>x!==null).length;
  document.getElementById('progress-text').textContent = 'Answered: '+answered+' / '+total;
}

// ================================================================
//  SECTION TRANSITION
// ================================================================
function endSection(sec, auto) {
  if ((S.doneSecs || []).indexOf(sec) === -1) (S.doneSecs = S.doneSecs || []).push(sec);
  saveS(true);
  const nextSec = nextSection(sec);
  // Last (or only) section of this paper: go straight to the results.
  if (!nextSec) { submit(); return; }
  const nextLabel = 'Section ' + nextSec;
  document.getElementById('modal-title').textContent = auto ? 'Section '+sec+' Time Up!' : 'Section '+sec+' Submitted';
  document.getElementById('modal-body').textContent  = auto
    ? 'Time for Section '+sec+' has expired. Your answers are saved. Click below to start '+nextLabel+'. A fresh 60-minute timer will begin.'
    : 'You have submitted Section '+sec+' early. You cannot return. Click below to start '+nextLabel+'.';
  document.getElementById('sec-modal-btn').textContent = 'Start '+nextLabel+' →';
  document.getElementById('sec-modal').classList.add('show');
}

function beginNextSection() {
  document.getElementById('sec-modal').classList.remove('show');
  document.getElementById('timer-display').classList.remove('warning');
  const next = nextSection(S.sec);
  if (next) enterSection(next); else submit();
}

function confirmSubmit() {
  const next = nextSection(S.sec);
  if (next) {
    if (confirm('Submit Section '+S.sec+' and move to Section '+next+'? You cannot return.')) {
      clearInterval(ticker); endSection(S.sec, false);
    }
  } else {
    if (confirm('Submit the exam? This is final.')) { clearInterval(ticker); submit(); }
  }
}

function submit() { S.done=true; saveS(true); sendSnapshot(); showResults(); }

// ================================================================
//  PALETTE
// ================================================================
function buildPalette() {
  const [start, end] = getSectionRange(S.sec);
  const g = document.getElementById('palette-grid');
  g.innerHTML = '';
  for (let i=start; i<=end; i++) {
    const b = document.createElement('button');
    b.className = 'palette-btn'; b.textContent = i+1; b.dataset.i = i;
    b.addEventListener('click', () => goTo(i));
    g.appendChild(b);
  }
  refreshPalette();
}

function refreshPalette() {
  const [start, end] = getSectionRange(S.sec);
  let sa=0, sn=0, sm=0, sv=0;
  for (let i=start; i<=end; i++) {
    const b = document.querySelector('.palette-btn[data-i="'+i+'"]');
    if (!b) continue;
    b.className = 'palette-btn';
    const answered=S.ans[i]!==null, marked=S.mrk[i], visited=S.vis[i];
    if (answered && marked) { b.classList.add('ans-marked'); sm++; }
    else if (answered)       { b.classList.add('answered');  sa++; }
    else if (marked)         { b.classList.add('marked');    sm++; }
    else if (visited)        { b.classList.add('visited');   sn++; }
    else                     { sv++; }
    if (i===S.cur) b.classList.add('current');
  }
  document.getElementById('s-ans').textContent=sa;
  document.getElementById('s-not').textContent=sn;
  document.getElementById('s-mrk').textContent=sm;
  document.getElementById('s-nv').textContent=sv;
}

// ================================================================
//  QUESTION RENDERING
// ================================================================
function renderQ() {
  const q = CQ[S.cur];
  if (!q) return;
  document.getElementById('q-number').textContent  = 'Question '+q.id+' of '+CQ.length;
  document.getElementById('q-cat-tag').textContent = q.cat;
  document.getElementById('q-text').innerHTML      = renderStem(q);
  const list = document.getElementById('opts-list');
  list.innerHTML = '';
  ['A','B','C','D'].forEach((lbl, i) => {
    const div = document.createElement('div');
    div.className = 'opt-item'+(S.ans[S.cur]===i?' selected':'');
    div.innerHTML = '<div class="opt-letter">'+lbl+'</div><span></span>';
    div.querySelector('span').innerHTML = renderQText(q.o[i]);
    div.addEventListener('click', () => pick(i));
    list.appendChild(div);
  });
  const rb = document.getElementById('btn-review');
  rb.textContent = S.mrk[S.cur] ? '★ Marked' : 'Mark for Review';
  rb.classList.toggle('on', S.mrk[S.cur]);
  const [start] = getSectionRange(S.sec);
  document.getElementById('btn-prev').disabled = (S.cur===start);
  refreshPalette();
  document.querySelector('.palette-btn[data-i="'+S.cur+'"]')?.scrollIntoView({block:'nearest'});
}

function pick(i) {
  S.ans[S.cur] = (S.ans[S.cur]===i) ? null : i;
  document.querySelectorAll('.opt-item').forEach((el,idx)=>el.classList.toggle('selected',idx===S.ans[S.cur]));
  refreshPalette(); saveS(true);
}

function navigate(dir) {
  const [start,end] = getSectionRange(S.sec);
  const n = S.cur+dir;
  if (n<start||n>end) return;
  S.cur=n; S.vis[n]=true; renderQ(); saveS();
}

function goTo(i) { S.cur=i; S.vis[i]=true; renderQ(); saveS(); }

function toggleReview() {
  S.mrk[S.cur]=!S.mrk[S.cur];
  const rb=document.getElementById('btn-review');
  rb.textContent=S.mrk[S.cur]?'★ Marked':'Mark for Review';
  rb.classList.toggle('on',S.mrk[S.cur]);
  refreshPalette(); saveS();
}

// ================================================================
//  PERSISTENCE
// ================================================================
let _saveTimer = null;
function saveNow() { try { localStorage.setItem(SK,JSON.stringify(S)); } catch(e){} }
// Coalesce bursts of saves (the timer fired one per second, each serialising
// three MAXQ-element arrays) into at most one write every two seconds.
// saveS(true) forces an immediate write for state we cannot afford to lose.
function saveS(flush) {
  if (flush) { if (_saveTimer) { clearTimeout(_saveTimer); _saveTimer = null; } saveNow(); return; }
  if (_saveTimer) return;
  _saveTimer = setTimeout(() => { _saveTimer = null; saveNow(); }, 2000);
}
window.addEventListener('beforeunload', () => saveS(true));
function loadS() {
  try { const d=localStorage.getItem(SK); if(d) Object.assign(S,JSON.parse(d)); } catch(e){}
}

// ================================================================
//  RESULTS
// ================================================================
function calcStats() {
  const set = SETS[S.selectedSet];
  let cor=0, wrg=0, una=0;
  CQ.forEach((q,i) => {
    if (S.ans[i]===null) una++;
    else if (S.ans[i]===CAK[i]) cor++;
    else wrg++;
  });
  const score    = cor*CFG.marking.correct + wrg*CFG.marking.wrong;
  const negMarks = wrg*Math.abs(CFG.marking.wrong);
  // Time spent per section, only for the sections this paper actually has.
  const times = {};
  let totalSec = 0;
  set.sections.forEach(s => {
    const spent = CFG.secDuration - secTimeLeft(s);
    times[s] = spent; totalSec += spent;
  });
  const fmt = s => String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
  return { cor, wrg, una, score, negMarks, times, totalSec, fmt };
}

function showResults() {
  ['waiting-screen','name-screen','exam-screen'].forEach(id => document.getElementById(id).style.display='none');
  document.getElementById('results-screen').style.display='block';
  const set = SETS[S.selectedSet];
  const { cor, wrg, una, score, negMarks, times, totalSec, fmt } = calcStats();
  document.getElementById('res-header').querySelector('p').innerHTML =
    (S.nickname?'Candidate: <strong>'+escH(S.nickname)+'</strong> &nbsp;|&nbsp; ':'')+
    escH(set.name)+' ('+escH(set.level)+') &nbsp;|&nbsp; Marking: +3 correct, −1 wrong';
  const allBtn = document.getElementById('filter-all-btn');
  if (allBtn) allBtn.textContent = 'All '+set.totalQ;
  const secT = set.sections.map(s =>
    '<div class="score-tile" style="border-left:3px solid #1565c0;"><div class="s-val" style="color:#1565c0;">'
    +fmt(times[s])+'</div><div class="s-lbl">Section '+s+' Time</div></div>').join('');
  document.getElementById('score-grid').innerHTML =
    '<div class="score-tile t"><div class="s-val">'+score+'</div><div class="s-lbl">Total Score (max '+set.maxScore+')</div></div>'+
    '<div class="score-tile c"><div class="s-val">'+cor+'</div><div class="s-lbl">Correct (+'+CFG.marking.correct+' each)</div></div>'+
    '<div class="score-tile w"><div class="s-val">'+wrg+'</div><div class="s-lbl">Wrong ('+CFG.marking.wrong+' each)</div></div>'+
    '<div class="score-tile u"><div class="s-val">'+una+'</div><div class="s-lbl">Unattempted</div></div>'+
    '<div class="score-tile" style="border-left:3px solid #b71c1c;"><div class="s-val" style="color:#b71c1c;">−'+negMarks+'</div><div class="s-lbl">Negative Marks</div></div>'+
    secT+
    '<div class="score-tile" style="border-left:3px solid #37474f;"><div class="s-val" style="color:#37474f;">'+fmt(totalSec)+'</div><div class="s-lbl">Total Time Taken</div></div>';
  renderSolutions('all');
}

async function sendSnapshot() {
  if (!CFG.submitEndpoint) return;
  const set = SETS[S.selectedSet];
  const { cor, wrg, una, score, negMarks, times, totalSec, fmt } = calcStats();
  const body = {
    nickname: S.nickname||'(no name)',
    practice_set: set.name+' ('+set.level+')',
    score, correct:cor, wrong:wrg, unattempted:una,
    negative_marks: '-'+negMarks,
    total_time: fmt(totalSec),
    submitted_at: new Date().toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})
  };
  set.sections.forEach(s => { body['section_'+s.toLowerCase()+'_time'] = fmt(times[s]); });
  try {
    await fetch(CFG.submitEndpoint,{
      method:'POST',
      headers:{'Content-Type':'application/json','Accept':'application/json'},
      body:JSON.stringify(body)
    });
  } catch(e){}
}

function renderSolutions(filter) {
  const L = ['A','B','C','D'];
  const container = document.getElementById('sol-list');
  container.innerHTML = '';
  CQ.forEach((q,i) => {
    const ua=S.ans[i], isC=ua===CAK[i], isU=ua===null, isW=!isC&&!isU;
    if (filter==='c'&&!isC) return;
    if (filter==='w'&&!isW) return;
    if (filter==='u'&&!isU) return;
    const status = isC?'✓ Correct':isW?'✗ Wrong (you chose '+L[ua]+')':'— Unattempted';
    const optsH = q.o.map((opt,oi) => {
      let cls='sol-opt';
      if (oi===CAK[i]) cls+=' ca';
      if (oi===ua&&!isC) cls+=' wa';
      return '<span class="'+cls+'">'+L[oi]+': '+renderQText(opt)+'</span>';
    }).join('');
    const secBadge = q.s==='C'?' | Sec C':q.s==='B'?' | Sec B':' | Sec A';
    const d = document.createElement('div');
    d.className = 'sol-item '+(isC?'c':isW?'w':'u');
    d.innerHTML =
      '<div class="sol-meta">Q'+q.id+secBadge+' &nbsp;|&nbsp; '+escH(q.cat)+' &nbsp;|&nbsp; <strong>'+status+'</strong></div>'+
      '<div class="sol-q">'+renderStem(q)+'</div>'+
      '<div class="sol-opts">'+optsH+'</div>'+
      (q.exp?'<div class="sol-exp"><strong>Explanation:</strong> '+renderQText(q.exp)+'</div>':'');
    container.appendChild(d);
  });
}

function restartExam() {
  if (confirm('This will clear your exam and return to the start. Are you sure?')) {
    localStorage.removeItem(SK); window.location.reload();
  }
}

function savePDF() {
  document.querySelectorAll('.f-btn').forEach(b=>b.classList.remove('on'));
  document.querySelector('.f-btn').classList.add('on');
  renderSolutions('all');
  setTimeout(()=>window.print(),150);
}

function filterSol(type,btn) {
  document.querySelectorAll('.f-btn').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on'); renderSolutions(type);
}

// ================================================================
//  SECURITY
// ================================================================
(function(){
  document.addEventListener('contextmenu', e => {
    if (document.getElementById('exam-screen').style.display!=='none') e.preventDefault();
  });
  document.addEventListener('keydown', e => {
    const exam=document.getElementById('exam-screen').style.display!=='none';
    if (!exam) return;
    const bad=(e.key==='F12')||(e.ctrlKey&&e.shiftKey&&['I','J','C'].includes(e.key.toUpperCase()))||(e.ctrlKey&&e.key.toUpperCase()==='U');
    if (bad){e.preventDefault();e.stopPropagation();}
  },true);
  const THRESH=160; let dtOpen=false;
  const isMobile = /Mobi|Android|iPhone|iPad|iPod/i.test(navigator.userAgent) || window.innerWidth <= 768;
  const overlay=document.createElement('div');
  overlay.id='dt-overlay';
  overlay.innerHTML='<div style="background:white;padding:40px 32px;border-radius:12px;text-align:center;max-width:380px;box-shadow:0 8px 32px rgba(0,0,0,0.3)"><div style="font-size:2rem;margin-bottom:12px;">⚠️</div><h2 style="color:#b71c1c;margin-bottom:10px;">Developer Tools Detected</h2><p style="color:#444;line-height:1.6">Close Developer Tools to continue the exam.<br>The timer is still running.</p></div>';
  Object.assign(overlay.style,{display:'none',position:'fixed',inset:'0',background:'rgba(0,0,0,0.85)',zIndex:'9999',alignItems:'center',justifyContent:'center'});
  document.body.appendChild(overlay);
  if (!isMobile) setInterval(()=>{
    const exam=document.getElementById('exam-screen').style.display!=='none';
    if (!exam) return;
    const open=(window.outerWidth-window.innerWidth>THRESH)||(window.outerHeight-window.innerHeight>THRESH);
    if (open!==dtOpen){dtOpen=open;overlay.style.display=open?'flex':'none';}
  },800);
})();"""

# ================================================================
#  APPLY CHANGES TO HTML
# ================================================================

# 1. Add CSS (idempotent: find first generated CSS marker, cut to </style>, reinsert fresh)
_style_end = html.index('</style>')
_cut = _style_end  # default: nothing to cut
for _m in ['/* ==GENERATED_CSS_START== */', '/* ===== CREATOR CARD ===== */', '/* ===== SET SELECTOR ===== */']:
    idx = html.find(_m)
    if 0 < idx < _style_end:
        _cut = min(_cut, idx)
if _cut < _style_end:
    html = html[:_cut] + '</style>' + html[_style_end + len('</style>'):]
html = html.replace('</style>', '/* ==GENERATED_CSS_START== */\n' + NEW_CSS + '\n/* ==GENERATED_CSS_END== */\n</style>', 1)

# 2. Sanity-check that the page shell carries the ids the generated JS drives.
#    These used to be rewritten here by one-time migrations from the original
#    single-set page; that migration is long done, so now we just verify.
for _needed in ('id="name-screen-sub"', 'id="sec-modal-btn"', 'id="score-grid"'):
    assert _needed in html, f"index.html shell is missing {_needed}"

# 3. Replace waiting screen (use comment markers as boundaries to handle nested divs)
ws_start = '<!-- ============ WAITING SCREEN ============ -->'
ws_end   = '<!-- ============ NAME SCREEN'
ws_start_idx = html.index(ws_start)
ws_end_idx   = html.index(ws_end, ws_start_idx)
html = html[:ws_start_idx] + ws_start + '\n' + NEW_WAITING + '\n\n' + html[ws_end_idx:]

# 6. Replace entire res-body inner content (score-grid → sol-list) in one idempotent shot.
# Hardcoding the full block means no matter what garbage accumulated before, we always
# end up with exactly one clean creator card, one filter-bar, and one sol-list.
RES_BODY_INNER = """<div class="score-grid" id="score-grid"></div>
    <div class="creator-card">
      <div>
        <div class="creator-label">Prepared by</div>
        <div class="creator-name">Mohd Wamique</div>
        <div class="creator-tag">ex-CDACian &nbsp;&middot;&nbsp; PG-DESD Alumni</div>
        <div class="creator-msg">Built this to help C-CAT aspirants like you. If it helped your prep, I&rsquo;d love to connect!</div>
      </div>
      <a href="https://www.linkedin.com/in/mohammadwamique/" target="_blank" rel="noopener" class="creator-li-btn">
        <svg viewBox="0 0 24 24" width="16" height="16" fill="white" style="flex-shrink:0"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>
        Connect on LinkedIn
      </a>
    </div>
    <div class="filter-bar">
      <button class="f-btn on" id="filter-all-btn" onclick="filterSol('all',this)">All</button>
      <button class="f-btn"    onclick="filterSol('w',this)">Wrong Only</button>
      <button class="f-btn"    onclick="filterSol('c',this)">Correct Only</button>
      <button class="f-btn"    onclick="filterSol('u',this)">Unattempted</button>
    </div>
    <div class="sol-section-title">Detailed Solutions</div>
    <div id="sol-list"></div>"""
html, _n_res = re.subn(
    r'<div class="score-grid" id="score-grid"></div>.*?<div id="sol-list"></div>',
    lambda m: RES_BODY_INNER,
    html,
    count=1,
    flags=re.DOTALL
)
assert _n_res == 1, "results body block not found in index.html"


# 7. Replace script section
script_pat = re.compile(r'<script>.*?</script>', re.DOTALL)

# Perform substitutions in NEW_JS
final_js = NEW_JS
for _n in sorted(SET_DATA):
    assert f'__S{_n}_AK__' in final_js, f"template has no AK slot for set {_n}"
    final_js = final_js.replace(f'__S{_n}_AK__', AK[_n])
    slot = f'  __S{_n}_Q__\n'
    assert slot in final_js, f"template has no question slot for set {_n}"
    final_js = final_js.replace(slot, '  ' + QS[_n].replace('\n', '\n  ') + '\n')
assert '__S' not in final_js, "an unfilled template slot remains in the generated JS"

# The page is expected to carry exactly one <script> block — the generated one.
# Without this check a second script (analytics, a PDF library) would be
# silently overwritten with a duplicate copy of the exam engine.
_scripts = script_pat.findall(html)
assert len(_scripts) == 1, (
    f"index.html has {len(_scripts)} <script> blocks; the generator replaces "
    "exactly one. Move extra scripts into NEW_JS or give them a src= attribute.")
script_replacement = '<script>\n' + final_js + '\n</script>'
html = script_pat.sub(lambda m: script_replacement, html, count=1)

# ================================================================
#  WRITE OUTPUT
# ================================================================
with open(HTML_PATH, 'w', encoding='utf-8') as f:
    f.write(html)

size_kb = len(html) / 1024
print(f"Done! Written to {HTML_PATH}")
print(f"File size: {size_kb:.1f} KB")
