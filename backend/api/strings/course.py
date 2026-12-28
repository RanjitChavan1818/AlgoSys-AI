"""Package the original question bank as three independently tracked topics."""
from collections import defaultdict
from django.utils.text import slugify
from api import course_merge
from .readings import TOPICS, page

REDIRECT = {"index":"index","walk":"walk","edit":"replace","slice":"slice","reverse":"reverse","concat":"concat",
            "subs":"prefix","pal":"pal","anagram":"anagram","freq":"freq","fixed":"unique","variable":"unique",
            "unique":"unique","naive":"naive","lps":"lps","kmp":"kmp"}
MOVE = {"Reverse words":"operations","String rotation":"operations","Is subsequence":"operations","Distinct substrings":"operations"}


def assemble(old,example):
    source = {l["content"]["lab"][4:]:(ch["slug"]+"/"+l["slug"],l) for ch,lessons in old for l in lessons}
    result=[]
    tasks=defaultdict(list)
    for pos,topic in enumerate(TOPICS,1):
        slug,name,level,lead,keys,legacy,_ = topic
        aliases,questions,redirects=[],[],{}
        for key in legacy.split():
            alias,row=source.pop(key)
            aliases.append(alias)
            redirects[alias]=REDIRECT.get(key,"practice")
            questions.extend(row["questions"])
            for task in row["problems"]:
                tasks[MOVE.get(task["title"],slug)].append(task)
        readings={lang:page(topic,lang) for lang in ("Python","C","C++","Java")}
        content=dict(theory=lead,aliases=aliases,sections=redirects,readings=readings,links=[],
                     lab="str-"+keys.split()[0],examples=[example(c["code"]) for c in readings["Python"]["cases"]])
        lesson=dict(slug=slugify(name),position=1,title=name,minutes=0,content=content,questions=questions,problems=tasks[slug])
        result.append((dict(slug=slug,title=name,level=level,position=pos,description=lead),[lesson]))
    if source:
        raise ValueError("Unmapped Strings lessons")
    for bank in tasks.values():
        bank.sort(key=lambda p:("Easy","Medium","Hard").index(p["difficulty"]))
    return result


def archive(old):
    return course_merge.archive(old,"strings",{(s,slugify(t)) for s,t,*_ in TOPICS})


def transfer():
    course_merge.transfer("strings")


EXPLAIN = {
    "str-display-a-string":"Read the whole line once and print it unchanged. Changing case or adding prompts changes the expected answer.",
    "str-boundary-characters":"The input is nonempty. Index 0 selects its first character and -1 selects the last. They coincide for a one-letter word.",
    "str-character-codes":"Apply ord to each input letter in order. Convert the numbers to text and join them once so no trailing space is added.",
    "str-vowels-and-consonants":"Normalize case for the vowel test. Since every input character is a letter, subtracting the vowel count from the length yields the consonant count.",
    "str-case-counts":"Count upper and lowercase letters on the original input. Converting the whole word first would erase the information you need.",
    "str-traverse-with-positions":"Pair each character with its zero-based position using enumerate. Joining the formatted pieces once avoids repeatedly copying a growing result.",
    "str-extract-the-middle":"Use (n-1)//2 as the first included index and n//2+1 as the exclusive end. For lengths 3 and 4 these select one and two letters respectively.",
    "str-find-the-first-occurrence":"find returns the start of the earliest occurrence and -1 when absent. A manual scan must also check the last possible starting position.",
    "str-reverse-a-string":"Step through the original string backward to build a new string in linear time. A mutable character buffer could instead swap its outer pairs in place.",
    "str-lexicographic-comparison":"The first unequal character decides the order. If all compared letters agree, compare lengths. Return zero only for identical words.",
    "str-count-words":"Splitting without a separator groups repeated whitespace into a single boundary. Counting spaces and adding one would overcount repeated spaces.",
    "str-join-a-sentence":"Split into words and join the tokens with a single hyphen. The separator belongs only between neighboring tokens.",
    "str-remove-whitespace":"Split on runs of whitespace and join with an empty separator. Trimming alone would leave the interior spaces.",
    "str-replace-a-character":"Replace lowercase a throughout the input. The operation returns a new string and preserves uppercase A.",
    "str-convert-case":"Produce both conversions directly from the original string, printing uppercase first. Each conversion takes a linear scan.",
    "str-reverse-words":"Split once, reverse the sequence of words and join with one space. Reversing the input characters would also reverse the spelling of every word.",
    "str-string-rotation":"Generating each rotation copies the same letters repeatedly. Equal lengths plus membership in two copies of the first word cover every possible cut. KMP can guarantee linear matching time.",
    "str-is-subsequence":"Avoid generating every subsequence. Take the earliest available match for the next required letter. This leaves the largest possible suffix for the rest.",
    "str-distinct-substrings":"Insert each nonempty interval into a set to collapse duplicates. Copying and hashing slices can take cubic work, acceptable for 30 characters. A suffix array with adjacent common prefix lengths can count without storing every slice.",
    "str-isomorphic-strings":"Check equal lengths and keep both forward and reverse mappings. A single direction could allow two different letters to map to the same letter.",
    "str-group-anagrams":"Sort each word to form a signature and append to its group in input order. For a fixed alphabet a tuple of letter counts can replace sorting.",
    "str-first-repeat-event":"Scan from left to right with a set. Stop at the first letter already seen. In abba this returns b even though a appears earlier.",
    "str-stable-deduplication":"A set checks membership quickly but does not preserve output order. Append each newly seen character to a list and join once.",
    "str-string-compression":"Remember the start of the current run. At the next change or end of input, subtract the start from the boundary to get the run length. Emit the letter and count together.",
    "str-find-all-anagrams":"Rebuilding a sorted signature for every window repeats work. Count the entering character, remove the outgoing one and drop zero counts. Compare with the target counts at each full window. A mismatch counter can avoid repeated map comparisons.",
    "str-distinct-triples":"Check the three characters at each start. A set of size three means all differ. The window size is constant, so the scan is linear.",
    "str-one-replacement":"A window needs its length minus its most frequent count in replacements. While that exceeds one, shrink from the left. Recomputing the maximum is bounded by the fixed alphabet size.",
    "str-longest-substring-without-repeating-characters":"Checking every start repeats comparisons. Store the last position of each letter and jump past it when necessary. Never move left backward. The resulting scan takes expected linear time.",
    "str-naive-pattern-search":"Try every alignment up to and including n-m. Move by one even after a match so overlaps count. KMP avoids rechecking long matching prefixes.",
    "str-lps-construction":"Trying every shorter prefix independently repeats comparisons. Reuse the last border and fall back to its own border on mismatch. Each advance can be undone only once, giving linear time.",
    "str-repeated-substring-pattern":"Subtract the longest proper border from the length to find the shortest candidate period. It must be shorter than the word and divide the length exactly.",
    "str-shortest-palindrome":"The last border of the word, a fresh separator and the reversed word is the longest palindromic prefix. Reverse the unused suffix and prepend it. A longer preserved prefix means fewer added letters.",
    "str-rabin-karp-search":"Remove the outgoing weighted letter, shift the remaining fingerprint and add the next letter. Verify every hash match against the pattern because collisions are possible. Keep the most recent true match.",
    "str-z-construction":"Keep a half-open interval that matches the prefix. Reuse a known match only up to its right boundary. Extend by comparison and enlarge the interval when needed. This avoids quadratic rescanning.",
    "str-longest-palindromic-substring":"Expand around both single letters and gaps. Record a winner only when it grows longer to keep the earliest tie. This costs quadratic time versus cubic checking of every slice. Manacher can reuse radii in linear time.",
    "str-count-palindrome-spans":"Expand around all odd and even centers. Each successful expansion produces one distinct interval, including equal text at different positions. Summing precomputed palindrome radii can count in linear time.",
    "str-prefix-suggestions":"A single prefix query can scan the words directly. A trie shares common paths. Increment the visit count for each word, then follow the query path to read its count, including duplicates.",
    "str-distinct-permutation-count":"Generating permutations repeats identical arrangements. Divide the factorial by each multiplicity factorial. Adding a letter multiplies the old answer by the new length and divides by the new count of that letter.",
    "str-longest-common-substring":"A matching pair extends the previous diagonal length. Reset on a mismatch because a substring cannot skip a character. Keep the greatest value anywhere in the table. Two rows give linear storage in the row width.",
    "str-palindromic-subsequence":"Compare the word with its reverse using longest common subsequence lengths. The final length equals the longest palindromic subsequence length. This computes a length without enumerating all selections.",
    "str-valid-anagram":"Sorting both strings takes O(n log n). Add one for each letter of the first word and subtract one for each of the second. All counters must return to zero. Expected linear time and constant space for a fixed alphabet.",
    "str-minimum-window-substring":"Trying each start and expanding from scratch can take quadratic time. Keep a deficit per character and the total still missing. Once covered, remove left characters until coverage breaks. Each boundary moves forward at most n times.",
    "str-kmp-pattern-search":"Direct search can repeat the same comparisons at each alignment. Build the pattern borders once, then fall back to the previous border on a mismatch. Preserve the last border after a match to find overlaps in O(n+m) time.",
    "str-first-unique-character":"Counting again at each position can be quadratic. Build counts once and scan the original order for the first count of one. Expected O(n) time.",
    "str-longest-common-prefix":"The candidate can only shrink. Drop its last character until the current word starts with it. Comparing columns instead avoids allocating repeated shorter copies.",
    "str-edit-distance":"Trying every edit branches repeatedly. Store the minimum cost for each prefix pair. A match carries the diagonal cost, otherwise take one plus the cheapest insertion, deletion or replacement.",
    "str-longest-common-subsequence":"Enumerating subsequences is exponential. For each prefix pair, extend the diagonal on a match or skip one of the two final letters. Two rows suffice for the length.",
    "str-valid-phrase-palindrome":"Normalize case and remove whitespace, then compare with the reversed copy. A pair of indices skipping spaces can avoid allocating the copies.",
}


