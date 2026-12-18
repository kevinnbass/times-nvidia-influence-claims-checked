# Task: a blind reading of 69 passages of one newspaper article (desk request R-337). You classify; you judge no one.

You write only in your own folder (its input/ folder is read only for you). You start no agents, send nothing, fetch nothing from the web. Plan on 40 minutes; run date when you begin; save READING.tsv as you go (every ten rows).
YOU ARE BLIND ON PURPOSE. Do NOT open any of these, whatever you think they might add: this study’s working folder (anything in it), the independent desk’s check, draft_1, TASK_CHECK.md, TASK_DRAFT.md, any helper folder there, the folder of earlier figures, desk/REQUESTS.md. Your two inputs are all you read: input/article.txt (The New York Times, Dec. 17, 2026, "How Nvidia's Secretive, High-Pressure Influence Campaign Reshaped A.I. Rules"; the body is lines 445 to 1126) and input/statements.tsv (69 rows: an id, the line numbers of a passage, another reader's short summary of the statement meant, and the article's words that reader quoted). The summary only tells you WHICH statement in those lines is meant; it is not evidence, and where it differs from the article's words the article's words govern.

## The question, for each of the 69 rows
Read the passage at its lines (and as many lines before and after as you need to see who is speaking). Then answer three things, each from a closed list.
A. `who_says_it`: who, in the grammar of the article's own sentence, asserts the statement?
   - `the_article_itself`: the article says it in its own voice and names no source for it in that sentence or as that sentence's attribution (a link or a document named elsewhere in the paragraph does not make the sentence attributed unless the sentence says "according to", "records show", "said" or the like).
   - `a_named_person_or_body`: the sentence gives it as what a named person, company, agency, document or outlet said or shows.
   - `unnamed_people`: the sentence gives it as what unnamed people, officials, experts or "people familiar" said.
B. `what_is_asserted_of_nvidia`:
   - `an_act_of_nvidia`: that Nvidia (the company, its chief executive, its employees or people acting for it) DID something (said, paid, met, pressed, hired, asked, gave, argued, sought).
   - `an_aim_or_state_of_nvidia`: what Nvidia wanted, believed, feared or was (no act).
   - `an_act_of_others`: what someone else did (the government, a member of Congress, an analyst, a group), with Nvidia at most as its object or its beneficiary.
   - `an_outcome_or_judgment`: an outcome, a characterisation or an opinion (who won, what it led to, how unusual it was).
C. `hedged`: `yes` when the article itself qualifies the statement in that sentence or the next ("it is not clear whether", "may have", "appeared to", "could not be determined"); else `no`.
Also give `deciding_words`: the few words of the article (copied exactly, with their line number) that decide A, and one short `note` only where a row is hard (two statements in one passage: say which you read and classify the one the summary means).

## Deliver
READING.tsv: id, lines, who_says_it, what_is_asserted_of_nvidia, hedged, deciding_words, note (69 rows, in the input's order).
COUNTS.md: by script from READING.tsv, the cross table of A by B; then the count of rows with who_says_it = the_article_itself AND what_is_asserted_of_nvidia = an_act_of_nvidia AND hedged = no, and their ids; the same with hedged = yes; the count for a_named_person_or_body and for unnamed_people with an_act_of_nvidia, and their ids. Then: the ten rows you found hardest, with why, in one line each. Then a line saying you opened none of the forbidden paths.
A short result.md in your helper folder: the counts only.
