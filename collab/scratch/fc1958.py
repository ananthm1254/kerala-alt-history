import re
p = 'research/real/1958.md'
t = open(p, encoding='utf8', newline='').read()
n0 = len(t)

def rep(a, b, count=None):
    global t
    assert a in t, a[:50]
    t = t.replace(a, b) if count is None else t.replace(a, b, count)

# status and note
rep('status: researched        # skeleton -> researched -> fact-checked', 'status: fact-checked        # skeleton -> researched -> fact-checked')
rep('researched: 2026-11-15\n', 'researched: 2026-11-15\nfact_checked: "2026-11-15, fact-checker agent (one spawn); corrections applied by Claude. Not decoded by the agent, read by Claude with pypdf: the India NNP row (Economic Survey 1999-2000 App. 1.1) and the Ceylon 1958 Part II figures; the Ceylon 1958 CPI average is still not read."\n') if '\r\n' not in t else None
# Supreme Court opinion date
t = t.replace('(17 May)', '(22 May)').replace('**17 May** the Supreme Court reported', '**22 May** the Supreme Court reported').replace('| 17 May | Supreme Court', '| 22 May | Supreme Court')
t = t.replace('Supreme Court on 17 May', 'Supreme Court on 22 May')
# assent
t = t.replace('became law in January-February 1959 [S, dates differ by source]', 'became law on assent of 19 Feb 1959 (gazetted 24 Feb; Act 6 of 1959) [S, fact-checked]')
t = t.replace('(law in January 1959 per one page, assent 19 Feb 1959 per another)', '(assent 19 Feb 1959, gazetted 24 Feb, Act 6 of 1959; "January 1959" in one page is wrong; the exact re-passage day in November was not found)')
t = t.replace(' [? date conflict]', '')
# toll
t = t.replace('**108 deaths in Kerala, 74 of them at a Lok Sahayak Sena camp at Sasthamkotta** [S 1958_in_Kerala]', '**at least 74 deaths at a Lok Sahayak Sena camp at Sasthamkotta (the Lok Sabha record of 30 Apr 1958 corrects 64 to 74); 108 in Kerala per one Wikipedia page only [?]**; the Commission of Inquiry report was laid on 11 Aug 1958')
t = t.replace('Folidol is a trade name of parathion, so this may not be a conflict; the fact-checker confirms', 'Folidol is a trade name of parathion, so the pages do not conflict (fact-checked)')
t = t.replace('| Poisoned flour: 108 dead in Kerala |', '| Poisoned flour: at least 74 dead at Sasthamkotta, 108 in Kerala per one page |')
# Mother India
t = t.replace('26 Mar Academy Awards (*Mother India* nominated for Best Foreign Language Film, as India\'s first)', '26 Mar the 30th Academy Awards ceremony (*Mother India* was nominated, the first Indian film to be)')
t = t.replace('- India: 26 Mar *Mother India* nominated [S].', '- India: *Mother India* nominated for the 30th Academy Awards (ceremony 26 Mar; the announcement date was not found) [S].')
# Devikulam
t = t.replace('**19 May** Rosamma Punnoose won the Devikulam by-election', '**May (19 May per Wikipedia only)** Rosamma Punnoose won the Devikulam by-election by 7,089 votes over the Congress candidate B. K. Nair, after his election petition voided her 1957 win; she was sworn in again on 30 Jun')
# Burma
t = t.replace('Burma: nothing found (the 1958 Burma pages were empty in this run).', 'Burma: U Nu asked Ne Win on 26 Sep to head a caretaker government; Parliament voted him Prime Minister on 28 Oct (some sources say sworn in 27 Oct); he handed back to U Nu on 4 Apr 1960 after elections in Feb 1960 [S fact-checker: https://en.wikipedia.org/wiki/Ne_Win%27s_First_Cabinet].')
# Pakistan
t = t.replace('27 Oct Ayub Khan displaces Mirza** [S 1958_Pakistani_coup]', '27 Oct Ayub Khan displaces Mirza (Mirza exiled 27 Nov)** [S 1958_Pakistani_coup]')
open(p, 'w', encoding='utf8', newline='').write(t)
print(n0, len(t), t.count('17 May'), t.count('January 1959'))
