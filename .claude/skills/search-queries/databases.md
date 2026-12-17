# Database syntax and export reference

What the queries rely on, per database, with where each fact comes from. Read this before writing or revising a query. Each fact carries a tag:

- **[read]** an official help page, read in full.
- **[summary]** an official help page, known only from a search-engine summary (the page refused direct fetching).
- **[secondary]** a university library guide, not the vendor.
- **[unverified]** not found in any source. Tell the user to check it in the database before relying on it.

When the user confirms or corrects a fact in the database itself (a query parses, a filter exists, an export limit is shown), update the fact here: tag `[user-checked YYYY-MM-DD]` and what they saw. When sources disagree, the stricter value is used and the disagreement is noted.

Facts checked 2026-12-13 unless the tag says otherwise. Vendor help pages move; if a fact seems wrong, say so rather than trusting this file over what the database shows.

## Scopus

Sources:
- [S] Scopus search tips (Search API guide, same syntax as Advanced search): https://schema.elsevier.com/dtds/document/bkapi/search/SCOPUSSearchTips.htm
- [H] Advanced search help: https://www.elsevier.support/scopus/answer/how-can-i-best-use-the-advanced-search
- [D] Search results: https://www.elsevier.support/scopus/answer/how-do-i-work-with-document-search-results
- [X] Export: https://www.elsevier.support/scopus/answer/how-do-i-export-documents-from-scopus
- [F] Export fields: https://www.elsevier.support/scopus/answer/what-fields-are-used-when-exporting-documents-from-scopus

Fields
- `TITLE-ABS-KEY(...)` searches title, abstract and keywords [read: S, H]. Whether "keywords" includes index terms as well as author keywords is not stated [unverified]. `KEY(...)` = author keywords + index terms + trade and chemical names; `AUTHKEY`, `INDEXTERMS` exist separately [read: S].

Operators
- `OR`, `AND`, `AND NOT`. Words with no operator between them are joined with AND [read: S].
- Precedence: OR, then `W/n` and `PRE/n`, then AND, then AND NOT [read: H]. [S] omits proximity from its list. Use parentheses rather than relying on precedence. Put `AND NOT` last [read: S].
- Proximity: `W/n` (either order), `PRE/n` (first term first), e.g. `(water OR vinegar) W/5 (oil OR yogurt)`. OR may appear inside a proximity argument; AND or AND NOT may not: `cat PRE/10 (dog AND mouse)` is invalid [read: S]. Proximity with quoted phrases [unverified].

Truncation and phrases
- `*` = zero or more characters, anywhere in a word (`behav*`, `*tocopherol`); `?` = exactly one character. One wildcard per term. Wildcards must be attached to a word [read: S, H].
- Minimum characters before `*` [unverified].
- `"loose phrase"`: words adjacent, punctuation ignored, plurals included; wildcards work inside (`"criminal* insan*"`) [read: S].
- `{exact phrase}`: exact characters incl. punctuation; wildcards are literal inside braces [read: S, H].
- Unquoted words: Scopus "finds variant spellings and matches ... American/British English variant spellings" [read: S], but whether plurals and stems of unquoted words match automatically is not stated [unverified]. Use truncation where a variant matters.
- Use straight quotes; curly quotes may cause a parsing error [read: H].

Limits in the query
- Years: `PUBYEAR > 2009`, `PUBYEAR < 2027`, `PUBYEAR = 2015` (also `AFT`, `BEF`, `IS`) [read: S, H].
- Document type: `DOCTYPE(ar)` article, `cp` conference paper, `re` review, `ch` book chapter, `bk` book, `ed` editorial, `le` letter, `no` note, `sh` short survey, `cr` conference review, `er` erratum, `dp` data paper, `rp` report, `tb` retracted, `ab` abstract report, `bz` business article, `pr` press release [read: H; S's older list also has `ip` article in press].
- Source type: `SRCTYPE(j)` journal, `p` conference proceeding, `k` book series, `b` book [read: S, H]. How a conference paper in a book series is typed (DOCTYPE `cp` with SRCTYPE `k`?) [unverified].
- Language: `LANGUAGE(french)` is the documented form [read: S, H]; `LANGUAGE(english)` by the same syntax.
- Nested limits such as `TITLE-ABS-KEY(x) AND ((PUBYEAR > 2009 AND DOCTYPE(ar)) OR DOCTYPE(re))`: the grammar allows nested parentheses [read: H, S]; this exact form is not shown [unverified].
- Filters chosen in the results page (Limit to / Exclude): keep their number to 15 or fewer, 10 for very large complex queries, or search and export may fail [read: D]. Prefer limits written in the query, which are visible and repeatable.
- No documented limit on query length or number of terms [unverified]. [H] suggests building long queries line by line.
- DOI field for an example-paper check: `DOI(10.1000/xyz)` [unverified].
- Default limits (English; articles, conference papers and reviews), from the facts above: `AND LANGUAGE(english) AND (DOCTYPE(ar) OR DOCTYPE(cp) OR DOCTYPE(re))`. A start year: `AND PUBYEAR > <year before the start year>`.

Export
- Results page: select all, Export, sign in, choose BibTeX, tick Citation information, Bibliographical information, Abstract & keywords (Abstract, Author keywords, Indexed keywords), Export [read: X, F].
- BibTeX has no funding details or "other information" (conference info, references) [read: X, F].
- Up to 20,000 records per export for formats other than Mendeley and SciVal [read: X]. Save as `bib/scopus.bib`. Larger result sets: split by year ranges in the query (e.g. add `AND PUBYEAR < 2018`, then `AND PUBYEAR > 2017`) and save `bib/scopus_1.bib`, `bib/scopus_2.bib`.

## Web of Science Core Collection

Sources (all help pages refuse direct fetching; facts come from search summaries of them and from library guides):
- [O] Search operators: https://webofscience.help.clarivate.com/Content/search-operators.html
- [R] Search rules: https://webofscience.help.clarivate.com/en-us/Content/search-rules.htm
- [T] Field tags: https://webofscience.help.clarivate.com/Content/wos-core-collection/woscc-search-field-tags.htm
- [E] Advanced search examples: https://webofscience.help.clarivate.com/en-us/Content/search-advanced-egs.html
- [N] Release note raising the export limit: https://clarivate.com/?p=236407
- [L] Library guides: https://library-guides.ucl.ac.uk/web-of-science/exporting , https://libanswers.st-andrews.ac.uk/faq/258992 , https://library.bath.ac.uk/web-of-science-all-databases/keyword

Fields
- Advanced search: `TS=(...)` Topic = title, abstract, author keywords, Keywords Plus [secondary: L]. Keywords Plus are terms derived from a record's cited references, so TS can match words that are not in the title or abstract [secondary: L]. Abstracts are indexed from 1991 on [secondary: L].
- Each term needs its own field tag; tagged parts are joined with operators [summary: E].
- Quotation marks for phrases apply only in Topic and Title searches [secondary: L].

Operators
- Precedence: NEAR/x, SAME, NOT, AND, OR. Parentheses override [summary: O]. So `a OR b AND c` means `a OR (b AND c)`: always bracket OR groups.
- `NEAR/x`: within x words, either order; `NEAR` alone = `NEAR/15` [summary: O]. Not supported in All Fields; works in Topic [summary: O]. Restrictions on NEAR with quoted phrases or with AND inside its arguments [unverified]; keep NEAR arguments to single terms or OR groups.

Truncation and phrases
- `*` any number of characters, `?` one character, `$` zero or one character [summary: R; `$` secondary].
- Left truncation allowed in Topic and Title [summary: R]. Older help: at least 3 characters before a right-hand wildcard and 3 after a left-hand one [summary: older help page].
- Lemmatization: unquoted terms also match inflected forms and British/American spellings; quotation marks turn this off [summary: R]. Left-hand truncation also changes it (`*valves` finds bivalves, not bivalve) [summary: R].
- Wildcards inside quoted phrases [unverified].

Limits in the query
- Years: `PY=(2010-2026)` [summary: E]. Help advises year ranges of five years or fewer in PY searches [summary: E]; whether wider ranges fail or are only slower [unverified]. If a wide range errors, set the years with the publication-date control on the search form instead and say so in `queries.md`.
- Document type: `DT=(...)` is a valid tag, e.g. `DT=Book` [summary: E, T]. Document type names include `Article`, `Review`, `Proceedings Paper`, `Book Chapter`, `Editorial Material`, `Early Access` [unverified as exact tag values: check the Document Types filter on the results page].
- Records can carry two types (e.g. Article and Proceedings Paper), and a DT search on either type finds them [summary: E]. So listing types to keep never loses a record with one wanted type.
- Language: `LA=(English)` [unverified: no source lists LA among advanced-search tags]. If not accepted, use the Languages filter on the results page.
- Nested limits such as `TS=(x) AND ((PY=(2010-2026) AND DT=(Article)) OR DT=(Review))` [unverified].
- Limits on query length, number of terms or wildcards [unverified].
- DOI field for an example-paper check: `DO=(10.1000/xyz)` [unverified].
- Default limits (English; articles, conference papers and reviews): `AND LA=(English) AND DT=(Article OR "Proceedings Paper" OR Review)` [unverified, as LA and the DT values above]. If rejected, set Languages and Document Types with the results-page filters instead. A start year: `AND PY=(<start year>-<this year>)`.

Export
- Results page: Export, BibTeX, records from 1 to N, Record Content: Full Record, Export [secondary: L].
- BibTeX export is available only to Core Collection (and Data Citation Index) subscribers [secondary: L].
- Up to 1,000 records per export (raised from 500) [summary: N; secondary: L]. Save as `bib/wos.bib`. Larger sets: export records 1 to 1000, 1001 to 2000, ..., as `bib/wos_1.bib`, `bib/wos_2.bib`.
- Whether Full Record BibTeX includes the abstract and keywords [secondary: L says yes; check the first file].

## IEEE Xplore

Sources (ieeexplore.ieee.org help refuses direct fetching):
- [C] Command search help: https://ieeexplore.ieee.org/Xplorehelp/searching-ieee-xplore/command-search
- [G] Search engine help: https://ieeexplore.ieee.org/Xplorehelp/searching-ieee-xplore/search-engine
- [P] Search tips: https://ieeexplore.ieee.org/Xplorehelp/searching-ieee-xplore/search-tips
- [A] API field list (supporting only): https://developer.ieee.org/docs/read/Metadata_API_responses
- [U] Library tip sheet (PDF): https://ieeexplore-custom.ieee.org/Xplorehelp/downloads/user-guides/IEEE_Xplore_Searching_and_Saving_Searches.pdf (served as a library "Tip Sheet", not an IEEE guide, so treated as secondary)
- [L] Library guides: https://libguides.ru.nl/IEEEXploreEN/exporting , https://library.lsbu.ac.uk/ieeexplore/exporting

Fields (Command Search, under Advanced Search)
- Syntax: field name in double quotes, colon, value: `"Document Title":rfid` [summary: C].
- `"Index Terms"` = Author Keywords + IEEE Terms + MeSH Terms [summary: C; A lists Author Keywords and IEEE Terms].
- `"Abstract"` is a field [secondary: U]. Exact label of each field: pick from the Command Search field list [unverified for exact spelling]. Use `"Document Title"`, `"Abstract"`, `"Index Terms"`; never `"All Metadata"` or full text.
- A field can't be applied to a bracketed OR group: the field name goes before every term or phrase [summary: C, checked 2026-12-17]. So write a block as `("Document Title":a OR "Abstract":a OR "Index Terms":a OR "Document Title":b ...)`. Each truncated term then uses one wildcard per field, so write a term's forms out (singular and plural) once the wildcard limit below is reached.

Operators
- `AND`, `OR`, `NOT`. In Command Search OR is applied first, then AND; parentheses change this [summary: C].
- Proximity: `NEAR/n` (any order), `ONEAR/n` (ordered) [summary: C; secondary: U].

Truncation and phrases
- `*` wildcard (also `$` per [U]); at least 3 characters before it; works at the start, middle or end of a word, inside quotes and with proximity [summary: G, P; secondary: U].
- Maximum wildcards per search: 10 [summary: P] or 8 [secondary: U]. Use 8.
- Maximum 25 search terms per clause (the text between AND, OR, NOT); each word of a phrase counts [summary: P; secondary: U].
- Unquoted terms also match plurals, verb forms and British/American spellings; quotation marks turn this off [secondary: U].

Limits
- Years: set the publication-year range in the results-page filter (or Advanced Search) [secondary: U]. A year field in the command string [unverified].
- Content type (Conferences, Journals, Magazines, Early Access, Books, Standards, Courses) is a results-page filter [A lists these values; filter location secondary]. In the query string [unverified].
- Language: no filter known [unverified]; leave it to screening.
- DOI field for an example-paper check: `"DOI":10.1000/xyz` [unverified].
- A limit for only some document types (e.g. a start year for primary studies only) can't be set with filters: use two searches (one per type group, each with its filters) and export each, or leave the limit to screening.
- Default limits (English; articles, conference papers and reviews): results-page filters Content Type: Journals, Conferences, and a publication-year range for a start year. Language is left to screening.

Export
- Results page: select all on the page (or all results), Export, Citations, Format: BibTeX, Include: Citation & Abstract, Export [secondary: L]. Maximum records per export [unverified]; if the dialog caps it, export in batches. Save as `bib/ieee.bib`; with one query per search, `bib/ieee_a.bib`, `bib/ieee_b.bib`, ...; batches add `_1`, `_2`.
- Results per page: up to 100 [summary: IEEE search-preferences help].
