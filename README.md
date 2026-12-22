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
  **Corrected Dec. 22, 2026:** employees gave members of Congress $6,444,014 on Anthropic's side (printed: $7,087,699) and
  $279,790 on Nvidia's (printed: $280,290); Anthropic's PAC gave them $207,500 (printed: $220,750). The other rows stand.
- `cards/money_2_members.png`: gifts to members of Congress, politician by politician and by party.
  **Corrected Dec. 22, 2026:** 50 members, not 58, received $50,000 or more from Anthropic's side, and part of the money
  the card counts did not go to the members' "own committees" (see "Changes since the first publication").
- `cards/claims_all_01.png` to `_12.png`: all 69 claims, by topic.
- `flow.png`, `members.png` (and `.svg`): two detailed money figures. `flow` is the two-sided flow chart (Nvidia's
  network on one side, Anthropic's on the other, politicians in the middle, with dollar figures). `members` is
  politician by politician: the three members the article quotes against Nvidia, the 20 members who received the most
  from Anthropic's side, and the 10 who received the most from Nvidia's side (a member who stands in both lists is
  printed in both). Their type is small: they are for a page, not a phone. A third detailed figure of the study,
  channel by channel, is not published here; the card `cards/money_1_channels.png` carries its rows, and the tables
  and scripts still name it.
  **Corrected Dec. 22, 2026, `members` (also in `members_flow` and `members_ads`):** the bars count gifts to joint
  fundraising committees whole, so some are too long: Jon Ossoff $218,939, of which $131,999 went to party
  committees; 50 members, not 58, received $50,000 or more.
  **Corrected Dec. 22, 2026, `flow` (also in `flow_all` and `members_flow`):** of the $7,087,699 drawn from people who name
  Anthropic to sitting members, $892,185 went on to party committees and $94,500 to other PACs and candidates, and
  $306,000 drawn to other PACs and joint committees reached members.
- `members_flow.png` (and `.svg`): the same two drawings as one wide picture, `members` on the left and `flow` on the
  right.
- `ads.png` (and `.svg`): who paid for which ad (added Dec. 18, 2026; see "Ads beside the gifts" below). One block
  for each group that paid, named above its bars with what it got from Public First Action; one row a race; ads
  against a candidate run left and ads for a candidate run right, on one scale; the chain from Anthropic's announced
  $40 million to Public First Action to the committees is drawn once at the top; a last block shows Public First
  Action's own TV time (billed by invoice; ordered with no invoice found).
- `members_ads.png` (and `.svg`): two panels, `members` on the left and `ads` on the right, each at its own scale.
- `flow_all.png` (and `.svg`): the flow chart with the same advertising as gray ribbons: Anthropic's announced
  $40 million, Public First Action, the seven committees it gave to, and their ads, into boxes headed "Advertising:
  no politician received it".
- `SHA256SUMS_pictures.txt`: the sha256 of the 28 pictures.

The cards are three series, each numbered within itself: the overview (`claims_1_count`, `claims_2_standing`), the
sixteen main claims (`claims_main_01` to `_06`), and all 69 claims (`claims_all_01` to `_12`); `money_1_channels` and
`money_2_members` are the two money cards.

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

## Ads beside the gifts, and the rule (first version, Dec. 18, 2026)

A gift to a politician's committee is on that committee's report. An ad is not: it is the spending of the group
that bought it, and no politician received it. The figures `ads` and `flow_all` set ads beside the gifts without
adding the two into one number.

The rule: a committee's independent expenditures (ads, mail, texts, canvassing; here "ads") are counted beside the
gifts when half or more of its receipts come from one side's sources, and only from its first receipt from Public
First Action on. Three kinds of source are kept apart and the share is given with and without the first: Public First
Action; another committee of the same table (Public First); people who name the company as their employer.

Public First Action is a nonprofit that names no donors and says it has raised over $80 million. Anthropic announced
$40 million to it and says that money cannot be used to influence the election of any candidate. Its spokesperson
told Mission Local (Oct. 14, 2026) that none of the $3.5 million it gave to the committee that supported Scott Wiener
came from Anthropic. The filings do not show whose money a given payment of Public First Action was, and nothing here
says that anyone at either company chose an ad, a candidate or a member.

What the rule does (`tables/spending_committees.tsv`): of the seven committees Public First Action gave to, five get
half or more of their receipts from it, from Public First and from people who name Anthropic, and four of those ran
ads: $28,223,574 for candidates and $4,912,542 against, from each committee's first receipt from it on. Without Public
First Action only Public First passes, and it ran none: every ad counted rests on Public First Action's money. Of 146
committees read at their own FEC reports (`tables/committees_formal.tsv`), none gets half of its receipts from
Nvidia's side.

A third kind of spending is on no FEC report: TV time Public First Action bought itself under a member's name or
district. For the three members the article quotes against Nvidia the study read the stations' political files at
the FCC and Google's list of political ads (`tables/spending_issue_ads.tsv`, `tables/issue_ad_creatives.tsv`): Hawley
$581,560 billed by invoice and $381,805 more ordered; Banks $9,450 and $242,035; Mast $4,575 and $1,850. Time ordered
with no invoice in the files may not all have run. The stations' files give labels ("MO- Hawley", "IN-Banks",
"FL-21"), not the ads' words; what the Indiana ad said is not known. Other members, other markets, cable, radio,
streaming and Meta were not read.

## Changes since the first publication

- Dec. 22, 2026: a correction of the money of the members of Congress (`tables/member_money_both_sides.tsv`, the cards
  `money_1_channels` and `money_2_members`, and the figures `members`, `members_flow`, `members_ads`, `flow` and
  `flow_all`). The count put a gift to a joint fundraising committee whole under the member the committee is named for.
  The reports of the committees that received the money show that part of it went elsewhere.
  - Anthropic's side, too high: $986,685 counted for 37 members went on to party committees ($892,185) or to
    other PACs and candidates ($94,500). The largest: Pete Ricketts $203,500, of which $133,000 went to
    party committees; Jon Ossoff $218,939, of which $131,999; John Thune $110,000, of which $88,000;
    Roger Wicker $113,000, of which $70,000. Five gifts of Anthropic's PAC ($13,250) were voided on Oct. 21, 2026.
  - Anthropic's side, too low: $356,000 that 17 members' own committees report was missing, $319,000 of it through
    funds shared by several members.
  - With both, 50 members, not 58, received $50,000 or more from Anthropic's side, and all members together $7,192,891,
    not $7,836,826. Of the three members the article quotes, Jim Banks received $27,500 (printed: $19,500)
    and Brian Mast $56,500 (printed: $59,500); Josh Hawley's sum stands.
  - Nvidia's side, by the same rule: $5,167 counted for three members went elsewhere, and $21,817 that nine members' own
    committees report was missing. All members together received $722,578, not $705,928. None received $50,000 or
    more; the largest total is $32,938, not $36,438, to Jon Ossoff.
  - The pictures and the table stand as first published and print the first figures. The corrected sums are in
    `tables/member_money_correction.tsv`.
- Dec. 18, 2026: the figures of the advertising were added (`flow_all`, `ads`, `members_ads`). A first version that
  drew the ads into the bars of the members figure (`members_all`, `members_flow_all`) was taken out the same
  evening: gifts and ads on one scale hid both; it is in the repository's history (commit 1e7d6f0). Also added,
  `tables/station_documents.tsv`: each station's invoice or order behind Public First
  Action's TV buys for the three members, with its address at the FCC.
- Dec. 18, 2026: a correction, in two steps the same evening. Seven committees the count had classed as super PACs or
  hybrid PACs were candidates' own committees when the gifts were made (`tables/committee_kind_corrections.tsv`):
  $14,125.00 (Anthropic's side) and $9,807.50 (Nvidia's) moved from "other super PACs" to "candidates not in
  Congress"; no total of either side changes. The flow charts (`flow.png`, `flow_all.png`, and the flow inside
  `members_flow.png`) carry it: to candidates $779,264 and $2,580,384 (first drawn as $769,457 and $2,566,259); to
  other super PACs $122,584 and $2,126,452 (first $132,391 and $2,140,577); the box of super PACs on Anthropic's side
  $5,486,352 (first $5,500,477). For a few hours the pictures carried only two of the seven committees, and so
  printed $769,906 and $131,942 on Nvidia's side (commits 4089d1b to 1e7d6f0).
- Dec. 18, 2026: the flow chart, in both versions, states under each side's heading what the company paid for
  lobbying, and its node of the lobbyists' own gifts reads "Gifts by the lobbyists on ... lobbying reports". A
  reader had taken those gifts ($444,323 on Nvidia's side) for the lobbying bill.
- The first drawings are in the repository's history (commit e0cb778).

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
  `tables/card_quotes.tsv`: the quotations on the cards from pages other than the article, and the station labels and
  video words named in the section on ads, each with its source.
- `tables/flow_edges.tsv`: every dollar flow drawn, with what it counts, its dates, the filing date it runs through,
  and its source. `tables/edges_extra.tsv`: the inaugural committee, the ballroom and Nvidia's PAC.
  `tables/edges_from_checks.tsv`: a double count found by a checker and taken out.
- `tables/member_money_both_sides.tsv`: the 533 sitting members, each side's money to each.
  What this table counts: gifts since Jan. 1, 2025 from people who name the company as their employer, from its PAC and
  from its lobbyists. A gift to a joint fundraising committee is counted whole under the member it is named for, even
  where part of it went to a party committee or another PAC, or has not been passed on. So it does not show what reached
  the member's own committees. Corrected sums: the next table.
- `tables/member_money_correction.tsv` (added Dec. 22, 2026): the 62 members whose sum changes, each side as published,
  what is taken off, what is added, and the corrected sum. `tables/member_money_correction_lines.tsv`: the 243 lines
  behind it, each with the number of the FEC filing and the line in it (a filing opens at
  `https://docquery.fec.gov/dcdev/posted/NUMBER.fec`).
- `tables/TABLE_29.tsv` and `tables/PARTS.tsv` (added Dec. 22, 2026): the check that found the error. The 29 members
  whose employees' gifts stood $20,000 or more above a later count of the same filings, which takes a joint gift only at
  the share a member's own committees list: the reason for each gap, and the 149 parts it is made of, each with its
  filing and line.
- `tables/sources_final.tsv`: the people and groups the article relies on, and what the record shows of their funders.
- `tables/state_ca_search.tsv`: California's own search of state gifts.
- `tables/gaps_state.tsv`: every finding of the checks and what was done with it.
- `tables/spending_numbers.tsv`: every number of the ads-beside-gifts figures, one row a number, with what it counts
  and where it comes from. `tables/spending_committees.tsv` (the seven committees: receipts by source, shares, ads),
  `tables/spending_politicians.tsv` (52 politicians: gifts from each side; ads for, against, and against their
  opponents, counted and not counted; Public First Action's TV buys), `tables/spending_issue_ads.tsv` and
  `tables/issue_ad_creatives.tsv` (those TV buys and the two videos), `tables/station_documents.tsv` (one row for
  every station invoice, order and Google entry behind them, 67 rows: the station, the label as filed, the amount,
  whether it is counted and why, and the document's address at the FCC), `tables/spending_inputs.tsv` (the typed inputs),
  `tables/flow_edges_spending.tsv` (the five flows of advertising the flow chart draws),
  `tables/spending_ads_by_committee.tsv` (the counted ads, one row a committee, race, candidate and direction: the
  rows of `ads.png`).
- `tables/committees_formal.tsv`: 146 committees that file independent expenditures and received money from a
  source of either side, each read at its own FEC reports: receipts, each source's share, whether it passes the rule.
  `tables/committee_ads_by_candidate.tsv`: their independent expenditures by candidate.
  `tables/politician_money_all.tsv`: gifts and ads for every politician those tables name.
  `tables/committee_kind_corrections.tsv`: the two committees that were candidates' own when the gifts were made.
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

The tables behind the ads were checked by a checker that did not build them, and equal to the cent a count of the
seven committees that another desk made from the FEC's raw filings; the drawings with the ads were checked against
the tables by another checker (every figure equal; bars and ribbons to scale).

The money figures run through Federal Election Commission filings received to Dec. 9, 2026, and lobbyists' own
contribution reports to June 30, 2026.

## What is still open

- Where $697,041 of gifts to members' joint fundraising committees on Anthropic's side, and $1,603 on Nvidia's, went:
  no share of it was found in the reports received to Dec. 9, 2026. Most had not been passed on by Nov. 23, 2026, or
  went to campaigns whose next report was not yet due. It is still counted for the member (added Dec. 22, 2026).
- Which member each lobbyist's gift belongs to, and whether the lobbyist was named for the company that quarter: the
  decisions of the replay of gifts to members that the study reads, not made again here.
- What the Indiana ad labelled "IN-Banks" said; whether TV time ordered with no invoice in the files ran; the TV buys
  for the other members Public First Action's July 2026 release names, which were not read
  (`tables/gaps_state.tsv` G84 to G86).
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

The figures (`flow`, `members`, `ads` and the others) are drawn by `scripts/as_run/build_figures.py` from
`tables/flow_edges.tsv`, `tables/flow_edges_spending.tsv`, `tables/member_money_both_sides.tsv` and
`tables/spending_*.tsv`.

`scripts/as_run/` holds the study's other scripts as they were run, for reading. They read stores that are not in
this folder (the article's saved text, saved pages, the frozen count, the replay, the Frontier Ledger tables), and
the folders of the machine they ran on are named in them by tokens such as `<this study>`, so they do not run from
here.

## Fonts

Newsreader and Inter (`figure/fonts/`), each under the SIL Open Font License, Version 1.1; the licence texts are
`figure/fonts/newsreader-license.txt` and `figure/fonts/inter-license.txt`.
