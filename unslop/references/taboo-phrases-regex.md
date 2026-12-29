# Taboo Phrases: Detection Regex

Mechanical detection patterns for the catalog in `references/taboo-phrases.md`, grouped by category. Quoted spans, markdown blockquotes, and code fences are masked before scanning by default, so quoted examples stay exempt. Soft patterns fire only under the gates noted in their comments (frequency, whole-line, or document-level); do not apply them as plain substring bans.

```
# Throat-clearing (case-insensitive)
(?i)(here's the thing|the uncomfortable truth|it turns out|let me be clear|the truth is|let's be real)

# Emphasis crutches
(?i)(full stop\.|period\.|let that sink in|make no mistake|read that again)

# "<abstract noun> is/are real" emphasis closer (spare literal "is it genuine?")
(?i)\b(?:the |that |this )?(?:struggle|stakes|pain|threat|risk|danger|fear|hype|magic|hustle|grind|stress|pressure|burnout|tension|mechanic)\s+(?:is|are|was|were)\s+(?:very |so |all too )?real\b

# Binary contrast pattern
(?i)(not because .+\. because|isn't the problem\.|feels like .+\. it's actually|\b\w+\s+(?:isn'?t|aren'?t|is not|are not)\s+[^.\n]+?\.\s+it'?s\b)

# Fragmentation
\. (That's it\.|And that's|That's the)
(?i)(?:^|[.!?]\s+|\n)\s*the\s+[a-z][a-z\-']*(?:\s+[a-z][a-z\-']*){0,2}\s+loop\.
(?i)\b\w+\s+things\.\s+one\s+thing\b

# Filler adverbs
(?i)^(interestingly|importantly|crucially|fundamentally),

# Significance inflation
(?i)(stands as a testament|pivotal moment|indelible mark|rich tapestry|cornerstone of)

# Promotional language
(?i)(nestled|boasts a|breathtaking|must-visit|in the heart of|world-class|state-of-the-art|a hidden gem)

# Superficial -ing analyses
(?i),\s+(highlighting|showcasing|underscoring|fostering|demonstrating|reflecting|signaling|paving the way)

# Vague attributions
(?i)(experts argue|industry reports|some critics|many believe|it is widely regarded)

# Copula avoidance
(?i)(serves as a|stands as a|represents a|constitutes a|functions as a|operates as a)

# Communication artifacts
(?i)(i hope this helps|certainly!|great question|happy to help|let me know if you need)

# Reader-steering + vague endorsement
(?i)(here's what's interesting|here's what caught my eye|here's what stood out|worth reading|worth paying attention to|worth a look|worth exploring|worth checking out|worth your time)

# Reasoning-chain artifacts
(?i)(let me think step by step|breaking this down|to approach this systematically|here's my thought process|working through this logically)

# Acknowledgment loops
(?i)(you're asking about|to answer your question|the question of whether)

# Novelty inflation
(?i)(introduced a term|coined the phrase|a concept nobody's naming|a problem nobody talks about|the insight everyone's missing|what nobody tells you about)

# Knowledge-cutoff disclaimers
(?i)(as of my last|as of my knowledge cutoff|based on my training data|based on available information)

# Generic positive conclusions
(?i)(the future looks bright|exciting times lie ahead|only time will tell|one thing is certain|continues to evolve)

# Negative parallelisms
(?i)(not only .+? but also|it's not just about|not merely .+? but)

# Contrastive definitions (soft; exempts imperative/numeric corrections + authentication idiom)
(?im)(?:^|[.!?]\s+)(?![a-z]*\b(?:use|run|write|keep|drop|make|ship|add)\b)[a-z][^.!?\n]{10,}(?<!real)(?<!genuine),\s+not\s+(?:a |an |the )?[a-z][^.!?\n]{0,45}[.!?]
(?i)\b(?:isn'?t|aren'?t|wasn'?t|weren'?t)\s+(?:a |an |the )?[^,.!?\n]{2,45},\s+(?:it'?s|that'?s|they'?re)\s+[^.!?\n]{1,45}[.!?]

# Slogan & template cadence (soft; fragment_template fires only at 2+ occurrences)
(?im)(?:^|[.!?]\s+)\b(?:ship|emit|build|deploy|render|run|write|export|scan|track|save|load|push)\b(?:\s+[^\s.!?]+){1,3}[.!?]\s+\b(?:ship|emit|build|deploy|render|run|write|export|scan|track|save|load|push)\b(?:\s+[^\s.!?]+){1,3}[.!?]
(?im)(?:^|[.!?]\s+)[a-z][\w'-]*s\s+that\s+[^.!?\n]{1,40}[.!?]
(?im)(?:^|[.!?]\s+)one\s+[^,.!?\n]{1,30},\s+(?:two|three|four|five|\d+)\s+[^,.!?\n]{1,30}[.!?]
(?i)\b(?:loop|story|experience|magic|feedback|workflow)\s+ships?\s+(?:inside|within|with)\b|ships?\s+(?:inside|within)\s+(?:the|your|a|an)\b

# Standalone slogan/spec fragment lines & headers (soft; whole-line only — embedded counts stay clean)
# slogan_fragment: "N X, one Y." ("Four presets, one input.")
(?:^|\n)[ \t]*(?:#{1,6}[ \t]*|>[ \t]*|[-*+][ \t]+)?(?:\*\*)?(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+[^,.!?\n]{1,40},\s+one\s+[^,.!?\n]{1,40}[.!?](?:\*\*)?[ \t]*(?=\n|$)
# spec_fragment: "N noun-phrase, past-participle ..." ("Eight criteria, scored 1 to 5.")
(?:^|\n)[ \t]*(?:#{1,6}[ \t]*|>[ \t]*|[-*+][ \t]+)?(?:\*\*)?(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+[^,.!?\n]{1,40},\s+(?:[a-z]+ed|built|written|drawn|made|split|set|done|shown|given|taken)\b[^.!?\n]{0,40}[.!?](?:\*\*)?[ \t]*(?=\n|$)

# Headline slogan cadence (soft; DOCUMENT-LEVEL — fires only at 3+ line matches)
(?i)(?:^|\n)[ \t]*(?:[a-z0-9][\w'-]*(?:[ ,]+[a-z0-9][\w'-]*){0,4}[.!?][ \t]+){1,3}[a-z0-9][\w'-]*(?:[ ,]+[a-z0-9][\w'-]*){0,4}[.!?][ \t]*(?=\n|$)

# Tool anthropomorphism (soft)
# tier A reflexive self-agency, fires anywhere; adjacency + "...out" lookahead spare "cleans up after itself" / "sorts itself out"
(?i)\b(?:the|these|those|its)\s+(?:suite|scanner|gates?|tool|system|pipeline|bench|rules?|tests?|code|models?|loop|harness)\s+(?:\w+ly\s+)?\w+\s+(?:(?:itself|themselves)(?!\s+out\b)|its\s+own\s+\w+)
(?i)(?:^|[.!?]\s+|\n)it\s+(?:\w+ly\s+)?\w+\s+(?:(?:itself|themselves)(?!\s+out\b)|its\s+own\s+\w+)
# tier B strongly-volitional verb, standalone-line only (excludes reads/runs/checks/returns/learns)
(?i)(?:^|\n)[ \t]*(?:#{1,6}[ \t]*|>[ \t]*|[-*+][ \t]+)?(?:\*\*)?(?:(?:the|its|this)\s+(?:suite|scanner|gates?|tool|system|pipeline|bench|rules?|tests?|code|models?|loop|harness)\s+|it\s+)(?:decide|hunt|want|know|believe|care|refuse|judge|think)(?:s|es|d|ed)?\b[^.!?\n]{0,55}[.!?](?:\*\*)?[ \t]*(?=\n|$)

# False concession structures
(?i)((while|although) .+?, .+? (remains|is still) .+?(challenge|concern|open question|limitation|constraint))

# AI vocabulary
(?i)\b(delve|garner|interplay|intricate|tapestry|underscore|multifaceted|paramount|burgeoning|notwithstanding|henceforth|aforementioned|pertaining to|resonates?|sheds light|strikes a balance|paints a picture|double-edged sword|substrate|load-bearing|wedge)\b

# Importance pre-announcements
(?i)(why this is load-bearing|why this matters)

# False ranges
(?i)(from .+? to .+?, from .+? to|spanning everything from|ranging from .+? to)

# Rhetorical question openers
(?im)(^\s*(?:but\s+)?what does this mean for|^\s*so why should you care\??|what's next\?)

# Parenthetical hedging
(?i)(\((?:and,?\s+)?(?:perhaps|more importantly|increasingly|more precisely|arguably)\b[^)]*\))

# Numbered list inflation
(?im)(^(?:here are|these are|the top)\s+\d+\s+(?:reasons|things|takeaways|lessons|ways)\b|three key takeaways|five things to know|top seven)

# Em-dash overuse (HIGH PRIORITY)
\u2014              # Any em-dash usage (flag for review)
\u2014[^\u2014]*\u2014  # Multiple em-dashes in same paragraph

# Colon reveals
(?i)(the (?:answer|secret|key|trick|truth|reality|problem|solution|takeaway|lesson|difference|reason) (?:is|was|isn't|remains))\s*:

# Commonly missed tells
(?i)(it's no secret|speaks volumes|the elephant in the room|it begs the question|sends a clear message|at the intersection of|resonates with|here's why\b|let's dive in|let's unpack|the bottom line|the key takeaway|it's clear that|what's clear is|buckle up|food for thought|raises the bar)

# Quote exemptions
# By default, quoted spans, markdown blockquotes, and code fences are masked before scanning.

# Elegant variation (requires manual review - look for entity cycling)
# "The company... the firm... the organization... the enterprise"
```
