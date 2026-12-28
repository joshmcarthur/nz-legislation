# New Zealand legislation in git

This repository holds New Zealand's Acts and regulations as git history.

- **One file is one law**, at the same path for ever.
- **One commit is one version** of that law, dated to the day that version applied.
- **A diff is a change in the law.**

> [!IMPORTANT]
> This is an unofficial copy, made by a program. It is not legal advice. The official versions are at [legislation.govt.nz](https://www.legislation.govt.nz/), and every file links to its own. Read [What you cannot rely on](#what-you-cannot-rely-on) before you use the history.

**Go to:** [Find a law](#find-a-law) · [Read a law](#read-a-law) · [See what changed](#see-what-changed) · [Read a commit](#read-a-commit) · [Search](#search-recipes) · [The law on a date](#the-law-on-a-date) · [On your computer](#on-your-computer) · [Limits](#what-you-cannot-rely-on)

## Find a law

| You know | Do this |
| --- | --- |
| Part of the title | Press <kbd>t</kbd> on this page and type it, for example `citizenship`. File names hold the title. |
| The title | Open the [guide]({{url}}/blob/guide/README.md) and choose the first letter. |
| The year and number | The path is `act/public/1977/61-citizenship-act-1977.md` for the Citizenship Act 1977 (1977 No 61). |
| The agency | Open the [guide]({{url}}/blob/guide/README.md#by-agency) and choose the agency. |
| Some words in the text | Use GitHub's search box: for example `"civil union"`. It searches the text on `main` only. |
| The official web address | It has the same parts. `legislation.govt.nz/act/public/1977/61/` is `act/public/1977/61-….md` here. |

The folders are:

| Folder | Holds |
| --- | --- |
| `act/public` | Public Acts |
| `act/private`, `act/local` | Acts for one person, body or place |
| `act/imperial`, `act/provincial` | Older Acts of the United Kingdom and of the provinces |
| `secondary-legislation/pco-drafted` | Regulations, orders and rules that the Parliamentary Counsel Office (PCO) drafted |

A law that has ended is not in these folders, because `main` is the law in force. Its page in the [guide]({{url}}/blob/guide/README.md) links to its last text.

## Read a law

Each file starts with a small table of facts that do not change, and then a line of links:

| Link | Opens |
| --- | --- |
| **All versions** | A page with every version, what changed it, and links to compare versions |
| **History** | GitHub's list of the commits that changed this file |
| **Blame** | The version that last changed each line |
| **Official version** | The same version at legislation.govt.nz |

In the text:

- **Headings** are Parts, schedules and sections. For a list of them, choose the outline button at the top right of the file.
- **Links** in the text go to the section that the law refers to. If the other law is not in this repository, or has ended, there is no link or the link does not open.
- **Images**, such as maps, forms and formulas, are in a folder beside the file, with the same name. A commit shows when the law adds or removes one.
- **`[Repealed]`** marks a provision that was taken out. The law keeps its number.
- **Amendment history**, below a section, opens a list of each change to that section: what was done, when, and by which law.
- **Anchors:** each section has a permanent id from the official source. Add it to the address to link to one section: `…/61-citizenship-act-1977.md#DLM443820`.

## See what changed

### In one version

1. Open the law and choose **All versions**.
2. Find the version by its date, and choose **changes**.

Red text was removed and green text was added. One paragraph is one line, so a change to one word shows the whole paragraph, with the word marked. To see it as formatted text, choose the **rich diff** button above the file.

### Between any two versions

The **All versions** page has a **compare** link from each version to the latest one.

To choose both ends yourself, take the commit ids out of two **compare** links and put them in this address, older first:

```
{{url}}/compare/OLDER..NEWER
```

Use the ids from the **compare** links and not from **changes**. The first kind belongs to a short history that holds only this one law. The second kind belongs to `main`, so a comparison would show every law that changed between the two dates.

### Who changed this line, and why

1. Open the law and choose **Blame**.
2. Find the line. The entry on its left is the version that last changed it.
3. Open that commit and read `Amended-By`. That is the law that made the change.
4. To go further back, use the "blame prior to change" button beside the entry.

### What one law changed

Open the amending law's **All versions** page and go to **What this law changed**. Or [search](#search-recipes) for it.

## Read a commit

```
Citizenship Act 1977: as at 6 June 2026

Work: act/public/1977/61
Title: Citizenship Act 1977
Number: 1977 No 61
Assent: 1977-12-01
Xml-Id: DLM443683
First-Valid: 2007-09-18
Version-Date: 2026-06-06
Version-Id: act_public_1977_61_en_2026-06-06
Amended-By: act/public/2026/26 Regulatory Systems (Internal Affairs) Amendment Act 2026
Changes: amended 55, inserted 1
Official-Url: https://www.legislation.govt.nz/act/public/1977/61/en/2026-06-06/
Source-Commit: …
Code-Commit: …
```

### The first line

| It says | It means |
| --- | --- |
| `enacted` or `made` | The first text of this law |
| `as at` | A version with changes in it |
| `repealed`, `revoked` or `expired` | The law ended. This commit deletes the file. |
| `(version B)` | A second version for the same date |

### The trailers

The lines at the end are git trailers: a name, a colon and a value. Programs can read them, and you can search for them.

| Trailer | Meaning | Where it comes from |
| --- | --- | --- |
| `Work` | The law, without a date. It is also the start of the file path. | The source's work id |
| `Title` | The title in this version. A title can change. | `<title>` |
| `Number` | The official number: `1977 No 61`, `SR 2004/12`, `LI 2015/3` or `SL 2024/9` | `act.no`, `sr.no`, `series`, `year` |
| `Assent` | The day an Act got the Royal assent | `date.assent` |
| `Made` | The day a regulation was made | `date.signed` |
| `Gazetted` | The day a regulation was notified in the *Gazette* | `date.gazetted` |
| `Xml-Id` | The source's permanent id for this law | `id` |
| `First-Valid` | A date the source gives to the document. For older law it is the date of a data conversion in 2007. | `date.first.valid` |
| `Instructing-Office` | The office that asked for the law, if the source says so | `instructing.office` |
| `Version-Date` | **The true date of this version.** Use this one for law from before 1970. | The version id |
| `Version-Id` | The source's id for this version | The version id |
| `Ended` | The day the law ended | `date.terminated` |
| `Amended-By` | A law that made changes in this version. There is one line for each. | The amendment notes |
| `Changes` | How many amendment notes are new, by kind | The amendment notes |
| `Official-Url` | This version at legislation.govt.nz | The version id |
| `Source-Commit` | The commit on the `xml` branch that holds the original | This repository |
| `Code-Commit` | The commit on the `code` branch that made this page | This repository |

If the source gives no value, the trailer is not there.

### Dates and names on a commit

- **Author date:** the version's date. Law from before 1970 has 1 January 1970, because git cannot hold an earlier date.
- **Committer date:** the same, except for a version that was added late. Then it is not earlier than the commit before it.
- **Author:** always the program. The people who made the law are in `Amended-By` and in the text.

## Search recipes

Put these in GitHub's search box on this repository, and then choose **Commits**.

| To find | Search for |
| --- | --- |
| Everything that one Act changed | `"Amended-By: act/public/2020/40"` |
| All versions of one law | `"Work: act/public/1977/61"` |
| Law that was repealed | `"Ended: 2025"` |
| New Acts | `"enacted" "2026 No"` |
| Changes in a period | `author-date:2020-03-01..2020-06-30` |
| Provisions that were repealed in 2020 | `"Changes" "repealed" author-date:2020-01-01..2020-12-31` |

GitHub's search ignores some punctuation and may not show every result. For a complete answer, use [git on your computer](#on-your-computer) or the monthly lists in the [guide]({{url}}/blob/guide/README.md#by-date-of-change).

## The law on a date

**At the end of a year:** choose the branch menu, then **Tags**, then `in-force/2015-12-31`. All files are then as they were on that day. The first of these is 2007.

**On any date:** use git on your computer:

```bash
git switch --detach "$(git rev-list -1 --before='2015-06-30 23:59 +1200' origin/main)"
```

**As enacted:** choose the tag of the Act, such as `enacted/act/public/1977/61`.

## Tags and branches

| Name | Holds |
| --- | --- |
| `main` | The law, as Markdown. You are here. |
| `guide` | Version pages, indexes and monthly lists. A program makes them again after each update. |
| `xml` | The original XML, one commit for each version, in the order it was downloaded |
| `code` | The program that makes all of this |
| `enacted/…` (tags) | The commit where each Act first appears |
| `in-force/…-12-31` (tags) | All the law at the end of a year |
| `refs/works/…` | A short history for each law. The **compare** links use it. A normal clone does not download it. |

## On your computer

Get the law, without the XML and the other branches:

```bash
git clone --single-branch --branch main {{url}}.git
```

Do this one time in the new folder. After it, diffs show the section that changed:

```bash
git config diff.legislation.xfuncname '^#{2,6} .*$'
```

These examples use the Citizenship Act. Set the file first:

```bash
F=act/public/1977/61-citizenship-act-1977.md
```

| To see | Command |
| --- | --- |
| All versions | `git log --oneline -- $F` |
| What changed, word by word | `git log -p --word-diff -- $F` |
| **The history of one section** | `git log -L '/^#### 3 /,/^#### 4 /':$F` |
| When a phrase came in or went out | `git log -S'civil union' --oneline -- $F` |
| When any law started or stopped using a phrase | `git log -S'civil union' --oneline` |
| Who changed each line | `git blame --date=short $F` |
| The text on a date | `git show "$(git rev-list -1 --before='2015-06-30 23:59 +1200' HEAD):$F"` |
| The changes between two dates | `git diff "$(git rev-list -1 --before=2015-01-01 HEAD)" "$(git rev-list -1 --before=2020-01-01 HEAD)" -- $F` |
| Everything that one Act changed | `git log --oneline --grep='^Amended-By: act/public/2020/40 '` |
| Which laws changed the most | `git log --format='%(trailers:key=Work,valueonly)' \| grep . \| sort \| uniq -c \| sort -rn \| head` |
| One trailer, for a program | `git log --format='%(trailers:key=Version-Date,valueonly)' -- $F` |

### Add your own data

Git notes attach data to a commit and do not change it. They suit summaries, tags or links to Bills:

```bash
git notes --ref=summaries add -m 'Text about this version' COMMIT
git log --notes=summaries -- $F
```

### Get the original XML

Each commit names its original in `Source-Commit`:

```bash
git fetch origin xml
git show SOURCE_COMMIT:act/public/1977/61.xml
```

## What you cannot rely on

- **There is a gap before 3 September 2007.** For most older laws the source has the first text, and then nothing until that date. All the changes between the two show as one commit. For a law that was amended in that time, a view "as at 1990" is wrong: it shows the first text.
- **Some ended law has no end date.** Law that ended before 3 September 2007 is removed in one commit on that date. The source does not say when it ended.
- **Dates before 1970 are not on the commits.** Use `Version-Date`.
- **"On `main`" is not always "in force".** A law that is made but has not started is here too. So is a law that the source says has ended, if it gives no end date after 2007. Look at the status on the law's page in the guide.
- **`Amended-By` comes from the notes in the text.** It is only as complete as they are. PCO's own editorial changes are counted in `Changes` but have no `Amended-By`.
- **A version can come late.** Then its commit is on top, with its true author date, and it does not change the file. Its text is on the law's page in the guide.
- **The words are the source's, but the layout is not.** Every word is kept, but wide tables are simpler. Use the official version for these.
- **Images are small copies, and some are cut off at the edge.** Many formulas and forms are images. They are the JPEGs from the official web pages, so a formula can miss its last part. Check the official PDF before you use one. You cannot search the words in an image, and a missing image shows as `[Image: …]`.
- **There is one copy of each image name in a law.** If the source changed a picture but kept its name, older versions show the copy that this repository has.
- **GitHub does not show everything.** It may show a very large law, such as the Income Tax Act 2007, as plain text, and it cuts very large diffs. Git on your computer has no such limit.

### What is not here

- Bills and amendment papers
- Secondary legislation that agencies write and publish themselves
- Documents that a law refers to but does not contain

## Updates

A program looks for new versions on a schedule. It adds commits and does not change old ones.

## Copyright and source

There is no copyright in New Zealand legislation: see section 27 of the Copyright Act 1994. This does not cover other works that a law includes by reference.

The source is the [New Zealand Legislation](https://www.legislation.govt.nz/) website and its [developer API](https://www.legislation.govt.nz/learn-more/legislation-data/developer-api/), from the Parliamentary Counsel Office. That office did not make this repository and does not endorse it.

## Report a mistake

First compare the text with the **Official version** link.

- **The official text has the same mistake:** tell the Parliamentary Counsel Office.
- **Only this copy has it:** [open an issue]({{url}}/issues) with the file, the section and the `Version-Id`.

Do not send a pull request to `main`, `guide` or `xml`, because a program writes them. Changes to the program go to the `code` branch.

The idea comes from Brenda Wallace's [legislation](https://github.com/br3nda/legislation) repository.
