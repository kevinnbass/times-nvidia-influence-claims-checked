# The Times on Nvidia's influence campaign, checked claim by claim, and the money on each side

This folder checks, one claim at a time, the New York Times article of Dec. 17, 2026, "How Nvidia's Secretive,
High-Pressure Influence Campaign Reshaped A.I. Rules". It also sets the money Nvidia's side has put toward politicians
since Jan. 1, 2025 beside the money Anthropic's side has put toward them. Everything here is a draft and has not been
audited by a person (audit: incomplete).

A person's gift is that person's own money. A side groups the company, its PAC, people who name it as their
employer, and lobbyists named on its lobbying reports. A record of money does not show that a gift changed a vote,
a statement or a rule.

## The pictures

All are in `figure/`. The cards are 3000 pixels wide and at most 1.25 times as tall as wide. Beside each card is
`NAME.html` (the card as laid out) and `NAME.txt` (its text). `set_main.html` and `set_all.html` are the two pages
the cards are cut from.

- `cards/claims_1_count.png`: the count. Of the statements the article makes in its own voice about an act of Nvidia,
  how many stand on a public record or a named person. The rule and its range are printed on the card.
- `cards/claims_2_standing.png`: all 69 claims by standing; what stands, what is thin, and the central claim.
- `cards/claims_main_01.png` to `_06.png`: the sixteen main claims. Each gives what the article says, the article's
  source, the article's own caveat, what the record shows, and the standing.
- `cards/money_1_channels.png`: the money channel by channel (lobbying, lobbyists' gifts, the company PAC,
  employees' gifts, state politics, Public First Action, the inaugural committee, the White House ballroom).
- `cards/money_2_members.png`: gifts to members of Congress, politician by politician and by party.
- `cards/claims_all_01.png` to `_12.png`: all 69 claims, by topic.
- `flow.png`, `members.png` (and `.svg`): two detailed money figures. `flow` is the two-sided flow chart (Nvidia's
  network on one side, Anthropic's on the other, politicians in the middle, with dollar figures). `members` is
  politician by politician: the three members the article quotes against Nvidia, the 20 members who received the most
  from Anthropic's side, and the 10 who received the most from Nvidia's side (a member who stands in both lists is
  printed in both). Their type is small: they are for a page, not a phone. A third detailed figure of the study,
  channel by channel, is not published here; the card `cards/money_1_channels.png` carries its rows, and the tables
  and scripts still name it.
- `members_flow.png` (and `.svg`): the same two drawings as one wide picture, `members` on the left and `flow` on the
  right.
- `SHA256SUMS_pictures.txt`: the sha256 of the 25 pictures.

## The count, and its rule

The count card states the rule so: "Counted: sentences that at least three of four readers (A.I. models, working
apart) took as the article's own, naming no source and not hedged, about an act of Nvidia, Huang or its staff: 20 of
the 69 claims checked." Of those 20, 7 stand on a public record or a named person. The card adds: "Each reader alone
counts 15 to 24 such sentences, and 29% to 36% of them stand."

In the study's own words: a statement is counted when at least three of the four readers read it as the article's
own words, naming no source and not hedged, about an act of Nvidia, Huang or Nvidia's staff: 20 statements, of which
7 stand on a public record or a named person. Under each reader alone the set runs from 15 to 24 statements, and the
share that stands from 29% to 36%. Without reader c, 22 statements and 8 stand. No row is placed by hand.

The four readers each read the article and said, for every statement, who asserts it and whose act it is. Three of
them saw none of this study's tables. Reader c, the independent desk's first checker, had seen an earlier count of
the study (its 27 rows), so the count is also given without it. The four readings (their answers in full; the passages they copied
shortened to six words) and the two briefs the readers were given are in `tables/readings/`; each statement's four readings and votes are in `tables/claims_voice.tsv`; the count
under each reader and other rules is in `tables/claims_count_sensitivity.tsv`.

## What "standing" means

Standing is what a claim rests on: a public record, a named person, unnamed people, or nothing that can be checked.
Six classes are in use, with the number of the 69 claims in each (`tables/claims_final.tsv`, column `verdict_key`; the names as the cards print them):

| Standing | Claims |
|---|---|
| On the public record | 8 |
| A named source, on the record | 17 |
| Supported in part | 14 |
| Event documented; Nvidia's part is not | 15 |
| Unnamed sources only | 6 |
| No source; cannot be checked | 9 |

A seventh class, "contradicted by the record", exists in the tables; no claim is now ruled so.

## The tables

- `tables/claims_final.tsv`: the 69 statements: the article's lines, the claim, the article's quoted words, how the
  article sources it, its own caveat, the reply in the article, what the record shows and where, the standing, and
  whether it is counted. `tables/claims_rulings.tsv`: every ruling that changed a row, and why.
- `tables/card_key_claims.tsv`, `card_lead.tsv`, `card_texts.tsv`, `card_money_rows.tsv`: every word of the cards.
  `tables/card_quotes.tsv`: the quotations on the cards from pages other than the article.
- `tables/flow_edges.tsv`: every dollar flow drawn, with what it counts, its dates, the filing date it runs through,
  and its source. `tables/edges_extra.tsv`: the inaugural committee, the ballroom and Nvidia's PAC.
  `tables/edges_from_checks.tsv`: a double count found by a checker and taken out.
- `tables/member_money_both_sides.tsv`: the 533 sitting members, each side's money to each.
- `tables/sources_final.tsv`: the people and groups the article relies on, and what the record shows of their funders.
- `tables/state_ca_search.tsv`: California's own search of state gifts.
- `tables/gaps_state.tsv`: every finding of the checks and what was done with it.
- `quotations.tsv`: every quotation on the 22 cards, with whose words it is and where it stands.
- `passages.tsv`: for each of the 69 claims, the article's quoted words and its caveat.
- `numbers.json`: every number printed on the 22 cards and the table and row it comes from.
- `tables/PATHS_REPLACED.tsv`: the study's working files named in the tables, and what each was replaced by here (a
  web address, a filing, or the name of a table that is not public).

In the tables, "saved page" with an id names a copy of a web page the study saved; its address stands beside it.
"Checker H" with a number names one of the A.I. checkers whose results are not in this folder.

## How it was checked

By scripts and A.I. models, not by a person. Nine confirm-only checks by checkers that did not build the study read
every number and quotation, the cards, the corrections of each round, the open points, and six groups of money
figures at their primary filings (all six equal). One more check was made by an independent desk's own checker. The
count rests on the four readings above. The scripts stop when a quotation is not found in its source or a number
cannot be filled from a table. Each finding and what was done with it is a row of `tables/gaps_state.tsv`.

The money figures run through Federal Election Commission filings received to Dec. 9, 2026, and lobbyists' own
contribution reports to June 30, 2026.

## What is still open

- Which member each lobbyist's gift belongs to, and whether the lobbyist was named for the company that quarter: the
  decisions of the replay of gifts to members that the study reads, not made again here.
- Filings after Dec. 9, 2026; lobbyists' gifts for July to December 2026; Nvidia's PAC's year-end report
  (`tables/gaps_state.tsv` G35).
- Rows of `tables/gaps_state.tsv` that are not closed: G30 (the Frontier Ledger does not hold Anthropic's $50,000 to
  the 2025 inaugural committee), G31 (a post that would need a search of X), G32 (the author and circulator of the white paper
  on Matheny: no copy found), G33 (who paid for Nicholas Brown's post at Commerce, and whether anyone asked for his
  removal), G34 (whether the
  $25 million for the ballroom was paid, and any primary record of it), G62 (a joint fundraiser and AnthroPAC's late
  report), G70 (Florida lines that may belong to Anthropic's state figure, which may be low by up to $665,000), G76
  (whether two rulings follow one rule).

## What is not in this folder, and why

- The article's text. It is the Times's. For each of the 69 claims the folder quotes the sentence or clause of the
  article that carries it and the article's own caveat (`passages.tsv`; the `quote` and `hedge` columns of
  `tables/claims_final.tsv`), and the quotations printed on the cards (`quotations.tsv`). Measured on this folder,
  about 30% of the words of the article's body stand in such quotations (words in a run of six or more consecutive
  words of the article found in some file here); the longest unbroken run is 39 words. The readers' tables give only
  the first six words of each passage a reader relied on (`tables/readings/NOTE.txt`). Line numbers are those of the
  study's saved copy of the article.
- Saved copies of other outlets' and bodies' pages. Each is named by its web address instead.
- The study's working files (the frozen count of employees' gifts, the replay of gifts to members, the nvidia
  project's tables of lobbying reports, the checkers' results). Where one has a public copy, the tables name it: the
  Frontier Ledger tables are in its release d00fd4739f08 (https://kevinnbass.github.io/frontier-ledger/). The others
  are marked "not public".

## How to rebuild the cards

From this folder, with Python 3, and with playwright (Chromium) and Pillow for the second step:

    python3 -I scripts/build_cards.py --write     # figure/cards/set_main.html and set_all.html, from tables/, numbers.json, quotations.tsv
    python3 scripts/render_cards.py                # each card: NAME.png (3000 px wide), NAME.html, NAME.txt; exit 1 if a card is too tall, has small text or overflows

`build_cards.py` stops when a card row names no claim, a number has no value, or a quotation on a card is not in
`quotations.tsv`. The renderer also writes reduced views into `looks/cards_views/`.

`scripts/as_run/` holds the study's other scripts as they were run, for reading. They read stores that are not in
this folder (the article's saved text, saved pages, the frozen count, the replay, the Frontier Ledger tables), and
the folders of the machine they ran on are named in them by tokens such as `<this study>`, so they do not run from
here.

## Fonts

Newsreader and Inter (`figure/fonts/`), each under the SIL Open Font License, Version 1.1; the licence texts are
`figure/fonts/newsreader-license.txt` and `figure/fonts/inter-license.txt`.
