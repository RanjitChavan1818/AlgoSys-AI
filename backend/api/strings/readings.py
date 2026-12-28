"""Section order is shared across all languages so switching preserves the current concept."""
from .examples import sample

TOPICS = [
    ("fundamentals","String Basics","Easy","Read characters, follow indices and understand how text is stored.",
     "declare index walk edit codes","index walk",
     ["Why can two strings that look the same have different lengths?","A visible symbol can use several code points. Encodings can also use several bytes or code units for one code point."]),
    ("operations","String Operations","Easy","Join, compare, extract and transform text using the right methods.",
     "concat compare slice replace case split reverse number subs","slice reverse concat edit",
     ["How can you check a subsequence without creating every possible selection?","Keep the next required position and advance it only on a match. The earliest match leaves the most room for the remaining symbols."]),
    ("algorithms","String Algorithms","Medium","Use counts, moving boundaries and prefix matches to solve text problems.",
     "pal freq anagram unique prefix naive lps kmp","pal anagram freq subs fixed variable unique naive lps kmp hash z center trie dp",
     ["Why keep the last border after a full match?","The matched suffix can already be the start of the next match. Resetting to zero misses overlapping occurrences such as aba in ababa."]),
]
METHODS = {
    "Python":["len(s), s[i]","a + b, a == b","s[l:r]","s.find(x), s.replace(x,y)","s.strip(), s.split()",'"-".join(words)',"s.upper(), s.lower()","int(s), str(n)"],
    "C":["strlen(s), s[i]","strcat(dst,src), strcmp(a,b)","memcpy then append a null byte","strstr(s,x), copy into a sized buffer","isspace, strtok on writable text","Append into a checked buffer","toupper, tolower","strtol, snprintf"],
    "C++":["s.size(), s.at(i)","a + b, a == b","s.substr(l,r-l)","s.find(x), s.replace(pos,len,y)","find_first_not_of, istringstream","Append separators with +=","std::toupper, std::tolower","std::stoi, std::to_string"],
    "Java":["s.length(), s.charAt(i)","a + b, a.equals(b)","s.substring(l,r)","s.indexOf(x), s.replace(x,y)","s.strip(), s.split(regex)",'String.join("-", words)',"s.toUpperCase(), s.toLowerCase()","Integer.parseInt(s), String.valueOf(n)"],
}
NOTES = {
    "declare":["A Python str holds Unicode text. Indexing gives a one-character str. Single and double quotes both create strings.",
               "A char holds one byte. 'A' is a character constant and \"A\" includes a terminating zero. The array for Ada needs four bytes.",
               "Use char for one byte and std::string for an owned sequence of char values. A string literal can initialize a string.",
               "A char holds one UTF-16 code unit. Use single quotes for a char and double quotes for a String."],
    "index":["len counts code points. The last character is s[-1]. Invalid indexing raises IndexError.",
             "strlen scans to the first null byte and counts bytes before it. Out-of-bounds reads have undefined behavior.",
             "size() gives the number of char units in constant time. Use at() for checked access.",
             "length() counts UTF-16 code units. charAt throws for an index outside the string."],
    "walk":["A for loop binds each code point to ch.","Stop at the null byte. Calling strlen on every iteration can repeat a full scan.","A range-based for loop visits each char.","charAt visits one UTF-16 code unit at a time without copying the string."],
    "edit":["Strings are immutable. A list of characters can be edited, then joined into a new string.",
            "A writable char array can change in place. Never write through a pointer to a string literal. Keep the terminator intact.",
            "std::string allows replacement of existing characters. A raw character array needs separate length or terminator handling.",
            "String is immutable. toCharArray creates an editable copy. StringBuilder is useful for repeated edits."],
    "codes":["ord returns the Unicode code point. chr performs the reverse conversion.",
             "This example assumes an ASCII-compatible execution character set. UTF-8 can use several bytes per character.",
             "The cast shows the byte value on an ASCII-compatible system. UTF-8 byte positions can split a character.",
             "codePointAt reads a code point starting at a UTF-16 offset. A supplementary symbol can occupy two units."],
    "concat":["For many pieces use join to avoid repeatedly copying a growing prefix.","strcat needs a terminated destination with enough room for both words and the final zero. Eight bytes suffice here.","+= extends the string. Growth can reallocate its buffer.","For repeated appends use StringBuilder to avoid rebuilding every intermediate string."],
    "compare":["== checks content. Ordering compares code points.","strcmp returns a negative value, zero or a positive value. Comparing pointers instead tests addresses.","std::string compares contents. Two raw pointers do not have the same comparison semantics.","Use equals for content. == compares references. compareTo returns a signed comparison result."],
    "slice":["A slice excludes its stop position and can clip to the length.","The precision limits printing to three bytes. This is a view for output, not an owned copy.","substr takes a start and a count. Passing the end index as the count would include an extra letter.","substring takes a start and an exclusive end. Both must be valid boundaries."],
    "replace":["find returns −1 on failure. A count of 1 limits replacement to the first match.","strstr returns a pointer or NULL. The two words here have equal byte lengths. Longer replacements need more space.","Check for npos before replacing the four characters starting at the match.","replace changes all literal matches and returns a new string. indexOf returns −1 for a missing match."],
    "case":["Unicode case conversion can change length. Use casefold for caseless matching when appropriate.","Pass unsigned char values or EOF to ctype functions. Results depend on the locale.","Convert arbitrary char input to unsigned char before passing it to cctype functions.","Locale.ROOT gives language-neutral case rules. Use a specific locale when the language matters."],
    "split":["split() collapses whitespace. strip() removes only outer whitespace.","strtok modifies the buffer. The space delimiter here handles spaces only.","Stream extraction skips whitespace. Insert a separator only after the first word.","strip requires Java 11 or later. split takes a regular expression. Handle an all-blank line separately."],
    "reverse":["A reversed slice makes a new string in O(n) space.","Swap bytes in a writable array using O(1) extra space.","std::reverse exchanges char units in place with O(1) extra space.","A StringBuilder copy takes O(n) space. Its reverse method preserves valid surrogate pairs."],
    "number":["Invalid integer text raises ValueError. Python integers can grow beyond machine width.","For untrusted input also check that parsing consumed digits, inspect errno for range errors and check bounds before arithmetic.","stoi can accept a numeric prefix. Check its consumed length and handle invalid_argument and out_of_range.","parseInt rejects invalid or out-of-range int text with NumberFormatException."],
}

# Title, definition, example walkthrough, optional lab
SECTIONS = {
    "declare":("Characters and strings","A string is an ordered sequence of text. A name, a route and a message can each be stored as one value.","Declare name and initialize it with Ada. Printing the value preserves letter order.",None),
    "index":("Length and indexing","Indices start at zero. For length n, forward character positions run from 0 to n−1. Empty text has no first character.","code → [0 c] [1 o] [2 d] [3 e]. The length is 4 and position 1 holds o.","index"),
    "walk":("String traversal","Traversal means visiting characters in order. One scan is enough to count occurrences.","In banana, a occurs at 1, 3 and 5. Each visit costs constant work, giving O(n) time and O(1) extra space.","walk"),
    "edit":("Mutability and character arrays","Mutable storage lets you edit a position. An immutable string requires constructing a new value when the text changes.","cat → change position 0 → bat. Only the first character changes.","edit"),
    "codes":("ASCII and Unicode","ASCII assigns 128 codes, including 65 for A. Unicode assigns code points across writing systems. A displayed symbol can combine several code points.","A is U+0041, or 65 in decimal. A single smiling emoji can need four UTF-8 bytes and two UTF-16 units.","index"),
    "concat":("Concatenation","Concatenation joins text end to end. Spaces appear only when you include them.","rain + bow → rainbow. Building a fresh result copies both inputs.", "concat"),
    "compare":("Comparison","Lexicographic comparison stops at the first difference. When one word is a prefix of another, the shorter word comes first.","car and cat share ca. The next letter r precedes t, so car comes first. Worst case O(min(n,m)) for a direct scan.",None),
    "slice":("Substrings and slicing","A substring keeps a consecutive range of characters. With half-open boundaries [l,r), the length is r−l.","planet → positions 1,2,3 → lan. Copying k characters takes O(k) time.","slice"),
    "replace":("Search and replace","Search locates a pattern. Replacement changes the matched range while preserving the surrounding text.","grey sky → locate grey at 0 → blue sky. Always consider what happens when the pattern is absent.",None),
    "case":("Uppercase and lowercase","Case conversion changes letter forms. Choose consistent rules before comparing case-insensitive identifiers.","Uppercase a becomes A. Lowercase B becomes b. Joining gives Ab.",None),
    "split":("Whitespace, split and join","Trimming removes whitespace at the edges. Splitting separates words, and joining places a separator between them.","Ignore the outer spaces, read red and blue, then place one hyphen between them.",None),
    "reverse":("Reverse with two pointers","Reversal exchanges the first and last characters and continues inward. The two positions meet or cross after at most floor(n/2) swaps.","stop → ptos → pots. Time O(n). Reversing storage units alone may break complex Unicode text.","reverse"),
    "number":("From text to a number","Digits in a string describe a number but are still text. Parse a valid decimal value before adding to it.","042 → 42 → 43. Formatting an identifier as a number loses leading zeros.",None),
    "subs":("Substring or subsequence?","A subsequence preserves order but can skip positions. In abcde, bcd is contiguous and ace is a subsequence only.","Match a, skip b, match c, skip d, match e → print 1. Each successful match leaves as much room as possible for the rest. O(n+m) time.",None),
    "pal":("Palindrome · two pointers","A palindrome reads the same in both directions. Compare the outermost remaining pair and stop at the first mismatch.","radar → r=r → a=a → center d. Print 1 for a match. An empty string also passes. A reversed copy costs O(n) storage. Two indices use O(1) extra space and O(n) time.","pal"),
    "freq":("Character frequencies","A frequency table stores how many times each character appears. Build one when several questions reuse the same counts.","banana → b:1, a:3, n:2. Looking up a gives 3. One scan replaces repeated searches.","freq"),
    "anagram":("Anagram checking","Anagrams use every character equally often. Sorting both words costs O(n log n) for equal lengths. A balance table avoids sorting.","Add each letter of listen. Subtract each letter of silent. All balances reach zero, so print 1. A set alone misses repeated letters.","anagram"),
    "unique":("Sliding window · longest distinct substring","Keep a contiguous range with no repeats. Instead of restarting at each position, remember the position after each character’s last occurrence.","abba → a → ab → b → ba. The second b moves left to 2. The final a must not move it backward. Best length 2. A scan from each start can take quadratic time on a growing alphabet.","unique"),
    "prefix":("Longest common prefix","Compare one column at a time across all words. Stop at the first mismatch or the end of the shortest word.","flower, flow, flight → f matches → l matches → o differs from i. Return fl. For k words and shortest length m, O(k(m+1)) time and O(1) working space excluding input and output.","prefix"),
    "naive":("Naive pattern matching","Align the pattern at each possible start and compare until a mismatch. This works well for small inputs and needs no preprocessing.","ababa with aba → start 0 matches, 1 fails, 2 matches. Count 2. For n ≥ m > 0 the worst case is O((n−m+1)m) time and O(1) extra space. A longer pattern has no matches.","naive"),
    "lps":("Build the LPS table","LPS[i] is the length of the longest proper prefix of the pattern through i that is also its suffix. Proper excludes the entire prefix being examined.","ababaca → 0,0,1,2,3. At c fall back from 3 to 1 to 0 without moving the input cursor. The last a gives 1. Each fallback undoes earlier growth, so construction takes O(m) time and O(m) space.","lps"),
    "kmp":("KMP · reuse a matched prefix","Knuth–Morris–Pratt searches without backing up in the text. On mismatch after j matches, try LPS[j−1] and compare the same character again. Use it for repetitive inputs or repeated searches with one pattern.","For aba the table is [0,0,1]. In ababa, a match ends at 2. Keep one matched a, read ba and count another match ending at 4. O(n+m) time and O(m) storage for a nonempty pattern.","kmp"),
}


def page(topic,lang):
    _,name,_,lead,keys,_,review = topic
    cases=[]
    for key in keys.split():
        title,intro,trace,lab = SECTIONS[key]
        code,out=sample(key,lang)
        info=[]
        if key in NOTES:
            info.append([lang,NOTES[key][["Python","C","C++","Java"].index(lang)]])
        if key in ("freq","anagram","unique"):
            info.append(["Storage","A dictionary has expected constant-time key operations. Expected linear time and O(d) space for d distinct keys." if lang=="Python" else
                         "Use 128 counters for ASCII only. Linear time and constant table space. For wider alphabets use a map."])
        if lang=="Java" and key in ("freq","anagram","unique","naive","kmp","pal","subs","lps"):
            info.append(["Java","The algorithm scans char arrays. Converting the input strings to arrays here also costs linear time and space."])
        if key in ("kmp","naive"):
            info.append(["Boundary","Use a nonempty pattern in these examples. The lab counts the empty pattern at every boundary."])
        cases.append(dict(key=key,title=title,intro=intro,details=info,explanation=trace,code=code,output=out,stringLab=lab))
    blocks=[]
    if name=="String Operations":
        labels=["Length and access","Join and compare","Extract [l,r)","Find and replace","Trim and split","Join words","Change case","Parse and format"]
        blocks.append(dict(heading=lang+" method reference",fold=True,table=[["Task","Syntax or approach"],*map(list,zip(labels,METHODS[lang]))]))
    return dict(lead=lead,blocks=blocks,cases=cases,review=review,stringPage=True,**cases[0])
