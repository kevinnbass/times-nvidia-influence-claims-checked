YOUR TASK: A BLIND READING OF 69 STATEMENTS OF ONE NEWSPAPER ARTICLE. READ ONLY THE TWO FILES NAMED HERE.

You are one of two readers working apart. Your reading is compared with the other's, so it must be your own.

The article: the article’s saved text (not in this folder) . Its body is lines 445 to 1126
(the New York Times, Dec. 17, 2026, "How Nvidia's Secretive, High-Pressure Influence Campaign Reshaped A.I. Rules").
The statements: the list of statements given to the readers (id and article lines; not in this folder) (id, the line numbers of the passage in
that file, and a short paraphrase that tells you WHICH statement in those lines is meant; several rows share lines).

DO NOT OPEN any other file of this study’s working folder (no tables/, no helpers/ results, no report/, no figure/),
nor anything under the desk’s files. Other readers' answers are there and would spoil yours. No web.
Read only; write only inside your own folder. Delete nothing. No git. Start no agents. Message no one.

Read the whole article body once first (context decides who "they" and "the people" are). Then, for each of the 69 rows,
read the passage at its lines again and answer four questions about the statement AS THE ARTICLE WORDS IT (not about
whether it is true):

1. voice: who asserts it?
   own      the article says it in its own voice: neither the sentence that carries the statement, nor a clause or
            sentence directly tied to it ("they said", "the people said", "according to ..."), gives a source for it.
   named    the article gives it to a named person, to the company (a statement, a spokesman, "Nvidia said"), or to a
            named document, data set, outlet or organization.
   unnamed  the article gives it to unnamed people ("people familiar with ...", "former officials said").
   A direct quotation of a named person is "named". If one part of the statement is in the article's own voice and
   another part is sourced, answer for the part the paraphrase leads with and say so in the note.

2. actor: whose act is it, in the article's words?
   nvidia   the statement says that Nvidia, Mr. Huang, or another Nvidia executive or employee DID something (said,
            argued, paid, gave, asked, hired, lobbied, pressured, circulated, met ...).
   allies   it says only that others described as acting for or allied with Nvidia did something (a firm it hired,
            "its allies"), not Nvidia itself.
   none     anything else: an act of someone else (the President, a department, a senator, an analyst, an account), an
            outcome or result, an opinion or characterization, background. Also "none" when Nvidia's part is only
            suggested by where the sentence stands and is not stated in the sentence.

3. hedged: y if, in that passage or the sentence next to it, the article itself says Nvidia's part is not known, not
   clear, denied without rebuttal, or could not be established; otherwise n.

4. deciding_words: the exact words of the article (copied letter for letter from the file, one line or less) that decide
   your answers to 1 and 2; and source_words: the exact words that give the source ("said two people familiar ..."), or
   blank when voice is own.

Write /YOUR FOLDER/reading.tsv, tab-separated, one line per row, all 69, in the order of rows.tsv:
id, lines, voice, actor, hedged, deciding_words, source_words, note (a few words, only where you hesitated).
Then check with a short script of your own that every deciding_words and source_words string is found in the article
file at or within three lines of the row's lines (after normalizing whitespace and kinds of quotation mark), and fix
what is not. Write result.md: the counts by voice and by actor, the number of rows that are voice own AND actor nvidia
AND hedged n, the ids of those rows, and the rows where you hesitated and why. Keep it under 60 lines.
