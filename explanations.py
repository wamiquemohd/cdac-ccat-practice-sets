#!/usr/bin/env python3
"""
Per-question explanations for every C-CAT practice set.

EXPL[set_number][question_number] -> explanation string.

Rules for writing these:
  * Explain WHY the answer is right — state the rule, the formula, or the
    worked steps. Never just restate the option text.
  * Never refer to options by letter ("option B", "answer is C"). The
    generator shuffles option order to keep the answer key balanced, so
    letters are not stable. The results page already highlights the
    correct option visually.
  * Keep it to one or two sentences. Show the arithmetic where it helps.

ANSWER_FIXES[set_number][question_number] -> corrected 0-based answer index,
for questions whose key in the source data was demonstrably wrong. Applied by
generate.py before the answer key is encoded, with the reason recorded here.
"""

# Keys corrected after working each question through. generate.py asserts that
# every entry actually changes something, so stale fixes fail loudly.
ANSWER_FIXES = {
    1: {
        # FRIEND -> HUMJTK uses shifts of +2,+3,+4,+5,+6,+7, so CANDLE -> EDRIRL.
        # The data marked ECPFNG (a uniform +2 shift), which does not reproduce
        # HUMJTK from FRIEND; EDRIRL was sitting in the list as a distractor.
        47: 0,
    },
    2: {
        # 80L at 3:1 is 60 alcohol / 20 water; 3:2 needs 40 water, so 20L is
        # added, not 16L.
        25: 0,
        # "Her mother is the only daughter of my mother" makes the woman's
        # mother Ram's sister, so Ram is her uncle, not her father.
        39: 2,
        # A, B and C are all children of D, and E is D's husband, so A is E's
        # daughter rather than granddaughter.
        43: 1,
        # Bina is 15th from the bottom of 40, i.e. 26th from the top, leaving
        # ranks 13-25 between her and Anil: 13 students, not 14.
        47: 0,
    },
    7: {
        # The hemisphere holds 486pi and each bottle 36pi, so 13.5 bottles'
        # worth of liquid fills only 13 complete bottles, not 14.
        10: 0,
        # The CAP theorem says at most TWO of the three can be guaranteed at
        # once. The data marked "All three simultaneously", which states the
        # exact opposite of the theorem.
        98: 1,
    },
}

EXPL = {
    8: {
        1: "To alleviate is to make a pain or problem less severe, i.e. to relieve it. "
           "Aggravate and intensify mean the opposite, and prolong means to make longer.",
        2: "Obsolete means no longer in use because something newer has replaced it. Its "
           "opposite is current. Outdated, archaic and antiquated are all synonyms of obsolete.",
        3: "Pragmatic means dealing with things in a practical, results-first way rather "
           "than on the basis of theory. Idealistic, theoretical and impractical are its opposites.",
        4: "'Hardly ... when' is a fixed correlative pair, as are 'scarcely ... when' and "
           "'no sooner ... than'. 'Hardly ... than' is a common error.",
        5: "'One of the students' is singular: the verb agrees with 'one', not with the plural "
           "noun in the prepositional phrase. The correct form is 'has forgotten'.",
        6: "The present perfect active 'has approved' becomes 'has been approved' in the passive. "
           "'Is approved' and 'was approved' change the tense, and 'has approved' is still active.",
        7: "The passage ends by stating the practical lesson explicitly: project health depends "
           "on the size and activity of the community rather than on the licence. The other "
           "choices are stronger claims than the passage makes.",
        8: "The critics' point in the passage is that visibility alone guarantees nothing, "
           "because a project with few active maintainers may leave flaws unexamined for years.",
        9: "In context 'defects' are the faults that reviewers find and report, i.e. flaws. "
           "A feature is intentional, so it is not a defect.",
        10: "The passage says several widely used libraries have been maintained by a single "
            "unpaid volunteer, so popularity does not imply thorough review. The remaining "
            "statements are either contradicted by the passage or not discussed in it.",
        11: "'To let the cat out of the bag' means to disclose a secret by accident, usually "
            "before it was meant to be made known.",
        12: "A bibliography is the list of works consulted or cited in a scholarly text. A "
            "biography is an account of a life, an anthology is a collection of writings, and a "
            "catalogue is a list of items such as goods or library holdings.",
        13: "Occurrence takes a double 'c' and a double 'r': occur + r + ence, following the "
            "rule that a stressed final syllable doubles its consonant before -ence.",
        14: "If 125% of x is 250, then x = 250 x 100 / 125 = 200.",
        15: "At 20% profit the selling price is 120% of cost, so cost = 960 x 100 / 120 = Rs.800.",
        16: "SI = P x R x T / 100 = 7200 x 7.5 x 2 / 100 = Rs.1,080.",
        17: "Amount = 12000 x (1.1)^2 = 12000 x 1.21 = Rs.14,520, so the compound interest is "
            "14520 - 12000 = Rs.2,520.",
        18: "In one day A does 1/20 and B does 1/30 of the work, together 1/20 + 1/30 = 5/60 = 1/12. "
            "So the job takes 12 days.",
        19: "Net filling in one hour = 1/15 - 1/20 = (4 - 3)/60 = 1/60 of the tank, so the tank "
            "fills in 60 hours.",
        20: "The train covers its own length plus the platform: 180 + 270 = 450 m in 18 s, i.e. "
            "25 m/s. Multiplying by 18/5 gives 90 km/h.",
        21: "The total of the five numbers is 5 x 27 = 135. Removing 35 leaves 100 over 4 numbers, "
            "so the new average is 25.",
        22: "The ratio 2:3:4 has 9 parts, so one part is 6300/9 = 700. C receives 4 parts = Rs.2,800.",
        23: "The acid is 20% of 40 = 8 litres and stays fixed. For acid to be 16%, the solution "
            "must be 8/0.16 = 50 litres, so 10 litres of water are added.",
        24: "LEVEL has 5 letters with L repeated twice and E repeated twice, giving "
            "5!/(2! x 2!) = 120/4 = 30 arrangements.",
        25: "Two dice give 36 equally likely outcomes. A sum of 9 arises from (3,6), (4,5), (5,4) "
            "and (6,3), i.e. 4 outcomes, so the probability is 4/36 = 1/9.",
        26: "Area = pi r^2 = (22/7) x 14 x 14 = 22 x 2 x 14 = 616 sq cm.",
        27: "The differences are 5, 7, 9, 11, i.e. successive odd numbers, so the next difference "
            "is 13 and the next term is 39 + 13 = 52.",
        28: "Each letter of a group advances by one position to form the next group, so after "
            "CEH comes DFI.",
        29: "Each letter is shifted back by three places: P->M, E->B, N->K, C->Z, I->F, L->I. "
            "Applying the same shift to BOOK gives Y, L, L, H.",
        30: "Seema's father's only daughter is Seema herself, so the boy is Seema's son.",
        31: "Net east-west movement is 3 - 6 = 3 km west and net north-south movement is 4 km "
            "north, so the distance is the hypotenuse: sqrt(3^2 + 4^2) = 5 km.",
        32: "'All pens are books' means every pen is a book, so some books are certainly pens, and "
            "the second conclusion follows. The red books need not be pens, so the first does not.",
        33: "13, 17, 19 and 23 are prime, whereas 21 = 3 x 7 is composite.",
        34: "August has 31 days, so 15 September is exactly 31 days after 15 August. "
            "31 = 4 weeks + 3 days, and three days after Saturday is Tuesday.",
        35: "A is 12th from the left, and B being 9th from the right is 30 - 9 + 1 = 22nd from the "
            "left. The students strictly between positions 12 and 22 number 22 - 12 - 1 = 9.",
        36: "A doctor works in a hospital as a teacher works in a school: the relation is "
            "worker to workplace, not worker to the people or materials they work with.",
        37: "Cutting a cube into 64 pieces means 4 per edge. The unpainted cubes form the inner "
            "4 - 2 = 2 per edge block, so there are 2^3 = 8 of them.",
        38: "The rule is a # b = a^2 + b^2: 5^2 + 3^2 = 25 + 9 = 34 and 7^2 + 2^2 = 49 + 4 = 53. "
            "So 6 # 4 = 36 + 16 = 52.",
        39: "1101101 = 64 + 32 + 0 + 8 + 4 + 0 + 1 = 109.",
        40: "A spreadsheet package is application software, written for the user's own tasks. "
            "An operating system, a device driver and a compiler all serve the machine itself.",
        41: "In the binary convention used for memory sizes 1 KB = 2^10 = 1024 bytes.",
        42: "A compiler translates the whole source program into machine code in advance, producing "
            "an executable. An interpreter translates and runs statement by statement instead.",
        43: "RAM loses its contents when power is removed, so it is volatile. ROM, hard disks and "
            "flash memory all retain data without power.",
        44: "Standard ASCII is a 7-bit code giving 128 characters; the eighth bit of a byte was "
            "originally free and was later used for extended sets.",
        45: "A diamond marks a decision point where the flow branches on a condition. A rectangle "
            "is a process step, a parallelogram is input or output, and an oval is start or end.",
        46: "Python is a high-level language, far removed from machine instructions. Assembly, "
            "machine code and microcode are all low-level.",
        47: "Debugging is the process of finding and removing errors from a program. Compiling, "
            "linking and executing are steps in building and running it.",
        48: "A bit, holding a single 0 or 1, is the smallest unit of data. A nibble is 4 bits, "
            "a byte 8 bits, and a word is several bytes.",
        49: "Cache sits between the CPU and main memory, holding recently used data so the "
            "processor is not held up by slower main memory on every access.",
        50: "An algorithm is a language-independent description of a method; it may be written in "
            "pseudocode or plain prose. Finiteness, unambiguous steps and at least one output are "
            "genuine requirements.",
    },
    9: {
        1: "Both operands are int, so / is integer division: 15 / 4 = 3 with the fractional part "
           "discarded. The remainder operator gives 15 % 4 = 3, so the program prints '3 3'.",
        2: "At file scope, static gives a variable internal linkage: it remains global within its "
           "own translation unit but is invisible to other files. extern does the opposite, and "
           "auto and register apply only to block-scope variables.",
        3: "strlen counts the characters before the terminating null byte, so \"C-CAT\" has "
           "length 5. The array itself occupies 6 bytes because of the '\\0'.",
        4: "The parentheses bind * to p first, so p is a pointer, and what follows says it points "
           "to an array of 10 ints. Without the parentheses, int *p[10]; would be an array of "
           "10 pointers.",
        5: "*(a+3) is a[3] = 4 and *(a+1) is a[1] = 2, so the difference printed is 2.",
        6: "The recursion adds n down to 1 and stops at 0, so f(4) = 4 + 3 + 2 + 1 + 0 = 10.",
        7: "malloc, calloc, realloc and free are declared in stdlib.h. stdio.h declares the I/O "
           "functions and string.h the string functions.",
        8: "'if (x = 5)' is an assignment, not a comparison: x becomes 5 and the value of the "
           "assignment expression is 5, which is non-zero and therefore true, so 'A' is printed.",
        9: "&& binds tighter than ||, so the expression is (10 > 5 && 3 > 7) || (2 < 4), i.e. "
           "(1 && 0) || 1 = 1. C relational and logical operators yield 1 for true.",
        10: "Every member of a union starts at the same address and they share one block of "
            "storage, so only one member holds a meaningful value at a time. A union's size is "
            "that of its largest member, so it is never larger than the equivalent struct.",
        11: "The macro parenthesises its argument, so CUBE(2+1) expands to ((2+1)*(2+1)*(2+1)) "
            "= 3 x 3 x 3 = 27. Had the argument not been parenthesised, x*x*x would expand to"
            " 2+1*2+1*2+1, which evaluates to 7.",
        12: "A dangling pointer still holds the address of memory that has been released, so "
            "dereferencing it is undefined behaviour. A pointer holding NULL is a null pointer, "
            "which is a different thing.",
        13: "Level 0 holds 1 node, level 1 at most 2, level 2 at most 4, and so on, so level k "
            "holds at most 2^k nodes.",
        14: "Insertion appends the new element at the end of the heap array and then sifts it up "
            "along a single root-to-leaf path, whose length is the height, O(log n).",
        15: "Each call needs its own return address, parameters and local variables, and calls "
            "finish in reverse order of starting, which is exactly last-in first-out: a stack.",
        16: "Working outwards: B + C becomes 'B C +', multiplying by A gives 'A B C + *', and "
            "dividing by D appends D and the slash: 'A B C + * D /'.",
        17: "With the node's address in hand, its predecessor and successor can be linked to each "
            "other directly through the prev and next pointers, so no traversal is needed.",
        18: "A connected graph on n vertices needs at least n - 1 edges; such a graph is a "
            "spanning tree. Any fewer and it must split into separate components.",
        19: "On already sorted input insertion sort makes one comparison per element and no "
            "shifts, giving O(n). Selection sort, heap sort and merge sort do their full work "
            "regardless of the initial order.",
        20: "The table holds n keys in m buckets with a = n/m, so an unsuccessful search hashes "
            "once and then walks a chain of expected length a, giving O(1 + a).",
        21: "A plain binary search tree performs no rebalancing, so sorted insertions degrade it "
            "to a list of height O(n). AVL, Red-Black and B-trees all restructure to stay shallow.",
        22: "Summing the maximum nodes per level gives 1 + 2 + 4 + ... + 2^h, a geometric series "
            "equal to 2^(h+1) - 1.",
        23: "Leaving one slot empty is what lets front == rear mean empty and distinguish that "
            "from full, so one of the n slots is never used and the capacity is n - 1.",
        24: "Abstraction exposes what an object does while concealing how it does it. "
            "Inheritance expresses an is-a relation, and polymorphism lets one interface select "
            "among several implementations.",
        25: "Base-class constructors run before derived-class constructors, so A's constructor "
            "prints 1 and then B's prints 2, giving '12'. Destructors run in the reverse order.",
        26: "Constructors are not inherited in this sense: a derived class defines its own and "
            "invokes the base constructor through its initialiser list. Public and protected "
            "members, both data and functions, are inherited.",
        27: "Overriding replaces a base class's virtual function with a derived implementation "
            "having the same signature, so a base pointer calls the derived version. Sharing a "
            "name with different parameters is overloading, which is a different mechanism.",
        28: "A reference must be bound at the point of declaration and stays bound to the same "
            "object for its whole life; a pointer may be left uninitialised, set to null, and "
            "redirected at will.",
        29: "protected members are visible to the class itself and to its derived classes, but "
            "not to unrelated code. private excludes derived classes, and public allows access "
            "from anywhere.",
        30: "r is a reference bound to x, so it is another name for the same object. Assigning "
            "10 to r writes to x, and the program prints 10.",
        31: "A static data member belongs to the class rather than to any object: a single copy "
            "exists and every object sees the same value. It is defined once outside the class.",
        32: "Assignment, along with the subscript, function-call and arrow operators, can only be "
            "overloaded as a non-static member function. Plus and == may be free functions, and "
            "stream insertion usually must be one, since the left operand is the stream.",
        33: "Compilation is done by a compiler, which is a separate application, not part of the "
            "operating system. Scheduling processes, managing memory and driving devices are all "
            "core operating-system duties.",
        34: "A zombie has terminated but its exit status is still kept in the process table until "
            "the parent calls wait. An orphan is the reverse: it is still running but its parent "
            "has died.",
        35: "Round Robin gives every process a time slice in turn, so response time stays bounded "
            "and no interactive job waits behind a long one. The others can starve short jobs or "
            "leave a long job holding the CPU.",
        36: "A page fault is the trap raised when a referenced page has no valid frame in main "
            "memory, so the operating system must fetch it from backing store.",
        37: "The long-term (job) scheduler decides which jobs are admitted into memory, and so "
            "sets how many processes are resident at once. The short-term scheduler only picks "
            "which of those already resident runs next.",
        38: "The data link layer groups bits into frames and addresses them with MAC addresses "
            "within a single link. The network layer handles logical IP addressing across links.",
        39: "HTTPS runs over TLS on port 443 by default; 80 is plain HTTP, 21 is FTP control "
            "and 25 is SMTP.",
        40: "A /30 prefix fixes the first 30 bits, so the mask is 30 ones followed by 2 zeros: "
            "the last octet is 11111100 = 252, giving 255.255.255.252 and 2 usable hosts.",
        41: "DNS resolves names to addresses. DHCP hands out addresses, ARP maps an IP address to "
            "a MAC address on the local link, and NAT rewrites addresses at a gateway.",
        42: "A FIN tells the peer that this side has finished sending, starting the orderly "
            "four-way close. SYN opens a connection and RST aborts one abruptly.",
        43: "Veracity concerns how far the data can be trusted: its accuracy, consistency and "
            "freedom from bias. Volume is size, velocity is arrival rate and variety is the mix "
            "of formats.",
        44: "HDFS stores three copies of each block by default (dfs.replication = 3), typically "
            "two on one rack and one on another, balancing fault tolerance against storage cost.",
        45: "The ResourceManager is the cluster-wide arbiter of resources, granting containers to "
            "applications. A NodeManager runs on each node and manages that node's containers; "
            "the NameNode belongs to HDFS, not YARN.",
        46: "Actions such as collect, count and saveAsTextFile force the lazily built lineage of "
            "transformations to be evaluated and bring a result back to the driver. "
            "Transformations only extend the plan.",
        47: "Regression predicts a numeric quantity such as a price or a temperature. "
            "Classification predicts a discrete label, and clustering finds groups without labels.",
        48: "A confusion matrix tabulates true and false positives against true and false "
            "negatives for a classifier, and precision, recall and accuracy are read from it.",
        49: "Cross-validation partitions the data into folds and trains on some while validating "
            "on the rest, repeating so that every record is used for validation once. This gives "
            "a more reliable estimate of generalisation than a single split.",
        50: "Without an activation function every layer would be an affine map, so a whole stack "
            "would collapse into one linear transformation. Functions such as ReLU, sigmoid and "
            "tanh bend the output and let the network represent non-linear relationships.",
    },
    7: {
      # ---- Section B: C Programming ----
      51: "The macro expands textually to a+1*a+1, which with * binding tighter is 3 + 3 + 1 = 7. Writing ((x)*(x)) would have given 16.",
      52: "op points at mul, so op(3,4) is 12, and add(2,3) is 5, totalling 17.",
      53: "q points at p, so writing through q changes p itself: x becomes 3 + 4 = 7 while y is untouched.",
      54: "0xFF is 11111111; shifting right 4 places leaves 00001111 = 15.",
      55: "arr[1] is \"bat\", so arr[1]+1 points at its second character and *(arr[1]+1) is 'a'.",
      56: "The recurrence 2T(n-1) + 1 gives 1, 3, 7, 15 — the familiar 2^n - 1 move count for n = 4 discs.",
      57: "The struct is passed by value and area returns 5 x 6 = 30.",
      58: "Enumerators continue from the last explicit value: SUN=0, MON=1, TUE=2, then WED=10 and THU=11.",
      59: "volatile is for objects that can change outside the program's control — hardware registers, variables an ISR writes — so the compiler must perform every read and write exactly as written.",
      60: "The standard permits forming a pointer only up to one past the end, so arr+5 is legal to compute (not dereference) while arr+6 is already undefined behaviour.",
      61: "strrchr finds the last occurrence, and 'c' appears once at index 2 of \"abcdef\", so the pointer difference is 2.",
      62: "The macro mentions (a) twice, so x++ is evaluated twice: the comparison uses 5 and leaves x at 6, and the chosen branch then yields 6. This double evaluation is exactly the hazard of function-like macros.",
      63: "Globals and statics live in the data segment (initialised in .data, zero-initialised in .bss) for the whole run, not on the stack or heap.",
      64: "1 << 3 is 8 and 1 << 1 is 2; the bitwise OR of 1000 and 0010 is 1010 = 10.",
      65: "a is modified more than once between sequence points and also read for another purpose, so the whole expression is undefined behaviour — even though the XOR swap idiom itself is sound when written as separate statements.",
      66: "With 4-byte alignment, char a sits at offset 0, three padding bytes follow so int b lands at 4, char c takes offset 8, and the struct is padded to a multiple of 4 — giving 12 bytes.",
      # ---- Section B: Data Structures ----
      67: "A balanced BST keeps its height at O(log n), and a search follows one root-to-leaf path, so the worst case is O(log n).",
      68: "Floyd-Warshall relaxes every pair of vertices through every possible intermediate vertex, which is three nested loops over V: O(V^3).",
      69: "Optimal substructure means an optimal solution is built from optimal solutions of its subproblems, which is what makes the recurrence valid.",
      70: "Kruskal's algorithm sorts the edges and adds the cheapest that joins two different components, using union-find to reject cycles. Prim's grows a single tree instead.",
      71: "The red-black invariants forbid a red node having a red child and require equal black-height on every root-to-null path, which together bound the height at 2log(n+1).",
      72: "Doubling makes the occasional resize cost O(n), but it happens so rarely that spread over all operations each push or pop averages O(1).",
      73: "Chaining keeps a list (or other container) at each bucket, so colliding keys are simply appended rather than displaced into other slots.",
      74: "Post-order visits both subtrees before the node itself: left, right, root.",
      75: "A connected graph on n vertices with exactly n-1 edges has no cycle, which is precisely a tree.",
      76: "DFS needs the visited marks plus a recursion stack that can hold a whole path, both bounded by the vertex count: O(V).",
      77: "Items cannot be split in 0/1 knapsack, so the greedy ratio rule can be beaten; the exact answer comes from dynamic programming over capacity.",
      # ---- Section B: OOP in C++ ----
      78: "Construction prints A then B. Because ~A is virtual, deleting through the base pointer runs ~B then ~A, giving AB~B~A. Without virtual, ~B would be skipped.",
      79: "A class with a pure virtual function is abstract: it defines an interface and cannot itself be instantiated, only derived from.",
      80: "explicit stops the constructor from being used for an implicit conversion, so the type must be constructed deliberately rather than appearing silently from a single argument.",
      81: "With foo() inherited from both A and B and not overridden, the name is ambiguous and the call fails to compile unless qualified, e.g. c.A::foo().",
      82: "The template is instantiated separately for int and double, so square(3) is the int 9 and square(2.5) the double 6.25.",
      83: "catch(...) is the catch-all handler and matches any exception type.",
      84: "getInstance() finds inst null on the first call, constructs the single object and returns it, so show() prints Singleton.",
      85: "Internal fragmentation is the unused space left inside a block that was allocated in fixed units larger than the request; the gaps between blocks are external fragmentation.",
      # ---- Section B: Operating Systems ----
      86: "LRU evicts the page whose last access is furthest in the past, using observed history. Looking furthest into the future would be the Optimal algorithm.",
      87: "The 'full' semaphore counts items available to consume, while 'empty' counts free slots and 'mutex' guards the buffer itself.",
      88: "What makes an OS real-time is a guaranteed bound on response time, not raw speed or average throughput.",
      89: "A process owns an address space; threads are the schedulable units inside it and share its memory, file descriptors and other resources, keeping only their own stack and registers.",
      90: "Running the shortest job first minimises the total waiting time, and hence the average, for a known batch of processes.",
      # ---- Section B: Networking ----
      91: "NAT rewrites private source addresses to a shared public address (and back on the return path), letting many internal hosts share one routable IPv4 address.",
      92: "An IPv6 address is 128 bits, written as eight groups of four hexadecimal digits.",
      93: "Each router decrements the TTL and drops the packet when it hits zero, so a routing loop cannot circulate a packet forever. It counts hops, not seconds.",
      94: "RIP is a distance-vector protocol based on Bellman-Ford; OSPF is link-state and BGP is path-vector.",
      95: "The sliding window lets the sender transmit several segments before any acknowledgement arrives, and the receiver's advertised window size controls the flow.",
      # ---- Section B: Big Data & AI ----
      96: "Supervised learning is given the right answer for each training input; reinforcement learning is told only how good an action was, via a reward, and must explore to discover a policy.",
      97: "Dropout randomly switches off a fraction of units on each training pass, so the network cannot rely on any single unit and generalises better. It is disabled at inference.",
      98: "The CAP theorem says a distributed store can guarantee at most two of consistency, availability and partition tolerance at once; since network partitions cannot be ruled out, the real choice is between consistency and availability.",
      99: "Iterative algorithms revisit the same data many times, and Spark keeps it in memory between passes instead of reloading it from disk the way MapReduce does on every iteration.",
      100: "Pooling downsamples each feature map, cutting the spatial dimensions and parameter count while making the representation tolerant of small shifts in the input.",
      # ---- Section A: Quantitative Aptitude ----
      1: "Doubling takes 3 years, and 8 = 2^3, so three doubling periods are needed: 3 x 3 = 9 years.",
      2: "A does 1/3 in 5 days, so 15 days for the whole job; B does 2/5 in 6 days, also 15 days. Together 2/15 per day, i.e. 7.5 days.",
      3: "For 2 years the gap is P(r/100)^2 = 20000 x (0.1)^2 = Rs.200.",
      4: "The net fill rate is 1/6 - 1/8 = 1/24 per hour, and only the remaining 1/4 of the cistern has to be filled: (1/4)/(1/24) = 6 hours.",
      5: "The mixture costs (2x40 + 1x70)/3 = Rs.50/kg, and selling at Rs.65 gives a profit of 15 on 50, i.e. 30%.",
      6: "If 10% failed both, 90% passed at least one. By inclusion-exclusion 60 + 70 - both = 90, so 40% passed both.",
      7: "Running the same way they close the gap at 15 - 10 = 5 m/s, so a full lap of 600 m takes 120 seconds.",
      8: "Three consecutive multiples average to the middle one: 630/3 = 210, so the three are 203, 210 and 217.",
      9: "Ending in 0 gives 5 x 4 x 3 = 60 numbers. Ending in 5 the leading digit cannot be 0, leaving 4 x 4 x 3 = 48. Total 108.",
      10: "The hemisphere holds (2/3)pi(9)^3 = 486pi and each bottle pi(3)^2(4) = 36pi, so 486/36 = 13.5 bottles' worth — 13 are filled completely.",
      11: "Trailing zeros come from factors of 5: floor(100/5) + floor(100/25) = 20 + 4 = 24.",
      12: "Equal times mean 36/(12+s) = 24/(12-s), so 432 - 36s = 288 + 24s, giving s = 2.4 km/h.",
      13: "With the numbers 3x and 4x, (3x - 6)/(4x - 6) = 2/3 gives x = 6, so the larger number is 24.",
      14: "The radius follows from l^2 = h^2 + r^2: r = sqrt(100 - 64) = 6, so the curved surface area is pi r l = 60pi sq m.",
      15: "Adding the three pair rates gives 2(A+B+C) = 1/12 + 1/15 + 1/20 = 1/5, so A+B+C = 1/10 and A = 1/10 - 1/15 = 1/30, i.e. 30 days.",
      16: "One 'unit' of the 5:3:2 ratio is worth 5x1 + 3x2 + 2x5 = Rs.21, so there are 252/21 = 12 units and 10 x 12 = 120 coins.",
      17: "log2(8) = 3, log4(16) = 2 and log8(64) = 2, summing to 7.",
      18: "Average speed is total distance over total time: 160 / (80/40 + 80/60) = 160/(10/3) = 48 km/h — not the mean of 40 and 60.",
      # ---- Section A: Reasoning ----
      19: "The terms are n(n+1): 2, 6, 12, 20, 30, 42, so the next is 7 x 8 = 56.",
      20: "C is the daughter of A's father's brother, i.e. of A's uncle, which makes her A's cousin.",
      21: "Summing k x k squares for k = 1..5 gives 25 + 16 + 9 + 4 + 1 = 55.",
      22: "Each remainder falls two short of its divisor, so the number is two less than a common multiple: LCM(3,4,5) - 2 = 60 - 2 = 58.",
      23: "Score = 1x3 (C) + 2x1 (A) + 3x20 (T) = 3 + 2 + 60 = 65.",
      24: "Each row is n, n^2, n^3: the third row is 4, 16, 64, so the missing value is 16.",
      25: "With the son aged s: 3s - 5 = 4(s - 5), so s = 15.",
      26: "The constraints chain into E > C > D > A > B > F, so D is third tallest.",
      27: "A sum of 18 needs all three dice to show 6, which is 1 outcome of 216, so the complement is 215/216.",
      28: "The code simply reverses the letters, so INDIA becomes AIDNI.",
      29: "Digits are summed repeatedly to a single digit: 7 + 6 = 13, then 1 + 3 = 4.",
      30: "Some professors are doctors and all doctors are scientists, so some professors are scientists (I) and equivalently some scientists are professors (III). Since no scientist is a poet and every doctor is a scientist, no doctor is a poet (II). All three follow.",
      31: "The first letter advances and the second retreats: A/Z, B/Y, C/X, D/W, E/V, so the next pair is FU.",
      32: "A rectangle is fixed by choosing 2 of the 4 horizontal lines and 2 of the 5 vertical ones: C(4,2) x C(5,2) = 6 x 10 = 60.",
      33: "The nine numbers total 45, and the three rows share that equally, so each line sums to 45/3 = 15.",
      34: "From a10 = 31 and a20 = 71, d = 40/10 = 4 and a1 = -5. Then S30 = 15 x (2(-5) + 29 x 4) = 15 x 106 = 1590.",
      # ---- Section A: English ----
      35: "The passage defines unsupervised learning as finding patterns in unlabelled data.",
      36: "The passage calls deep networks black boxes 'because their internal decision-making is opaque'.",
      37: "The passage notes that training large networks demands substantial computation, 'often requiring GPUs running for days or weeks'.",
      38: "The passage names healthcare and criminal justice as the high-stakes domains where opacity is concerning.",
      39: "The passage identifies latency from sending data to remote data centres as the limitation edge computing addresses.",
      40: "The passage names autonomous vehicles, industrial robots and augmented reality; email processing is not mentioned and is not time-critical.",
      41: "The passage calls the two 'increasingly complementary': edge for time-sensitive work, cloud for large-scale analytics and training.",
      42: "Recalcitrant means obstinately defiant of authority or restraint.",
      43: "Loquacious means very talkative, so its opposite is taciturn. Talkative, verbose and eloquent all point the same way as the word itself.",
      44: "'Each' is singular however many follow it, so the verb is 'is'.",
      45: "'The ball is in your court' means the next move, and the responsibility for it, belongs to you.",
      46: "'Receive' follows the i-before-e-except-after-c rule, so the e precedes the i after the c.",
      47: "An etymologist studies word origins; a lexicologist studies vocabulary, a philatelist collects stamps and a bibliophile loves books.",
      48: "'The crowd is dispersing slowly' treats the collective noun consistently as singular. The others misuse 'either ... lead' and mismatch number with 'jury have their' and 'everyone ... their'.",
      49: "Giving the wind the human action of whispering is personification.",
      # ---- Section A: Computer Fundamentals ----
      50: "BIOS is the Basic Input/Output System, the firmware that initialises hardware and starts the boot loader.",
    },
    6: {
      # ---- Section B: C Programming ----
      51: "a++ contributes the old value 2 while ++b increments b to 4 first, so c = 2 x 4 = 8, and afterwards a is 3 and b is 4.",
      52: "The three XOR steps exchange the two values without a temporary, so x and y come back swapped as 7 and 4.",
      53: "p points at a[2], so *(p-1) is a[1] = 2 and *(p+1) is a[3] = 4, summing to 6.",
      54: "sizeof on the array counts the terminating '\\0' as well, so \"HELLO\" occupies 6 bytes. strlen would report 5.",
      55: "i++ tests the old value then increments, so the body prints the already-incremented i: 2, 3 and 4.",
      56: "The recursion steps down by two: f(5) = 5 x f(3) = 5 x 3 x f(1) = 5 x 3 x 1 = 15.",
      57: "q points to p, which points to x, so **q = 20 writes through both levels into x.",
      58: "float (*fp)(int) reads as 'fp is a pointer to a function taking int and returning float'. Without the parentheses it would be a function returning float*.",
      59: "strcat appends World to Hello giving HelloWorld, which is 10 characters; strlen does not count the terminator.",
      60: "0x0F is 00001111 and 0xF0 is 11110000, so they share no set bit and the AND is 0.",
      61: "The conditional operator nests to the right: a > 3 is true, then a > 4 is also true, so b gets 10.",
      62: "calloc(n, size) allocates n elements and zero-fills the block; malloc(size) takes a single byte count and leaves the contents indeterminate.",
      63: "arr+1 is the second row and +2 the third element in it, so *(*(arr+1)+2) is arr[1][2] = 6.",
      64: "%u reinterprets the bit pattern of -1 (all ones) as unsigned, which on 32 bits is 4294967295. Mismatching the specifier like this is undefined behaviour in general.",
      65: "A static local is allocated once for the life of the program, so it keeps its value from one call to the next while staying local in scope.",
      66: "continue skips the rest of the body for i == 3, so 40 is not printed and the output is 10 20 30 50.",
      # ---- Section B: Data Structures ----
      67: "The usual convention defines the balance factor as height(left) - height(right), which must stay in -1..+1.",
      68: "Dijkstra assumes that once a vertex is finalised no shorter route can appear, which a negative edge can break. Bellman-Ford handles negative weights.",
      69: "If the pivot is always the smallest or largest element, each partition removes only one element and quicksort degrades to O(n^2).",
      70: "A binary heap keeps the minimum at the root and restores the heap property with a sift costing O(log n), which is exactly what a priority queue needs.",
      71: "Every non-root node of a B-tree of order m must be at least half full, which is ceil(m/2) - 1 keys.",
      72: "Kosaraju runs two depth-first searches, one on the graph and one on its transpose, so the cost is linear in the graph size: O(V + E).",
      73: "A min-heap satisfies the heap property that each parent is no greater than its children, which puts the minimum at the root. It is not ordered left-to-right like a BST.",
      74: "A tombstone must not end the probe sequence, since the key being sought may have been inserted past it, so the search treats the slot as occupied and keeps probing.",
      75: "The count of structurally distinct binary trees on n nodes is the n-th Catalan number, C(2n,n)/(n+1).",
      76: "A topological order requires that no vertex precede itself, so the graph must be directed and acyclic; a cycle makes any ordering impossible.",
      77: "Merge sort needs only sequential access and relinking, with no random indexing and no extra array for a list, so it sorts a linked list in O(n log n).",
      # ---- Section B: OOP in C++ ----
      78: "show() is virtual, so the call through the base pointer dispatches on the actual object type, which is B.",
      79: "Assigning a derived object to a base object copies only the base subobject; the derived-specific members are cut away, which is object slicing.",
      80: "Construction runs base first then derived (BD), and destruction runs in the exact reverse order (~D~B), giving BD~D~B.",
      81: "Marking a class final forbids deriving from it. 'sealed' is the C#/managed-C++ spelling, not standard C++.",
      82: "A copy constructor runs when a new object is initialised from an existing one of the same type, including pass-by-value and return-by-value. Assigning to an existing object calls operator= instead.",
      83: "Inheriting the same base through two paths leaves two copies of it and ambiguous member access; declaring the intermediate inheritance virtual gives a single shared base.",
      84: "operator+ is overloaded to return the sum of the two val members, so 3 + 4 prints 7.",
      # ---- Section B: Operating Systems ----
      85: "The Banker's Algorithm grants a request only if the state that would result is safe — that is, some completion order still exists for every process.",
      86: "FIFO is not a stack algorithm, so adding frames can change which pages are resident in a way that increases faults — Belady's anomaly. LRU, LFU and Optimal are immune.",
      87: "A 4 KB page needs 12 offset bits, leaving 32 - 12 = 20 bits of page number, so the table has 2^20 entries.",
      88: "FCFS runs each process to completion in arrival order and never interrupts it. The other three all preempt the running process.",
      89: "The short-term (CPU) scheduler picks the next ready process to run. The long-term scheduler admits jobs and the medium-term one swaps them out.",
      90: "Thrashing is the state where too little memory per process causes constant page faults, so almost all time goes on swapping rather than useful work.",
      # ---- Section B: Networking ----
      91: "The transport layer handles end-to-end reliability: sequencing, acknowledgement, retransmission and flow control between processes.",
      92: "A /26 leaves 6 host bits, so 2^6 = 64 addresses, less the network and broadcast addresses: 62 usable hosts.",
      93: "The client sends SYN, the server replies SYN-ACK, and the client confirms with ACK, after which the connection is established.",
      94: "ARP maps a known IP address to the MAC address needed for delivery on the local network. The reverse direction was RARP's job.",
      95: "TCP establishes a connection and guarantees ordered, acknowledged delivery; UDP is connectionless and IP and ICMP are not transport protocols.",
      # ---- Section B: Big Data & AI ----
      96: "Between map and reduce, the framework gathers every value emitted for a given key onto one reducer and presents the keys in sorted order.",
      97: "ReLU passes positive values through with gradient 1, so gradients do not shrink towards zero across many layers the way they do with sigmoid or tanh.",
      98: "A model too simple to capture the signal has high bias and underfits; one flexible enough to fit noise has high variance and overfits. Good generalisation needs both kept low.",
      99: "The NameNode holds the directory tree and the metadata recording which DataNodes hold which blocks; it stores no file data itself.",
      100: "Backpropagation applies the chain rule backwards through the network to obtain the gradient for every weight; gradient descent then uses those gradients to update them.",
      # ---- Section A: Quantitative Aptitude ----
      1: "The train clears its own length plus the platform: 500 m in 25 s = 20 m/s, and 20 x 18/5 = 72 km/h.",
      2: "Net rate = 1/12 + 1/18 - 1/9 = (3 + 2 - 4)/36 = 1/36 per hour, so the tank fills in 36 hours.",
      3: "With a = 1/upstream and b = 1/downstream: 48a + 72b = 12 and 36a + 108b = 12 give b = 1/18 and a = 1/6, so the speeds are 6 and 18 km/h and the stream is (18 - 6)/2 = 6 km/h.",
      4: "CI for 3 years at 20% is P(1.2^3 - 1) = 0.728P = 7280, so P = Rs.10,000.",
      5: "80L at 3:1 is 60 milk and 20 water. Holding milk at 60, a 2:3 ratio needs 90 water, so 70 litres must be added.",
      6: "C = (A+B+C) - (A+B) = 1/6 - 1/8 = 1/24 and A = 1/6 - 1/12 = 1/12, so A + C = 1/12 + 1/24 = 1/8, i.e. 8 days.",
      7: "They travel for the same time, so distances are in the speed ratio 2:3. The first covers 2/5 of 600 = 240 km.",
      8: "Each remainder is one less than its divisor, so the number is one less than a common multiple: LCM(3,4,5,6) - 1 = 60 - 1 = 59.",
      9: "5000 x 10% x 3 = Rs.1500 and 4000 x 12% x 3 = Rs.1440, totalling Rs.2,940.",
      10: "Walking in opposite directions their speeds add, so they close the 300 m circumference at 12 m/s and meet after 25 seconds.",
      11: "B paid 1800/0.8 = Rs.2250, and A sold at a 25% gain, so A's cost was 2250/1.25 = Rs.1,800.",
      12: "With ages 2x, 3x, 5x: (2x+6)/(3x+6) = 3/4 gives x = 6, so the ages are 12, 18 and 30 and the sum is 60.",
      13: "There are C(15,2) = 105 pairs in all, of which C(6,2) + C(4,2) + C(5,2) = 15 + 6 + 10 = 31 are same-coloured, leaving 74/105.",
      14: "The nth term is S(n) - S(n-1), so a10 = (300 + 40) - (243 + 36) = 340 - 279 = 61.",
      15: "Taking CP as 100, the marked price is 140; 20% off gives 112 and a further 10% off gives 100.8 — a profit of 0.8%.",
      16: "MISSISSIPPI has 11 letters with I and S four times each and P twice, so the count is 11!/(4! x 4! x 2!) = 34,650.",
      17: "Selling two items at the same price with equal percentage gain and loss always loses, by (10/10)^2 = 1%.",
      18: "The sphere's volume (4/3)pi(3)^3 = 36pi must equal the cone's (1/3)pi r^2 (9) = 3pi r^2, so r^2 = 12 and r = 2sqrt(3) cm.",
      # ---- Section A: Reasoning ----
      19: "Each term is twice the previous one plus one: 95 x 2 + 1 = 191.",
      20: "The north-south legs give 6 - 15 = 9 km south and the eastward legs 8 + 4 = 12 km east, so the distance is sqrt(81 + 144) = 15 km to the south-east.",
      21: "Every letter advances one place (MANGO -> NBOHP), so APPLE becomes BQQMF.",
      22: "Every book is a pen and no pen is a pencil, so no book is a pencil. The erasers link to pencils, not to pens, so the second conclusion does not follow.",
      23: "The terms are n^2 + 2n for n = 1, 2, 3, ... : 3, 8, 15, 24, 35, so the next is 36 + 12 = 48.",
      24: "The full order is Meena > Riya > Tina > Sudha > Priya, so Riya is second oldest.",
      25: "At 8:30 the minute hand is at 180 degrees and the hour hand at 8 x 30 + 30 x 0.5 = 255 degrees, a gap of 75 degrees.",
      26: "An Euler path needs every vertex to have even degree except possibly two, which become its endpoints — so 0 or 2 odd-degree vertices.",
      27: "By inclusion-exclusion 30 + 25 - 10 = 45 students play at least one game, leaving 50 - 45 = 5 who play neither.",
      28: "'Some graduates are scientists' can be read the other way round, so some scientists are certainly graduates. Nothing forces any engineer to be a scientist.",
      29: "Each pair of letters jumps four places on: AB, EF, IJ, MN, so the next is QR.",
      30: "In a 3x3x3 cube the two-face cubes are the edge pieces that are not corners — one per edge, so 12.",
      31: "The algorithm pulls out 12, then 36, then 41, leaving the untouched tail in its original order: 12 36 41 74 89 56.",
      32: "With l = 3b, the perimeter 2(3b + b) = 48 gives b = 6 and l = 18, so the diagonal is sqrt(324 + 36) = sqrt(360) = 6sqrt(10) cm.",
      33: "Downstream is 10 km/h and upstream 6 km/h, so d/10 + d/6 = 3 gives 8d = 90 and d = 11.25 km.",
      34: "Cubing the identity: x^3 + 1/x^3 = (x + 1/x)^3 - 3(x + 1/x) = 27 - 9 = 18.",
      # ---- Section A: English ----
      35: "The passage explains that changing one block would require changing every block after it plus majority consensus.",
      36: "The passage says blockchain was 'originally devised for the digital currency Bitcoin'.",
      37: "The passage reports the criticism that public blockchains 'consume enormous amounts of energy'.",
      38: "The passage lists a cryptographic hash of the previous block, a timestamp and transaction data.",
      39: "The passage contrasts a bit that is always 0 or 1 with a qubit that can be in both states at once through superposition.",
      40: "The passage says entanglement correlates physically separated qubits so the state of one instantly influences the other.",
      41: "The passage names decoherence — sensitivity to environmental interference — and the need for near-absolute-zero temperatures.",
      42: "Ubiquitous means present everywhere at once.",
      43: "Ephemeral means short-lived, so its opposite is permanent. Temporary, fleeting and fragile are all near-synonyms instead.",
      44: "With 'neither ... nor' the verb agrees with the nearer subject, and 'the employees' is plural, so 'were' is correct.",
      45: "'Bite the bullet' means to face something painful or unpleasant with courage, from the days of surgery without anaesthetic.",
      46: "'Accommodation' doubles both the c and the m.",
      47: "A zoonosis is a disease transmitted from animals to humans; epidemic, endemic and pandemic describe how widely a disease spreads instead.",
      48: "'They have already eaten' uses the present perfect correctly. The others misuse 'don't' with a singular subject, 'has went' and 'we was'.",
      49: "'News' is uncountable and takes a singular verb, so it must be 'the news is'.",
      # ---- Section A: Computer Fundamentals ----
      50: "RAM is Random Access Memory: volatile working memory any location of which can be reached in the same time.",
    },
    5: {
      # ---- Section B: C Programming ----
      51: "Bitwise AND of 5 (0101) and 2 (0010) shares no set bit, so the result is 0. The logical && would have given 1.",
      52: "The semicolon makes the loop body empty, so the loop only runs i up to the point where i < 3 fails, leaving i = 3.",
      53: "'A' is 65 in ASCII and %d prints the integer value, so 65 + 1 = 66.",
      54: "p points at x, so *p = *p + 5 adds 5 to x itself, making it 15.",
      55: "Shifting left by 2 multiplies by 2^2, so 5 << 2 = 20.",
      56: "*(arr + 1) is arr[1] = 20, and the + 1 is applied to that value, giving 21.",
      57: "%u prints an unsigned decimal integer; %d would reinterpret large values as negative.",
      58: "Shifting right by 1 halves the value and discards the low bit, so 7 >> 1 = 3.",
      59: "C passes arguments by value, so change() modifies only its own copy and a stays 50. A pointer parameter would be needed to alter it.",
      60: "const marks the object as read-only after initialisation, so any attempt to assign to it is rejected at compile time.",
      61: "The condition a == 1 is true, so the conditional operator yields the first branch, 10.",
      62: "The loop adds 1 + 2 + 3 + 4 = 10.",
      63: "printf and scanf are declared in stdio.h, the standard input/output header.",
      64: "x++ supplies the old value 3 while ++y increments first and supplies 5, so the sum printed is 8.",
      65: "break terminates the enclosing loop at once and transfers control past it; continue is what skips to the next iteration.",
      66: "sizeof(a) is 16 bytes and sizeof(a[0]) is 4, so the idiom yields the element count 4.",
      # ---- Section B: Data Structures ----
      67: "Two stacks suffice: push onto the first, and when a dequeue is needed, pour everything into the second so the order reverses and the oldest element is on top.",
      68: "A tree branches, so an element can have several successors; stacks, queues and arrays each lay elements out in a single sequence.",
      69: "Removing the last node means finding its predecessor, which requires walking the whole list from the head — O(n).",
      70: "In prefix form each operator precedes its operands: (A + B) * C becomes * + A B C.",
      71: "A binary tree of height h holds at most 2^(h+1) - 1 nodes; h = 3 allows 15, so 15 nodes fit in height 3 exactly.",
      72: "Preorder visits the root first, then the left subtree, then the right.",
      73: "The hash map gives O(1) lookup of a node and the doubly linked list gives O(1) move-to-front and eviction from the tail.",
      74: "Each comparison halves the remaining range, so even in the worst case only about log2(n) comparisons are needed.",
      75: "In a circular list the last node's link points back to the first instead of being null, so traversal can continue round indefinitely.",
      76: "Every internal node adds two children while consuming one node as a child itself, which leaves exactly one more leaf than internal nodes: n + 1.",
      77: "Merge sort is O(n log n) in the worst case and preserves the order of equal keys. Quick sort degrades to O(n^2), and selection and heap sort are not stable.",
      # ---- Section B: OOP in C++ ----
      78: "Redefining an inherited method with the same signature in a derived class is overriding; overloading is same name with different parameters in the same scope.",
      79: "A pure virtual function is a virtual function with the = 0 pure specifier in place of a body.",
      80: "A class with at least one pure virtual function is abstract: it cannot be instantiated, only derived from.",
      81: "The core principles are encapsulation, abstraction, inheritance and polymorphism. Pointers are a language feature, not an OOP principle.",
      82: "'this' is passed implicitly to each non-static member function and points to the particular object the call was made on.",
      83: "Construction proceeds from the base outwards, so the base class constructor completes before the derived one begins. Destruction runs in the reverse order.",
      84: "Polymorphism is one interface serving many types, with each class responding to the same call in its own way.",
      # ---- Section B: Operating Systems ----
      85: "Virtual memory keeps only the active pages in RAM and holds the rest on disk, so a program may be larger than physical memory.",
      86: "Deadlock requires that resources cannot be preempted. Allowing preemption breaks that condition, so it is not among the four requirements.",
      87: "The time quantum sets the balance: too large and round robin degenerates into FCFS, too small and context-switch overhead dominates.",
      88: "A program is a passive file on disk; once loaded and running, with its own state and resources, it is a process.",
      89: "Best fit scans the free list for the smallest block that still fits, which wastes the least space in that allocation but tends to leave tiny unusable fragments.",
      90: "The kernel is the resident core that manages memory, processes and devices; shells, compilers and loaders are ordinary programs.",
      # ---- Section B: Networking ----
      91: "SMTP is the protocol for sending mail to a server; POP3 and IMAP are used to retrieve it.",
      92: "IP addressing and routing belong to the Internet layer of the TCP/IP model, the counterpart of OSI's network layer.",
      93: "A MAC address is 48 bits, usually written as six hexadecimal octets.",
      94: "The private ranges are 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16, so 192.168.0.0-192.168.255.255 is private.",
      95: "A /24 leaves 8 host bits, giving 256 addresses less the network and broadcast addresses: 254 usable.",
      # ---- Section B: Big Data & AI ----
      96: "The original three Vs are Volume, Velocity and Variety. Value and veracity were added later.",
      97: "HDFS provides the distributed storage layer; MapReduce processes and YARN schedules.",
      98: "Supervised learning is trained on input-output pairs, so it learns a mapping from the labels provided.",
      99: "An overfitted model has learned the noise of its training set, so it scores well there and generalises poorly.",
      100: "Hadoop processes data with MapReduce, which expresses work as parallel map tasks followed by reduce tasks.",
      # ---- Section A: Quantitative Aptitude ----
      1: "Selling at a 10% loss gives 0.9C, and Rs.45 more gives a 5% gain: 0.9C + 45 = 1.05C, so 0.15C = 45 and C = Rs.300.",
      2: "With HCF 8 the numbers are 24 and 40, and LCM = product/HCF = 960/8 = 120.",
      3: "6000 x 1.05^2 = 6000 x 1.1025 = Rs.6,615.",
      4: "The work is 8 x 12 = 96 man-days, so 6 men need 96/6 = 16 days.",
      5: "240/v - 240/(v+20) = 2 gives v^2 + 20v - 2400 = 0, so v = 40 km/h.",
      6: "With T = R, SI = PR^2/100 = P/9, so R^2 = 100/9 and R = 10/3, i.e. 3 1/3%.",
      7: "The first 10 odd numbers run 1 to 19 and average to their middle value, (1 + 19)/2 = 10.",
      8: "The net factor is 1.2 x 0.8 = 0.96, a 4% decrease. Successive equal percentage rises and falls never cancel.",
      9: "With l = 2b, the perimeter 2(2b + b) = 60 gives b = 10 and l = 20, so the area is 200 sq cm.",
      10: "Both expressions equal the pass mark: 0.3M + 45 = 0.5M - 25, so 0.2M = 70 and M = 350.",
      11: "168 = 12 x 14, so the larger of the two consecutive even numbers is 14.",
      12: "The interest for 3 years is 12005 - 9800 = Rs.2205, i.e. Rs.735 a year. Subtracting 5 years of it: 9800 - 3675 = Rs.6,125.",
      13: "Area scales with the square of the radius: 1.5^2 = 2.25, which is a 125% increase.",
      14: "In 3 days they finish 3 x (1/15 + 1/10) = 1/2 of the work; B clears the other half at 1/10 per day, taking 5 more days.",
      15: "Successive discounts multiply: 1200 x 0.8 x 0.9 = Rs.864. They do not add up to a single 30% discount.",
      16: "The 2:3:4 split has 9 parts for 180, so each part is 20 and the largest number is 4 x 20 = 80.",
      17: "On an income of 100 he saves 25. Income becomes 120 and expenditure 82.5, so savings become 37.5 — a rise of 12.5 on 25, i.e. 50%.",
      18: "Choosing and ordering 3 of 5 distinct digits gives 5 x 4 x 3 = 60 numbers.",
      # ---- Section A: Reasoning ----
      19: "P $ Q makes P the father of Q, and Q # R makes Q the sister of R, so P is also the father of R.",
      20: "Each term is double the previous one, so 56 x 2 = 112.",
      21: "3, 5, 7, 11 and 13 are prime; 9 = 3 x 3 is not.",
      22: "The code adds the alphabet positions: C+O+W = 3 + 15 + 23 = 41 (as C+A+T = 24 and D+O+G = 26).",
      23: "The only daughter of the speaker's mother is the speaker herself, and that person is the man's mother — so she is his mother.",
      24: "C is above both A and D, and A is above B, so C is the tallest.",
      25: "The first letter moves forward (A, B, C, D) while the second moves backward (Z, Y, X, W), giving EV.",
      26: "100 = 14 x 7 + 2, so the day advances by 2 from Wednesday to Friday.",
      27: "Some books are pens and every pen is a table, so those books are tables. The second conclusion reverses 'all pens are tables', which does not follow.",
      28: "The two legs are at right angles, so the distance is sqrt(4^2 + 3^2) = 5 km.",
      29: "Each term is the sum of the two before it, so 5 + 8 = 13.",
      30: "Q is P's daughter and S is the son of Q and R, so P is S's grandmother.",
      31: "'247' and '147' share the words 'the news' and the digits 4 and 7. '367' also means 'the truth', so 7 must be 'the' — which leaves 4 for 'news'.",
      32: "Substituting the symbols gives 16 + 4 / 2 x 8 - 4, and by precedence that is 16 + 16 - 4 = 28.",
      33: "A seed becomes a plant, which grows into a tree, which bears flowers and then fruit — 1, 4, 5, 2, 3.",
      34: "The clock loses 5 minutes per hour, so over the 6 real hours to 6:00 PM it falls 30 minutes behind and shows 5:30 PM.",
      # ---- Section A: English ----
      35: "The passage says IoT devices 'collect vast amounts of information to automate tasks and improve efficiency'.",
      36: "The passage warns that 'each connected device is a potential entry point for hackers'.",
      37: "The passage closes by urging that security be built in 'from the design stage — rather than adding it later'.",
      38: "To prioritise something is to give it precedence over other things — here, cost over security.",
      39: "The passage states that 'AI is only as good as the data it learns from'.",
      40: "The passage warns that a system trained on biased data 'may reproduce or even amplify' those biases.",
      41: "The passage grants that AI is powerful while insisting on good data and continuing human oversight.",
      42: "To amplify is to make larger or stronger, i.e. to intensify.",
      43: "Diverse means made up of varied elements, so its opposite is uniform.",
      44: "A hypothetical contrary to fact takes the subjunctive 'were' in all persons: 'If I were rich'.",
      45: "'Maintenance' keeps the -ten- of 'tenant' and ends in -ance; the other spellings insert an extra 'ai' or drop the 'e'.",
      46: "Democracy is government by the people; anarchy is the absence of government and monarchy rule by one.",
      47: "'Once in a blue moon' means something happens very rarely — a blue moon being a rare second full moon in a month.",
      48: "A direct question inside quotation marks keeps its question mark inside the quotes, and a comma introduces the quotation.",
      # ---- Section A: Computer Fundamentals ----
      49: "A monitor presents results to the user, so it is an output device; mouse, keyboard and scanner all feed input in.",
      50: "The CPU fetches and executes instructions and so is called the brain; RAM and disks only store data.",
    },
    3: {
      # ---- Section C: Digital Electronics ----
      101: "NAND is AND followed by inversion, so its output falls to 0 only in the one case where the AND would be 1 — every input HIGH.",
      102: "One NAND gives AB inverted; a second NAND wired as an inverter undoes that, so two gates make an AND.",
      103: "Factor out B: AB + A'B = B(A + A') = B.1 = B.",
      104: "A D flip-flop captures the value on D at the clock edge and holds it, which is one bit of storage.",
      105: "n select lines choose among 2^n inputs, so a 4-to-1 multiplexer needs 2 select lines.",
      106: "XOR with 1 inverts: A xor 1 = A'. XOR with 0 leaves A unchanged.",
      107: "Gray code is the binary value XORed with itself shifted right one place: 5 = 0101, and 0101 xor 0010 = 0111.",
      108: "With S and R both asserted the latch is driven to set and reset at once, giving an invalid state whose outcome on release is unpredictable.",
      109: "A full adder takes three inputs — the two bits plus a carry-in — and produces a sum and a carry-out.",
      110: "Propagation delay is the time between an input change and the corresponding change appearing at the output.",
      # ---- Section C: 8085 Microprocessor ----
      111: "The 8085 is an 8-bit processor with an 8-bit data bus and a 16-bit address bus.",
      112: "LDA addr copies the byte at the given 16-bit address into the accumulator. MOV A,M goes through HL, and MVI A loads an immediate value.",
      113: "The program counter must hold a full 16-bit address, matching the 8085's 64 KB address space.",
      114: "TRAP cannot be masked by DI or SIM and sits above all the other interrupts in priority; it is vectored to 0024H.",
      115: "SID is Serial Input Data and SOD Serial Output Data, used with the RIM and SIM instructions for bit-banged serial transfer.",
      116: "The general-purpose registers are B, C, D, E, H and L — six 8-bit registers, pairable into BC, DE and HL.",
      117: "RNZ is a conditional return taken only when the zero flag is clear — Return if Not Zero.",
      118: "The 8085 stack grows downward and SP holds the address of the most recently pushed byte, i.e. the top of the stack.",
      # ---- Section C: 8086 Microprocessor ----
      119: "The 8086 is a 16-bit processor: 16-bit registers and a 16-bit data bus (the 8088 variant narrowed the external bus to 8).",
      120: "The segment register is shifted left four places and the offset added: physical address = segment x 16 + offset, giving a 20-bit address.",
      121: "The 8086 has four segment registers: CS, DS, SS and ES.",
      122: "Based addressing forms the effective address from a base register (BX or BP) plus a constant displacement.",
      123: "The 8086 has variable-length instructions and complex addressing modes, which makes it a CISC design.",
      # ---- Section C: Embedded C ----
      124: "volatile warns the compiler that the value can change outside the visible flow of the program — by hardware or an ISR — so every access must really be performed and not cached in a register or optimised away.",
      125: "GPIO is General Purpose Input/Output: pins the firmware can configure and drive or read as plain digital lines.",
      126: "The watchdog must be refreshed periodically by working code; if the software hangs and stops refreshing it, the timer expires and resets the system.",
      127: "PWM switches a line on and off rapidly, and varying the fraction of time it is on (the duty cycle) sets the average power — hence motor speed or LED brightness.",
      128: "ORing with a mask that has a single 1 in position 3 sets that bit and leaves every other bit as it was.",
      129: "~(1 << 5) is a mask of all 1s except position 5, so ANDing with it clears bit 5 and preserves the rest.",
      130: "The pointer must be volatile so the compiler never caches or reorders the hardware accesses, and the fixed peripheral address is cast to that pointer type.",
      131: "An ISR runs with other interrupts delayed, so it should do the minimum — clear the flag, capture data, signal a task — and leave the real work to normal code.",
      # ---- Section C: RTOS ----
      132: "RTOS is a Real-Time Operating System: one that guarantees responses within known time bounds, not merely fast average performance.",
      133: "A preemptive RTOS scheduler always runs the highest-priority ready task, interrupting a lower-priority one the moment the higher one becomes ready.",
      134: "A mutex enforces mutual exclusion: only the task holding it may touch the shared resource, and others block until it is released.",
      135: "A context switch saves the registers and stack state of the running task and restores those of the next, so each task resumes exactly where it left off.",
      136: "In priority inversion a low-priority task holds a resource that a high-priority task needs, so the high-priority task is stalled — and a medium-priority task can then run ahead of it. Priority inheritance is the usual fix.",
      # ---- Section C: ARM Architecture ----
      137: "ARM stands for Advanced RISC Machine (originally Acorn RISC Machine).",
      138: "ARM is a RISC design: fixed-length instructions, a load/store model and a large register file.",
      139: "Thumb encodes a subset of the instruction set in 16 bits instead of 32, roughly cutting code size at a small cost in performance.",
      140: "The Cortex-M line is built for microcontrollers and deeply embedded work; Cortex-A targets application processors and Cortex-R real-time systems.",
      141: "LDR loads from memory into a register; STR is the matching store. ARM is a load/store architecture, so arithmetic works only on registers.",
      # ---- Section C: Serial Interfaces ----
      142: "I2C needs just two lines, SDA for data and SCL for the clock, both shared by every device on the bus.",
      143: "SPI clocks data out on MOSI and in on MISO at the same time against a shared clock, so it is synchronous and full-duplex.",
      144: "UART is a Universal Asynchronous Receiver-Transmitter: it sends framed bytes with start and stop bits and no shared clock line.",
      145: "CAN was designed for vehicles and is now standard in automotive and industrial control, where its arbitration and error handling suit noisy, multi-node buses.",
      146: "SPI selects a device by pulling that device's chip-select line low, so each slave needs its own CS. I2C uses addresses on a shared bus instead.",
      147: "An actuator converts an electrical signal into a physical effect — movement, heat or light — and so is the counterpart of a sensor.",
      148: "MQTT is a lightweight publish-subscribe protocol built for constrained devices and unreliable networks, with clients exchanging messages through a broker by topic.",
      149: "An OTA update delivers new firmware over the network, so a deployed device can be updated without being physically reached.",
      150: "Zigbee and BLE are built for short range and very low power, which suits battery-powered sensors; Wi-Fi, LTE and Ethernet all cost far more energy.",
      # ---- Section B: Computer Fundamentals ----
      51: "Six 1 bits represent 2^6 - 1 = 63.",
      52: "1A3 = 1x256 + 10x16 + 3 = 256 + 160 + 3 = 419.",
      53: "Tying both inputs of a single NOR gate together gives NOR(A,A) = NOT A, so one gate is enough.",
      54: "AND is taken bit by bit: 1011 AND 1101 = 1001, since only the first and last bit positions have 1 in both.",
      55: "De Morgan's first law says the complement of a product is the sum of the complements: (AB)' = A' + B'.",
      56: "i, i++ and ++i all modify and read i between the same pair of sequence points, so the result is undefined behaviour — the compiler may print anything.",
      57: "An array argument decays to a pointer to its first element, so the function writes into the caller's array and arr[0] becomes 100.",
      58: "The macro introduces a temporary t inside a block and performs a three-step swap of the two values.",
      59: "Shifting left by 2 multiplies by 4, so 5 << 2 = 20.",
      60: "A string literal lives in read-only memory, so writing through p is undefined behaviour and typically faults. Use char p[] = \"Hello\" to get a writable copy.",
      61: "XOR works bit by bit: 1010 ^ 0101 = 1111, which is 15.",
      62: "An int is 4 bytes on a 32-bit system, so 5 of them occupy 20 bytes.",
      63: "ptr is a copy of the pointer, so advancing it changes only the local copy; a is untouched and still prints 10.",
      64: "calloc allocates the block and zero-fills it, whereas malloc leaves the contents indeterminate.",
      65: "if(x=0) is an assignment, not a comparison: it sets x to 0 and yields 0, which is false, so the else branch runs.",
      # ---- Section B: Data Structures ----
      66: "An inorder walk stopped after k nodes finds the kth smallest, costing O(h + k) — quoted as O(k) once the tree is balanced and k dominates.",
      67: "An AVL tree keeps the heights of a node's subtrees within one of each other, so the balance factor is always -1, 0 or +1; anything else triggers a rotation.",
      68: "In a B+ tree the root is required to have at least two children unless it is itself a leaf, so 'only one child' is not a property. The others all are.",
      69: "Bellman-Ford relaxes all E edges V-1 times, giving O(V x E). Unlike Dijkstra it tolerates negative edge weights.",
      70: "Overlapping subproblems means the naive recursion recomputes the same subproblem repeatedly, which is exactly what memoisation or tabulation eliminates.",
      71: "Heapsort builds a heap in O(n) and then performs n extractions costing O(log n) each, so O(n log n) even in the worst case.",
      72: "Every pair of distinct vertices contributes one edge, so there are C(n,2) = n(n-1)/2 edges.",
      73: "Counting sort tallies occurrences of key values instead of comparing elements, which is how it beats the O(n log n) comparison lower bound.",
      # ---- Section B: OOP in C++ ----
      74: "The constructor runs when obj is created and the destructor when it goes out of scope at the end of main, so the output is A then ~A.",
      75: "Compile-time (static) polymorphism is resolved by the compiler through overloading and templates; runtime polymorphism uses virtual dispatch.",
      76: "Without a virtual destructor, deleting a derived object through a base pointer runs only the base destructor and leaks the derived part.",
      77: "No. The virtual mechanism needs a constructed vtable pointer, which does not exist until the constructor has run, so constructors cannot be virtual.",
      78: "A friend declaration grants a named non-member function or class access to the private and protected members of the class.",
      79: "STL is the Standard Template Library — the containers, iterators and algorithms of the C++ standard library.",
      80: "The call s->render() is dispatched on the actual type of the object the base pointer refers to, which is runtime polymorphism.",
      81: "An empty class still has size 1, so that two distinct objects of the type get distinct addresses.",
      # ---- Section B: Operating Systems ----
      82: "The TLB caches recent virtual-to-physical page mappings so most translations avoid walking the page table in memory.",
      83: "Paging splits memory into fixed-size pages invisible to the programmer; segmentation uses variable-size units that match logical divisions of the program.",
      84: "The four Coffman conditions are mutual exclusion, hold and wait, no preemption and circular wait. Starvation is a separate problem, not one of them.",
      85: "A process that finishes before its quantum expires simply releases the CPU, and the scheduler moves on to the next process immediately.",
      86: "The page table records, for each virtual page of a process, the physical frame that currently holds it.",
      87: "fork() creates a new process as a copy of the caller; exec() replaces the current process image rather than creating one.",
      88: "A race condition is when the result depends on the relative timing of concurrent accesses to shared data, so the same program can give different answers on different runs.",
      # ---- Section B: Networking ----
      89: "TCP acknowledges, orders and retransmits data, so delivery is reliable; UDP sends datagrams with no acknowledgement, ordering or retransmission.",
      90: "HTTPS carries HTTP over a TLS session, which authenticates the server and encrypts the traffic.",
      91: "An IPv6 address is 128 bits — four times the 32 bits of IPv4.",
      92: "A /28 leaves 4 host bits, giving 16 addresses, less the network and broadcast addresses: 14 usable.",
      93: "A router forwards on IP addresses, which is layer 3. Hubs are layer 1 and switches and bridges layer 2.",
      # ---- Section B: Big Data & AI ----
      94: "YARN (Yet Another Resource Negotiator) allocates cluster resources to applications and schedules their tasks, separating that job from MapReduce itself.",
      95: "An RDD is a Resilient Distributed Dataset: a partitioned, immutable collection that can be rebuilt from its lineage if a partition is lost.",
      96: "map() is lazy — it only records the transformation. collect(), count() and save() are actions, which force the computation to run.",
      97: "A model that is too simple underfits (high bias); one that is too flexible fits noise and overfits (high variance). The tradeoff is finding the balance between them.",
      98: "K-Means groups unlabelled points by similarity, so it is unsupervised; no target values are supplied.",
      99: "On an imbalanced dataset, accuracy can be high while the minority class is missed entirely. F1 combines precision and recall and exposes that.",
      100: "TF-IDF is Term Frequency-Inverse Document Frequency: it weights a term by how often it appears in a document against how rare it is across the corpus.",
      # ---- Section A: English ----
      1: "Auspicious means giving signs of future success, i.e. promising or favourable.",
      2: "Candid means frank and outspoken, so its opposite is secretive.",
      3: "Tenacious means holding on firmly and not giving up, i.e. persistent.",
      4: "Magnanimous means generous and big-hearted, especially towards a rival; petty is the opposite.",
      5: "Impetuous means acting on impulse without thought, i.e. rash.",
      6: "'Along with her students' is a parenthetical phrase, not part of the subject, so the verb agrees with the singular 'teacher'.",
      7: "Parallelism is broken: 'a man of principles' is a phrase while 'who works hard' is a clause, so the linking 'and who' is wrong.",
      8: "'No sooner' is always paired with 'than'; 'hardly/scarcely' pair with 'when'.",
      9: "A contrary-to-fact condition takes the subjunctive 'were' for all persons: 'If I were you'.",
      10: "After 'insist that', English uses the base-form subjunctive, so 'that he be present'.",
      11: "The passage is built around ethical questions — bias, transparency and accountability — not performance or cost.",
      12: "The passage cites facial recognition systems being less accurate for darker-skinned individuals.",
      13: "The passage says the EU AI Act aims to classify AI systems by risk level and impose obligations accordingly.",
      14: "The passage glosses explainability as 'the ability to understand why an AI makes a decision'.",
      15: "The closing line states that AI ethics is 'not just a technical challenge but a socio-political one'.",
      16: "Agoraphobia is fear of open or public spaces; claustrophobia is fear of enclosed ones.",
      17: "A carnivore feeds on flesh; a herbivore eats plants and an omnivore eats both.",
      18: "An antibiotic kills or inhibits bacteria. An antiseptic is applied to surfaces and a vaccine prevents rather than treats.",
      19: "Years of research came first (Q), then the announcement (P), the world's astonishment (R), and the lasting effect (S) — QPRS.",
      20: "An extempore speech is delivered without preparation; a soliloquy and a monologue are simply speeches by one person.",
      # ---- Section A: Quantitative Aptitude ----
      21: "Sum of the first n natural numbers is n(n+1)/2 = 20 x 21 / 2 = 210.",
      22: "Moving in opposite directions the speeds add: 90 + 54 = 144 km/h = 40 m/s, and the trains must clear 300 + 200 = 500 m, so 500/40 = 12.5 seconds.",
      23: "The job takes 5 x 8 = 40 man-days, so finishing it in 4 days needs 40/4 = 10 men.",
      24: "100L at 7:3 holds 70 milk. Removing x litres of mixture takes away 0.7x milk, and the target 3:7 needs 30 milk: 70 - 0.7x = 30, so x = 57.14L.",
      25: "Amount = 15000 x 1.08^3 = 18895.68, so CI = 18895.68 - 15000 = Rs.3895.68.",
      26: "A does 1/3 in 5 days, so the whole job takes 15 days; B does 2/5 in 10 days, so 25 days. Together 1/15 + 1/25 = 8/75 per day, i.e. 75/8 days.",
      27: "They close the gap at 70 + 80 = 150 km/h, so 300 km takes 2 hours.",
      28: "Let the number be 10a + b with a + b = 10. Reversing adds 18: (10b + a) - (10a + b) = 9(b - a) = 18, so b - a = 2, giving a = 4, b = 6 and the number 46.",
      29: "Order does not matter in a committee, so it is C(8,3) = 8x7x6 / (3x2x1) = 56.",
      30: "For 2 years the difference is P(r/100)^2 = 1600 x (0.05)^2 = Rs.4.",
      31: "A 20% discount on Rs.600 gives a selling price of Rs.480, and a 20% profit means CP = 480/1.2 = Rs.400.",
      32: "Downstream speed = 30/5 = 6 km/h and upstream = 18/6 = 3 km/h, so the current is (6 - 3)/2 = 1.5 km/h.",
      33: "There are 4 kings and 13 hearts, but the king of hearts is counted in both, so 4 + 13 - 1 = 16 favourable cards out of 52.",
      34: "144 = 2^4 x 3^2, 180 = 2^2 x 3^2 x 5 and 252 = 2^2 x 3^2 x 7, so the common factor is 2^2 x 3^2 = 36.",
      35: "A's salary is 10% of 3500 = Rs.350. The remaining Rs.3150 splits 3000:4000 = 3:4, so A gets 3/7 x 3150 = Rs.1350, for Rs.1700 in all.",
      # ---- Section A: Reasoning ----
      36: "Mercury, Venus, Earth and Mars are planets; the Sun is a star.",
      37: "The differences are 3, 5, 7, 9 — consecutive odd numbers — so the next adds 11, giving 38.",
      38: "The two premises chain together: every Bloop is a Razzie and every Razzie is a Lazzie, so every Bloop is a Lazzie. The converse does not follow.",
      39: "Letters advance by two (B, D, F, H, J) while the numbers double (2, 4, 8, 16, 32), giving J32.",
      40: "Jerry is 12th from the right in a row of 25, so he is 25 - 12 + 1 = 14th from the left; positions 11, 12 and 13 lie between them.",
      41: "The hands coincide 11 times in each 12-hour period (not 12, since there is no separate coincidence near 12 o'clock), so 22 in 12 hours and 44 in 24.",
      42: "C and D are both sons of A, so their mother E is A's wife — and A's wife is B. E and B are the same person.",
      43: "Each letter moves forward one place: R->S, O->P, P->Q, E->F. Applying the same to LAKE gives MBLF.",
      44: "The terms are consecutive squares 10^2, 11^2, 12^2, 13^2, 14^2, so the missing one is 12^2 = 144.",
      45: "Some cats are dogs and every dog is a horse, so those cats are horses — the conclusion follows.",
      46: "The clock gains 10 minutes per 24 hours, so in the 12 hours from 8 AM to 8 PM it gains 5 minutes and reads 8:05 PM.",
      47: "The terms are squares counting down: 12^2, 11^2, 10^2, 9^2, 8^2, so the next is 7^2 = 49.",
      48: "The letters map to their positions in the two groups: B=2, F=6, H=8, D=4, giving 2684.",
      49: "Amit and Priya are both above Rohit, who is above Suresh, so Suresh is the shortest.",
      50: "The word is reversed and then each letter is moved back one place: MONKEY -> YEKNOM -> XDJMNL. TIGER -> REGIT -> QDFHS.",
    },
    2: {
      # ---- Section B: Computer Fundamentals ----
      51: "255 = 15 x 16 + 15, and 15 is F in hex, so 255 = FF.",
      52: "XOR outputs 1 only when its inputs differ; with both inputs 1 the output is 0.",
      53: "The 1's complement flips every bit, so 10110011 becomes 01001100.",
      54: "By the absorption law A.(A + B) = A, since A must be 1 for the product to be 1.",
      55: "Tying both inputs of a single NAND together gives NAND(A,A) = NOT A, so one gate suffices.",
      # ---- Section B: C Programming ----
      56: "*p reads the value of x, which is 10, and adding 2 gives 12. Note *p+2 adds to the value, not the pointer.",
      57: "The macro expands so y++ is evaluated twice. The comparison 5 > 10 is false and leaves y at 11, and the second y++ then yields 11.",
      58: "i++ tests the old value then increments, so the body runs with i already 1, 2 and 3, printing '1 2 3 '.",
      59: "p starts at a[0]; p++ advances it by one int to a[1], so *p is 20.",
      60: "f receives the address of a, so *x = *x + 10 writes 15 straight back into a.",
      61: "Dereferencing a NULL pointer has no defined result — the standard imposes no requirement at all, so the program may crash or do anything.",
      62: "A string literal carries a terminating '\\0', so \"hello\" occupies 6 bytes.",
      63: "7 >> 1 halves it to 3 (the low bit is shifted out) and 7 << 1 doubles it to 14.",
      64: "int (*f)() declares f as a pointer to a function returning int; without the parentheses, int *f() would be a function returning int*.",
      65: "x is a single static variable shared by both calls, so two increments take it from 5 to 7.",
      # ---- Section B: Data Structures ----
      66: "An AVL tree rebalances on insertion so its height stays O(log n), which bounds the insertion cost at O(log n) even in the worst case.",
      67: "A B-tree of order m holds at most m - 1 keys and therefore at most m children per internal node.",
      68: "DFS visits every vertex once and examines every edge once, giving O(V + E).",
      69: "Floyd-Warshall builds up shortest paths through progressively larger sets of intermediate vertices, solving all pairs in O(V^3). Dijkstra and Bellman-Ford are single-source.",
      70: "Double hashing computes the probe step with a second hash function, which avoids the clustering that linear probing suffers.",
      71: "Merge sort needs an auxiliary array the size of the input to merge into, so its space complexity is O(n).",
      72: "With * binding tighter than + and -, the expression is ((A + (B*C)) - D), whose postfix form is ABC*+D-.",
      73: "Merge sort preserves the relative order of equal keys when merging, so it is stable; quick, heap and shell sort are not.",
      # ---- Section B: OOP in C++ ----
      74: "Function overloading lets several functions share a name as long as their parameter lists differ, with the compiler picking the match.",
      75: "A pure virtual function is declared with the = 0 specifier, which makes the class abstract and forces derived classes to provide an implementation.",
      76: "The diamond problem arises under multiple inheritance, when a class inherits the same base twice through two parents; virtual inheritance resolves it.",
      77: "A copy constructor builds a new object as a copy of an existing object of the same class, and is what runs on pass-by-value and initialisation from another object.",
      78: "Marking a class final forbids any further derivation from it.",
      79: "'this' is an implicit pointer to the object on which the member function was invoked.",
      80: "Constructors cannot be virtual: the object's type is not yet established when one runs, so there is no vtable to dispatch through. Destructors can and usually should be virtual.",
      81: "The only real difference is the default access: public for struct, private for class. Both support constructors, inheritance and everything else.",
      # ---- Section B: Operating Systems ----
      82: "A state is safe when at least one ordering of the processes exists in which each can obtain its remaining need and run to completion.",
      83: "FIFO can serve more page faults with more frames, which is Belady's anomaly; stack algorithms such as LRU and Optimal never show it.",
      84: "Thrashing is the state where processes have too few frames, so the system spends nearly all its time servicing page faults rather than running code.",
      85: "Shortest Job First is provably optimal for average waiting time, since running short jobs first minimises the total time others spend waiting.",
      86: "The optimal (Belady) algorithm evicts the page whose next use lies furthest in the future. It needs knowledge of the future, so it serves only as a benchmark.",
      87: "Need records what a process may still request, so Need = Max - Allocation.",
      88: "A critical section is the part of a program that accesses shared data and must therefore not be executed by two processes at once.",
      # ---- Section B: Networking ----
      89: "ARP resolves a known IP address to the MAC address needed to deliver the frame on the local link.",
      90: "IP is the network-layer protocol — layer 3 — responsible for addressing and routing packets between networks.",
      91: "A /26 leaves 6 host bits, giving 2^6 = 64 addresses, minus the network and broadcast addresses: 62 usable hosts.",
      92: "TCP sets up a connection and guarantees ordered, acknowledged delivery with retransmission; UDP offers none of this.",
      93: "404 is 'Not Found': the server was reached but has no resource at that URL.",
      # ---- Section B: Big Data & AI ----
      94: "HDFS defaults to 128 MB blocks from Hadoop 2.x onwards; the 64 MB default belonged to Hadoop 1.x.",
      95: "Spark keeps intermediate results in memory between stages instead of writing them back to disk after every step, which is why it is far faster on iterative workloads.",
      96: "The classic three Vs are Volume (how much), Velocity (how fast) and Variety (how many different forms).",
      97: "Machine learning infers patterns from data to make predictions, rather than following rules a programmer wrote out by hand.",
      98: "An overfitted model has memorised the noise in its training set, so training accuracy is high while performance on unseen data is poor.",
      99: "Decision trees split data on feature values and serve for both classification and regression; the other options are not learning algorithms at all.",
      100: "An artificial neural network is modelled on the brain: layers of simple units pass weighted signals to one another like neurons.",
      # ---- Section A: English ----
      1: "Laconic means using very few words, i.e. brief; verbose is its opposite.",
      2: "Frugal means sparing and economical with resources, so its opposite is wasteful.",
      3: "Taciturn describes someone who says little, i.e. reserved.",
      4: "Dearth means a shortage of something, so its opposite is abundance.",
      5: "Ephemeral means lasting a very short time, i.e. transient.",
      6: "One past action finished before another past action takes the past perfect, so 'had already left'.",
      7: "'News' is an uncountable noun treated as singular, so it needs 'is', not 'are'.",
      8: "'Neither' is the right choice for two items; 'none' is used for three or more, and 'both' would need a plural verb.",
      9: "In 'one of those men who ...' the relative pronoun refers to the plural 'men', so the verb is 'are honest'.",
      10: "The jury is acting as a single body here, so the singular 'was divided' agrees with it.",
      11: "The passage defines deep learning as neural networks with many layers — the depth is in the layers.",
      12: "The passage states that Convolutional Neural Networks excel at image recognition.",
      13: "Backpropagation sends the error backwards through the network so the weights can be updated.",
      14: "The passage names computer vision, natural language processing and autonomous driving; quantum computing is never mentioned.",
      15: "The passage says errors are backpropagated 'to update weights using gradient descent'.",
      16: "A zoo houses animals generally; an aquarium holds fish, an aviary birds.",
      17: "The accident happened (Q), he was rushed to hospital (P), doctors operated (R), he recovered (S) — QPRS.",
      18: "An atheist denies the existence of God; an agnostic merely holds that it cannot be known.",
      19: "Democracy is rule by the people; autocracy is rule by one, oligarchy rule by a few.",
      20: "She started researching (S), worked late (Q), submitted the project (P), and her professor was impressed (R) — SQPR.",
      # ---- Section A: Quantitative Aptitude ----
      21: "A fills 1/12 per hour and B empties 1/18, so the net rate is 1/12 - 1/18 = 1/36 and the tank fills in 36 hours.",
      22: "Upstream speed = 18/6 = 3 km/h and downstream = 20/4 = 5 km/h, so the stream is (5 - 3)/2 = 1 km/h.",
      23: "Half-yearly compounding means 2.5% for 2 periods: 8000 x 1.025^2 = 8405, so CI = Rs.405.",
      24: "Doubling under simple interest means the interest equals the principal, so rate = 100/8 = 12.5% per annum.",
      25: "80L at 3:1 is 60 alcohol and 20 water. Keeping alcohol at 60, a 3:2 ratio needs 40 water, so 20L must be added.",
      26: "The train covers its own length plus the bridge: 500 m at 72 km/h = 20 m/s, so 500/20 = 25 seconds.",
      27: "Adding the three rates gives 2(A+B+C) = 1/18 + 1/24 + 1/36 = 1/8, so A+B+C = 1/16 and all three finish in 16 days.",
      28: "The shares are 1 + 2 + 3 = 6 parts of Rs.1200, so B gets 2/6 x 1200 = Rs.400.",
      29: "If C is the cost price, 0.8C + 200 = 1.05C, so 0.25C = 200 and C = Rs.800.",
      30: "40% of the number is 120, so the number is 300 and 60% of it is 180.",
      31: "EXAM has 4 distinct letters, giving 4! = 24 arrangements.",
      32: "The red face cards are the jack, queen and king of hearts and of diamonds — 6 of 52, which is 3/26.",
      33: "With the son aged s: 3s + 10 = 2(s + 10), so s = 10.",
      34: "1500 = P x 6 x 5 / 100 = 0.3P, so P = Rs.5000.",
      35: "The numbers are 4k and 7k with LCM 28k = 168, so k = 6 and the smaller number is 24.",
      # ---- Section A: Reasoning ----
      36: "Each term is the sum of the two before it (Fibonacci), so 13 + 21 = 34.",
      37: "The letters step back two places each time: Z, X, V, T, R, so the next is P.",
      38: "Swapping within each adjacent pair turns HO|SP|IT|AL into OH|PS|TI|LA, giving OHPSTILA.",
      39: "The only daughter of Ram's mother is Ram's sister, and she is the woman's mother — so Ram is the woman's uncle.",
      40: "The 10 km east and 10 km west cancel, leaving only the 5 km southward leg, so he is 5 km due south of the start.",
      41: "If no animal is a plant and every dog is an animal, then no dog is a plant. The second conclusion directly contradicts the premise.",
      42: "36, 49, 64, 81 and 100 are the squares of 6 to 10; 111 is not a perfect square.",
      43: "A, B and C are siblings and C is D's son, so D is their mother; E is D's husband and therefore A's father, making A his daughter.",
      44: "At 6:30 the minute hand is at 180 degrees and the hour hand at 6 x 30 + 30 x 0.5 = 195 degrees, a gap of 15 degrees.",
      45: "The terms are perfect cubes 1^3 to 5^3, so the next is 6^3 = 216.",
      46: "Each letter advances one place: A->B, C->D, E->F, G->H. Doing the same to IKMO gives JLNP.",
      47: "Bina is 15th from the bottom of 40, so she is 40 - 15 + 1 = 26th from the top; ranks 13 to 25 lie between her and Anil, which is 13 students.",
      48: "Each term is twice the previous one plus one: 95 x 2 + 1 = 191.",
      49: "B to A is 40 m and A to C is 30 m at right angles, so BC = sqrt(40^2 + 30^2) = 50 m.",
      50: "The order is C > A > B > D, so D is the youngest.",
    },
    1: {
      # ---- Section B: Computer Fundamentals ----
      51: "11010 = 16 + 8 + 0 + 2 + 0 = 26.",
      52: "2F = 2 x 16 + 15 = 32 + 15 = 47.",
      53: "AND outputs 1 only when every input is 1; OR needs just one, and NAND/NOR are the inverted forms.",
      54: "By the absorption law A + A'B = (A + A')(A + B) = 1 x (A + B) = A + B.",
      55: "NAND is universal: AND, OR and NOT can all be built from NAND gates alone (NOR is the other universal gate).",
      # ---- Section B: C Programming ----
      56: "x++ is post-increment: the old value 5 is passed to printf and only then is x raised to 6.",
      57: "The % operator gives the remainder: 10 divided by 3 leaves 1.",
      58: "The macro expands textually to 3+1*3+1, and with * binding tighter than + that is 3 + 3 + 1 = 7. Wrapping the parameter as ((x)*(x)) would give 16.",
      59: "On a 64-bit system every pointer holds a 64-bit address, so it occupies 8 bytes whatever it points to.",
      60: "a+2 points to the third element, so *(a+2) is a[2], which is 3.",
      61: "A static variable is created once and lives for the whole run of the program, unlike auto/register which die at block exit.",
      62: "malloc() returns a NULL pointer when it cannot satisfy the request, which is why the return value must be checked.",
      63: "p holds the address of x, so assigning through *p writes into x itself, making it 10.",
      64: "n & 1 isolates the least significant bit: it is 1 for odd numbers and 0 for even ones.",
      65: "Casting a double to int truncates toward zero rather than rounding, so 3.9 becomes 3.",
      # ---- Section B: Data Structures ----
      66: "A stack is Last-In-First-Out: the most recently pushed item is the first popped.",
      67: "Binary search halves the search space each step, so it takes O(log n) comparisons.",
      68: "In a full binary tree every internal node has exactly two children, which gives n leaves and n - 1 internal nodes.",
      69: "Inorder traversal of a BST visits left subtree, node, right subtree, which yields the keys in ascending order.",
      70: "Inserting at the head only needs the new node to point at the old head and the head pointer to move — O(1), with no traversal.",
      71: "BFS explores level by level, which needs the first-in-first-out behaviour of a queue; a stack would give DFS.",
      72: "Quicksort partitions into roughly equal halves on average, giving O(n log n); only badly chosen pivots degrade it to O(n^2).",
      73: "With front at index 2 and rear at index 4, the occupied slots are 2, 3 and 4 — 3 elements.",
      # ---- Section B: OOP in C++ ----
      74: "Encapsulation is the bundling of data with the functions that operate on it inside one unit.",
      75: "Members of a class default to private, whereas members of a struct default to public.",
      76: "The constructor runs automatically on object creation to initialise it; the destructor runs on destruction.",
      77: "Declaring a function virtual makes the call dispatch on the object's dynamic type at run time, which is runtime polymorphism.",
      78: "Multiple inheritance is deriving one class from two or more base classes at once; multi-level is a chain of single inheritances.",
      79: "The scope resolution operator :: cannot be overloaded, along with ., .* and ?:. Arithmetic, stream and comparison operators can be.",
      80: "A template parameterises a class or function over a type, letting one definition serve many types.",
      81: "A destructor takes no arguments and returns nothing, so there is no way to give it a second signature — it cannot be overloaded.",
      # ---- Section B: Operating Systems ----
      82: "Under priority scheduling a steady stream of higher-priority jobs can keep a low-priority process waiting indefinitely; ageing is the usual remedy.",
      83: "Deadlock needs all four Coffman conditions to hold at once, so breaking any single one of them is enough to prevent it.",
      84: "A process rarely needs a whole number of pages, so the final page is partly unused — that wasted space inside an allocated page is internal fragmentation.",
      85: "A semaphore initialised to 1 permits exactly one process into the critical section at a time, which is a binary semaphore used as a mutex.",
      86: "Shared memory maps the same physical region into several address spaces, so processes read and write it directly without kernel copies.",
      87: "ext4 is the native Linux file system; FAT32 and NTFS come from Windows and HFS+ from macOS.",
      88: "A process waiting for I/O to finish cannot use the CPU, so it is moved to the blocked (waiting) state until the operation completes.",
      # ---- Section B: Networking ----
      89: "The OSI reference model has 7 layers: physical, data link, network, transport, session, presentation and application.",
      90: "DHCP leases IP addresses and related settings to hosts automatically; DNS resolves names instead.",
      91: "A Class C address devotes its first three octets to the network, giving the default mask 255.255.255.0 (/24).",
      92: "The transport layer provides end-to-end delivery between processes; the network layer only moves packets hop by hop.",
      93: "DNS is the Domain Name System, the distributed directory that translates human-readable names into IP addresses.",
      # ---- Section B: Big Data & AI ----
      94: "HDFS is the Hadoop Distributed File System, which stores large files as replicated blocks across a cluster.",
      95: "MapReduce splits work into parallel map tasks and then reduce tasks, so a large dataset can be processed across many machines.",
      96: "MongoDB is a document-oriented NoSQL store; MySQL, Oracle and PostgreSQL are all relational.",
      97: "Supervised learning trains on examples that already carry the correct output label; unsupervised learning has no labels.",
      98: "AI is the simulation of human intelligence — learning, reasoning and self-correction — by machines.",
      99: "Apache Hadoop is a framework built specifically for distributed storage and processing of very large datasets.",
      100: "An artificial neural network is modelled on the brain: layers of simple units pass weighted signals to one another like neurons.",
      # ---- Section A: English ----
      1: "Benevolent means well-meaning and kindly, so 'kind' is the synonym.",
      2: "Verbose means using far more words than needed; its opposite is concise.",
      3: "Diligent means showing careful and persistent effort, i.e. hardworking.",
      4: "Transparent means light passes through and you can see through it; opaque is the opposite.",
      5: "Prudent means acting with care and foresight, i.e. wise.",
      6: "'Yesterday' fixes the action in finished past time, so the simple past 'went' is required.",
      7: "The subject 'He' is third person singular, so the auxiliary must be 'does not', not 'do not'.",
      8: "With 'neither ... nor', the verb agrees with the nearer subject — 'the teacher' — so the singular 'was' is correct.",
      9: "'Smarter' is already comparative, so 'more/most smarter' is a double comparative; 'then' is a time word, not a comparison word.",
      10: "'Committee' is treated as a single unit here, so it takes the singular 'has reached'.",
      11: "The passage defines cloud computing and then sets out its service models — that is its overall subject, not security or databases.",
      12: "The passage explicitly lists storage, networking and analytics among the services; artificial intelligence is never named as one.",
      13: "The passage names Infrastructure as a Service, Platform as a Service and Software as a Service.",
      14: "The passage states that users 'typically pay only for the services they use'.",
      15: "The opening sentence lists 'economies of scale' as one of the benefits offered.",
      16: "Misanthrope = one who hates mankind. A misogynist hates women; a philanthropist loves mankind.",
      17: "He was reading (S), then heard a knock (Q), so he opened the door (P) and found a stranger (R) — SQPR.",
      18: "An epitaph is the inscription on a tomb. An epilogue ends a book; an elegy is a mourning poem.",
      19: "Bilingual = two languages. A polyglot or multilingual speaker knows several.",
      20: "The students studied hard (Q) even though the exam was tough (P), so results were excellent (R) and all celebrated (S) — QPRS.",
      # ---- Section A: Quantitative Aptitude ----
      21: "Combined one-day work = 1/10 + 1/15 = 1/6, so together they finish in 6 days.",
      22: "Profit = 500 - 400 = Rs.100 on a cost of Rs.400, so profit% = 100/400 x 100 = 25%.",
      23: "SI = P x R x T / 100 = 5000 x 8 x 3 / 100 = Rs.1200.",
      24: "3 + 5 = 8 parts for 160, so each part is 20 and the larger number is 5 x 20 = 100.",
      25: "15% of 240 = 240 x 15/100 = 36.",
      26: "Passing a pole means covering its own length: 120/12 = 10 m/s, and 10 x 18/5 = 36 km/h.",
      27: "Arranging 5 distinct books is 5! = 120 ways.",
      28: "P(at least one head) = 1 - P(no head) = 1 - 1/4 = 3/4.",
      29: "Amount = 1000 x (1.1)^2 = 1210, so CI = 1210 - 1000 = Rs.210.",
      30: "60 litres in 2:1 is 40 milk and 20 water. Equal parts needs 40 water, so add 20 litres.",
      31: "12 CP = 10 SP, so profit on 10 articles equals the cost of 2: profit% = 2/10 x 100 = 20%.",
      32: "Together they fill 1/20 + 1/30 = 1/12 of the tank per minute, so 12 minutes.",
      33: "Numbers leaving remainder 3 on division by 5 are 3, 8, 13, 18, ...; of these 18 also leaves remainder 4 on division by 7.",
      34: "By alligation with water free and milk at Rs.12, water:milk = (12 - 8):(8 - 0) = 4:8 = 1:2.",
      35: "Downstream speed = 15 + 3 = 18 km/h, so 54/18 = 3 hours.",
      # ---- Section A: Reasoning ----
      36: "The terms are n(n+1): 1x2, 2x3, 3x4, 4x5, 5x6, so the next is 6x7 = 42.",
      37: "The first letter advances A, B, C, D while the second falls back Z, Y, X, W — next is EV.",
      38: "Each letter is replaced by its position: C=3, A=1, T=20 gives 3120. D=4, O=15, G=7 gives 4157.",
      39: "B is C's mother and A is B's brother, so A is C's maternal uncle.",
      40: "North 5, then right (east) 3, then right (south) 5 cancels the northward leg, leaving him 3 km due east of the start.",
      41: "'Some flowers are red' need not include any rose, and 'all roses are flowers' does not reverse, so neither conclusion follows.",
      42: "8, 27, 64 and 125 are 2^3, 3^3, 4^3 and 5^3; 100 is not a perfect cube.",
      43: "His grandfather's only son is Mohan's own father, so that man's daughter is Mohan's sister.",
      44: "At 3:15 the minute hand is at 90 degrees and the hour hand at 3 x 30 + 15 x 0.5 = 97.5 degrees, a gap of 7.5 degrees.",
      45: "The terms are perfect squares 1, 4, 9, 16, 25, so the next is 6^2 = 36.",
      46: "Each letter moves back one place: B->A, D->C, F->E, H->G. Applying the same to JLNP gives IKMO.",
      47: "The shifts in FRIEND -> HUMJTK increase by one each time: +2, +3, +4, +5, +6, +7. Applying the same pattern to CANDLE gives E, D, R, I, R, L = EDRIRL.",
      48: "Sunil is 20th from the right in a row of 40, so he is 40 - 20 + 1 = 21st from the left; between the 15th and 21st places there are 21 - 15 - 1 = 5 students.",
      49: "The differences grow by two: +4, +6, +8, +10, so the next difference is +12, giving 31 + 12 = 43.",
      50: "With A = 2B and A - 10 = 3(B - 10): 2B - 10 = 3B - 30, so B = 20.",
    },
    4: {
      1: 'Meticulous means showing great attention to detail; thorough.',
      2: 'Abate means to lessen or subside.',
      3: 'Verbose means using too many words; its opposite is concise.',
      4: 'Prolific means producing a great deal; its opposite is unproductive.',
      5: '\'To cut corners\' means to do something the cheapest/easiest way, often sacrificing quality.',
      6: 'An agenda is the list of items to be discussed at a meeting.',
      7: 'The fixed correlative structure is \'No sooner ... than\'.',
      8: 'After \'I wish\', the unreal subjunctive uses \'were\'.',
      9: '\'Each of\' takes a singular verb, so \'have\' should be \'has\' (Part B).',
      10: '\'Cleverer\' is already comparative; \'more cleverer\' is a double comparative (Part A).',
      11: '\'Compelling\' evidence is convincing/forceful, fitting \'convinced the jury\'.',
      12: 'Correct order QSRP: \'Within hours of heavy rain, the flood had submerged the entire city.\'',
      13: 'Correct order SQPR: \'Consider carefully all the options before making a final decision.\'',
      14: 'It cut processing time (efficient) but its high cost kept many small firms away.',
      15: 'The correct idiom is \'accused of\'.',
      16: '54 km/h = 15 m/s; in 25 s it covers 375 m = bridge + train → train = 375 − 250 = 125 m.',
      17: 'New total = 28 × 6 = 168; old total = 30 × 5 = 150; new member\'s age = 168 − 150 = 18.',
      18: 'Let CP = x: 1.15x − 36 = 1.25(0.8x) → 0.15x = 36 → x = 240.',
      19: '(5x+9)/(8x+9) = 8/11 gives x = 3, so the smaller number is 5x = 15.',
      20: 'P × (1.05)² = 1323 → P = 1323 / 1.1025 = 1200.',
      21: 'In 6 h (three A+B cycles) the tank is 7/8 full; pipe A fills the last 1/8 in 3/4 h → total 6¾ h.',
      22: 'Downstream = 8 km/h, upstream = 4 km/h; stream = (8 − 4)/2 = 2 km/h.',
      23: 'SI gives P = 5000; CI for 2 yr = 5000[(1.08)² − 1] = 832.',
      24: '(35% − 20%) = 15% of the number = 45 → number = 300.',
      25: 'Let smallest = x (odd). Then x + (x+2) + (x+4) + (x+6) = 80 → 4x+12 = 80 → x = 17.',
      26: 'Treat the 3 girls as one block: 5! × 3! = 120 × 6 = 720.',
      27: 'Adding the three pair-rates gives 2(A+B+C) = 1/5 → A+B+C = 1/10 → 10 days.',
      28: 'P(not red) = (3 + 4)/12 = 7/12.',
      29: 'Net factor = 1.10 × 0.90 = 0.99, i.e. a 1% decrease.',
      30: 'Total work = 8×10×6 = 480 worker-hours; 6×8 = 48 per day → 480/48 = 10 days.',
      31: 'Cups are a subset of plates, so some plates are cups (II). \'Some cups are spoons\' is not guaranteed.',
      32: 'Metals ⊂ shiny ⊂ expensive → all metals are expensive (I) and some expensive things are metals (II). Both follow.',
      33: 'The books that are pens cannot be pencils → some books are not pencils (I). II is too strong.',
      34: 'Doctors exist as a subset of graduates → some graduates are doctors (II). I is not guaranteed.',
      35: 'All pilots are brave; no brave person is weak → no pilot is weak (I); pilots are a subset of brave persons (II). Both follow.',
      36: 'Fish exist and can swim → some swimmers are fish (II). A whale swimming does not make it a fish; I does not follow.',
      37: 'Order is K, M, O, J, N, L. The person immediately to the left of N is J.',
      38: 'Between M (position 2) and N (position 5) sit O and J — two persons.',
      39: 'O is at position 3. O\'s immediate neighbours are M (left) and J (right).',
      40: 'Clockwise order: U, V, W, X, Y, Z. V is 2nd, its opposite (4 seats away in a 6-seat table) is... Y is opposite V.',
      41: 'Facing the centre, \'right\' means anticlockwise. W\'s anticlockwise neighbour is V.',
      42: 'Going clockwise: W → X → Y. So X sits between W and Y.',
      43: 'Each letter shifts +1: L→M, I→J, O→P, N→O → MJPO.',
      44: 'Pattern is ×2 + 1: 47 × 2 + 1 = 95.',
      45: 'Pattern is n² + 2: 3² + 2 = 11 and 5² + 2 = 27.',
      46: '8 = 2³, 27 = 3³, 64 = 4³ are perfect cubes; 100 is not.',
      47: 'R is S\'s son and T is S\'s husband, so R is T\'s son. Q (R\'s sister) is T\'s daughter.',
      48: 'South 5 km then North 5 km cancel out. Only the 3 km East displacement remains.',
      49: 'The hands of a clock coincide exactly 11 times in any 12-hour period.',
      50: 'Pattern is nⁿ: 1¹=1, 2²=4, 3³=27, 4⁴=256, 5⁵=3125.',
      51: '45 = 32+8+4+1 = binary 101101.',
      52: '1\'s complement inverts every bit: 10110010 → 01001101.',
      53: '2 KB = 2 × 1024 = 2048 bytes.',
      54: 'Octal 17 = 1×8 + 7 = 15.',
      55: 'An AND gate outputs 1 only when both inputs are 1.',
      56: 'By the absorption law, A + A\'.B = A + B.',
      57: 'The three XOR-swap steps swap the values: a=20, b=10.',
      58: 'x == 5 is true, so the ternary expression evaluates to 10.',
      59: 'The loop prints i for i = 1, 2, 3 using post-increment → 123.',
      60: '\'%d\' prints the integer (ASCII) value of \'A\', which is 65.',
      61: '*arr dereferences the pointer to get arr[0] = 10; then +1 gives 11. (Not *(arr+1).)',
      62: '5 & 10 = bitwise AND: 0101 & 1010 = 0000 = 0.',
      63: 'sizeof does not evaluate its operand at runtime, so n remains 0. Output is \'4 0\'.',
      64: '\'a = 5\' is an assignment returning 5 (non-zero = true). Output: True.',
      65: 'A static local variable retains its value across function calls.',
      66: '% has higher precedence than +: 3 % 2 = 1, then 5 + 1 = 6.',
      67: 'Left-shifting by 2 multiplies by 4: 10 × 4 = 40.',
      68: 'int (*p)[5] declares p as a pointer to an array of 5 ints.',
      69: 'Prefix + * 2 3 4 → (* 2 3) = 6, then (+ 6 4) = 10.',
      70: 'Binary search worst case ≈ ⌈log₂(15+1)⌉ = ⌈log₂ 16⌉ = 4 comparisons.',
      71: '7 nodes fill levels 0, 1, 2 perfectly (1+2+4 = 7), so height = 2.',
      72: 'In postorder (Left → Right → Root), the root is visited last.',
      73: 'A heap supports O(log n) insert and O(1)/O(log n) extract-min/max — ideal for a priority queue.',
      74: 'Bubble Sort performs O(n²) comparisons and swaps in the worst case.',
      75: 'A good hash function distributes keys uniformly → O(1) average search.',
      76: 'A doubly linked list node has two pointers: prev (previous) and next.',
      77: 'A perfect binary tree of height h has 2^(h+1) − 1 nodes.',
      78: 'Level-order (breadth-first) traversal processes nodes level by level using a queue.',
      79: 'Function overriding via virtual functions gives runtime polymorphism (dynamic dispatch).',
      80: 'Protected members are accessible within the class itself and its derived (subclass) classes.',
      81: 'The base-class constructor always runs before the derived-class constructor.',
      82: 'The scope-resolution operator :: is one of the few operators that cannot be overloaded in C++.',
      83: 'A friend function can access private/protected members but is not a class member and is not inherited.',
      84: 'Templates enable generic (type-independent) programming — the same code works with any data type.',
      85: 'With only private constructors, external code cannot instantiate the class directly (Singleton pattern).',
      86: 'Oracle is a database management system (DBMS), not an operating system.',
      87: 'Turnaround time = completion time − arrival time (submission to finish).',
      88: 'P1 runs 0–2, then P2 runs 2–4 and finishes (burst=2 used up). P2 completes at time 4.',
      89: 'The convoy effect is a well-known drawback of FCFS scheduling.',
      90: 'The page table maps logical page numbers (virtual) to physical frame numbers in RAM.',
      91: 'A binary semaphore (value 0 or 1) initialized to 1 for mutual exclusion is called a mutex.',
      92: 'Number of pages = 2¹⁶ / 2¹⁰ = 2⁶ = 64 pages.',
      93: '\'No preemption\' condition: a resource can only be released voluntarily by the process holding it.',
      94: 'These are contiguous memory allocation (placement) strategies for partitioning main memory.',
      95: 'SSTF (Shortest Seek Time First) always picks the request nearest the current head position.',
      96: 'A \'zombie\' process has finished but its entry remains in the process table until the parent reads its exit status.',
      97: 'The Transport layer (Layer 4) provides end-to-end reliable delivery, error recovery, and flow control.',
      98: 'SMTP (Simple Mail Transfer Protocol) is used to send/transfer email between mail servers.',
      99: 'A MAC (hardware) address is 48 bits = 6 bytes, usually written as 6 hex pairs.',
      100: 'Class B addresses (128.x–191.x) have default subnet mask 255.255.0.0 (/16).',
    },
}
