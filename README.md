# New Zealand legislation in git

New Zealand's Acts and regulations, kept as git history. Each law is one file whose path never changes, and each version of it is a commit dated to the day that version applied. An ordinary diff therefore shows you how the law changed.

> [!IMPORTANT]
> This is an unofficial copy made by a program, and it isn't legal advice. The official versions are at [legislation.govt.nz](https://www.legislation.govt.nz/), and every file links to its own. Before you use the history, read [what you can't rely on](#what-you-cant-rely-on).

Jump to: [Examples](#examples) · [Find a law](#find-a-law) · [Read a law](#read-a-law) · [See what changed](#see-what-changed) · [Read a commit](#read-a-commit) · [Search](#search-recipes) · [The law on a date](#the-law-on-a-date) · [On your computer](#on-your-computer) · [Limits](#what-you-cant-rely-on)

## Examples

Some of the odder things in here. "History" opens the list of a law's versions, with a link to what changed in each one.

- Selling smoked tobacco to [anyone born on or after 1 January 2009](https://github.com/joshmcarthur/nz-legislation/blob/enacted/act/public/2022/79/act/public/2022/79-smokefree-environments-and-regulated-products-smoked-tobacco-amendment-act-2022.md#LMS708232) was going to be an offence from 2027. Parliament passed that in December 2022 and [repealed it](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/2024/6-smokefree-environments-and-regulated-products-amendment-act-2024.md) in March 2024, so the ban never made it into the main smokefree Act. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/2022/79-smokefree-environments-and-regulated-products-smoked-tobacco-amendment-act-2022.md)
- "Three strikes" sentencing arrived in June 2010, was [repealed](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/2022/40-three-strikes-legislation-repeal-act-2022.md) in August 2022 and [came back](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/2024/54-sentencing-reinstating-three-strikes-amendment-act-2024.md) in June 2025. The old sections, 86A to 86I, are still there as empty headings, and the new ones [start at 86J](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/2002/9-sentencing-act-2002.md#LMS1448073). [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/2002/9-sentencing-act-2002.md)
- The [Natural and Built Environment Act 2023](https://github.com/joshmcarthur/nz-legislation/blob/enacted/act/public/2023/46/act/public/2023/46-natural-and-built-environment-act-2023.md) changed more than 160 other laws the day after it became law. Four months later it was repealed. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/2023/46-natural-and-built-environment-act-2023.md)
- The [Canterbury Earthquake Commemoration Day Act 2011](https://github.com/joshmcarthur/nz-legislation/blob/enacted/act/public/2011/1/act/public/2011/1-canterbury-earthquake-commemoration-day-act-2011.md) was in force for four days, which was long enough to give parts of Canterbury a public holiday. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/2011/1-canterbury-earthquake-commemoration-day-act-2011.md)
- Until September 2007, [pretending to use witchcraft](https://github.com/joshmcarthur/nz-legislation/blob/enacted/act/public/1966/38/act/public/1966/38-niue-act-1966.md#DLM375944) on Niue could get you six months in prison, and so could telling fortunes. The rule came from the Cook Islands Act 1915. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/1966/38-niue-act-1966.md)
- It's an offence to deliberately shoot [someone else's homing pigeon](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/1953/31-wildlife-act-1953.md#DLM278121), but you can't be fined under that section unless the owner is registered with the New Zealand Homing Pigeon Federation. The rule goes back to 1921–22, and in 2018 it got [an infringement offence](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/1953/31-wildlife-act-1953.md#LMS149782) to go with it. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/1953/31-wildlife-act-1953.md)
- One section of [Magna Carta](https://github.com/joshmcarthur/nz-legislation/blob/main/act/imperial/1297/29-magna-carta-1297.md) is still New Zealand law ([history](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/imperial/1297/29-magna-carta-1297.md)). The oldest law on `main` is a sentence [from 1275](https://github.com/joshmcarthur/nz-legislation/blob/main/act/imperial/1275/1-statutes-of-westminster-the-first-1275.md) about keeping the peace. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/imperial/1275/1-statutes-of-westminster-the-first-1275.md)
- The Whanganui River has been [a legal person](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/2017/7-te-awa-tupua-whanganui-river-claims-settlement-act-2017.md#DLM6831461) since March 2017. [History](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/2017/7-te-awa-tupua-whanganui-river-claims-settlement-act-2017.md)
- Swapping pounds for dollars meant changing more than 250 other laws, two of them from 1858. They're all listed in the [history](https://github.com/joshmcarthur/nz-legislation/blob/guide/act/public/1964/27-decimal-currency-act-1964.md) of the [Decimal Currency Act 1964](https://github.com/joshmcarthur/nz-legislation/blob/main/act/public/1964/27-decimal-currency-act-1964.md).

## Find a law

| You know | Do this |
| --- | --- |
| Part of the title | Press <kbd>t</kbd> on this page and type it (`citizenship`, say). File names include the title. |
| The title | Open the [guide](https://github.com/joshmcarthur/nz-legislation/blob/guide/README.md) and pick its first letter. |
| The year and number | The path is `act/public/1977/61-citizenship-act-1977.md` for the Citizenship Act 1977 (1977 No 61). |
| The agency | Open the [guide](https://github.com/joshmcarthur/nz-legislation/blob/guide/README.md#by-agency) and pick the agency. |
| Some words in the text | Type them into GitHub's search box, with quotes around a phrase: `"civil union"`. This only searches the text on `main`. |
| The official web address | The parts match, so `legislation.govt.nz/act/public/1977/61/` is `act/public/1977/61-….md` here. |

The law is filed in these folders:

| Folder | Holds |
| --- | --- |
| `act/public` | Public Acts |
| `act/private`, `act/local` | Acts for one person, body or place |
| `act/imperial`, `act/provincial` | Older Acts of the United Kingdom and of the provinces |
| `secondary-legislation/pco-drafted` | Regulations, orders and rules that the Parliamentary Counsel Office (PCO) drafted |

`main` is meant to be the law in force, so a law that has ended is no longer in these folders. You can still read its last text from its page in the [guide](https://github.com/joshmcarthur/nz-legislation/blob/guide/README.md).

## Read a law

A small table at the top of each file gives the facts that don't change, such as its number. Below the title is a line of links:

| Link | Opens |
| --- | --- |
| All versions | A page with every version, what changed it, and links to compare versions |
| History | GitHub's list of the commits that changed this file |
| Blame | The version that last changed each line |
| Official version | The same version at legislation.govt.nz |

Headings mark the Parts, schedules and sections. The outline button at the top right of the file lists them all.

Links in the text go to the section the law refers to. If that law has ended, the link opens its page in the guide, which has the last text. A law that isn't in this repository gets no link, and a link can stop working if the law it goes to ends later.

Maps, forms, formulas and other images are in a folder beside the file, named after it. When a law adds or drops an image, the commit shows that too.

A provision that was taken out is marked `[Repealed]` and keeps its number. Under many sections you can open "Amendment history", which lists what was done to that section, when, and by which law.

Every section has a permanent id from the official source. Add it to the address to link straight to that section: `…/61-citizenship-act-1977.md#DLM443820`.

## See what changed

### In one version

1. Open the law and choose **All versions**.
2. Find the version by its date and choose **changes**.

Removed text is red and added text is green. Each paragraph is a single line in the file, so changing one word shows the whole paragraph with that word marked. The **rich diff** button above the file shows the same change as formatted text.

### Between any two versions

The **All versions** page has a **compare** link from each version to the latest one.

To pick both ends yourself, copy the commit ids out of two **compare** links and put them in this address, older first:

```
https://github.com/joshmcarthur/nz-legislation/compare/OLDER..NEWER
```

The ids have to come from **compare** links, which point into a short history that holds only this one law. Ids from **changes** links belong to `main`, and comparing those shows every law that changed between the two dates.

### Who changed a line

1. Open the law and choose **Blame**.
2. Find the line. The entry to its left is the version that last changed it.
3. Open that commit and look for `Amended-By`, which names the law (or laws) behind that version.
4. To go further back, use the "blame prior to change" button beside the entry.

### What one law changed

The amending law's **All versions** page has a section called **What this law changed**. You can also [search](#search-recipes) for it.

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
| `repealed`, `revoked` or `expired` | The law ended, and this commit deletes the file |
| `(version B)` | A second version for the same date |

### The trailers

The `Name: value` lines at the end are git trailers. You can search for them, and git can pull them out for a program to use.

| Trailer | Meaning | Where it comes from |
| --- | --- | --- |
| `Work` | The law, without a date. The file path starts with it. | The source's work id |
| `Title` | The title in this version (titles sometimes change) | `<title>` |
| `Number` | The official number: `1977 No 61`, `SR 2004/12`, `LI 2015/3` or `SL 2024/9` | `act.no`, `sr.no`, `series`, `year` |
| `Assent` | The day an Act got the Royal assent | `date.assent` |
| `Made` | The day a regulation was made | `date.signed` |
| `Gazetted` | The day a regulation was notified in the *Gazette* | `date.gazetted` |
| `Xml-Id` | The source's permanent id for this law | `id` |
| `First-Valid` | A date the source gives the document. For older law it's when the data was converted in 2007. | `date.first.valid` |
| `Instructing-Office` | The office that asked for the law, if the source says so | `instructing.office` |
| `Version-Date` | The true date of this version, which is the one to use for law from before 1970 | The version id |
| `Version-Id` | The source's id for this version | The version id |
| `Ended` | The day the law ended | `date.terminated` |
| `Amended-By` | A law that made changes in this version, one line for each | The amendment notes |
| `Changes` | The number of new amendment notes of each kind | The amendment notes |
| `Official-Url` | This version at legislation.govt.nz | The version id |
| `Source-Commit` | The commit on the `xml` branch that holds the original | This repository |
| `Code-Commit` | The commit on the `code` branch that made this page | This repository |

A trailer is left out when the source has no value for it.

### Dates and names on a commit

The author date is the version's date. Git can't hold a date before 1970, so anything older is dated 1 January 1970.

The committer date is normally the same. It differs when a version was added late, because it's never allowed to be earlier than the commit before it.

The author is always the program. To see which laws made the changes, look at `Amended-By`.

## Search recipes

Type these into GitHub's search box on this repository, then choose **Commits**.

| To find | Search for |
| --- | --- |
| Everything that one Act changed | `"Amended-By: act/public/2020/40"` |
| All versions of one law | `"Work: act/public/1977/61"` |
| Law that was repealed | `"Ended: 2025"` |
| New Acts | `"enacted" "2026 No"` |
| Changes in a period | `author-date:2020-03-01..2020-06-30` |
| Provisions that were repealed in 2020 | `"Changes" "repealed" author-date:2020-01-01..2020-12-31` |

GitHub's search ignores some punctuation and may miss results. If you need a complete answer, use [git on your computer](#on-your-computer) or the monthly lists in the [guide](https://github.com/joshmcarthur/nz-legislation/blob/guide/README.md#by-date-of-change).

## The law on a date

For the end of a year, open the branch menu, choose **Tags**, and pick one such as `in-force/2015-12-31`. Every file is then as it was on that day. These tags start at 2007.

For any other date you'll need git on your computer:

```bash
git switch --detach "$(git rev-list -1 --before='2015-06-30 23:59 +1200' origin/main)"
```

To read an Act as it was enacted, choose its own tag, such as `enacted/act/public/1977/61`.

## Tags and branches

| Name | Holds |
| --- | --- |
| `main` | The law as Markdown (you are here) |
| `guide` | Version pages, indexes and monthly lists, regenerated after each update |
| `xml` | The original XML, one commit for each version, in the order it was downloaded |
| `code` | The program that makes all of this |
| `enacted/…` (tags) | The commit where each Act first appears |
| `in-force/…-12-31` (tags) | All the law at the end of a year |
| `refs/works/…` | A short history for each law, used by the **compare** links. A normal clone leaves these out. |

## On your computer

This gets the law without the XML or the other branches:

```bash
git clone --single-branch --branch main https://github.com/joshmcarthur/nz-legislation.git
```

Run this once in the new folder and your diffs will name the section that changed:

```bash
git config diff.legislation.xfuncname '^#{2,6} .*$'
```

The examples below use the Citizenship Act. Set the file first:

```bash
F=act/public/1977/61-citizenship-act-1977.md
```

| To see | Command |
| --- | --- |
| All versions | `git log --oneline -- $F` |
| What changed, word by word | `git log -p --word-diff -- $F` |
| The history of one section | `git log -L '/^#### 3 /,/^#### 4 /':$F` |
| When a phrase came in or went out | `git log -S'civil union' --oneline -- $F` |
| When any law started or stopped using a phrase | `git log -S'civil union' --oneline` |
| Who changed each line | `git blame --date=short $F` |
| The text on a date | `git show "$(git rev-list -1 --before='2015-06-30 23:59 +1200' HEAD):$F"` |
| The changes between two dates | `git diff "$(git rev-list -1 --before=2015-01-01 HEAD)" "$(git rev-list -1 --before=2020-01-01 HEAD)" -- $F` |
| Everything that one Act changed | `git log --oneline --grep='^Amended-By: act/public/2020/40 '` |
| Which laws changed the most | `git log --format='%(trailers:key=Work,valueonly)' \| grep . \| sort \| uniq -c \| sort -rn \| head` |
| One trailer, for a program | `git log --format='%(trailers:key=Version-Date,valueonly)' -- $F` |

### Add your own data

Git notes let you attach something to a commit without changing it, such as a summary or a link to a Bill:

```bash
git notes --ref=summaries add -m 'Text about this version' COMMIT
git log --notes=summaries -- $F
```

### Get the original XML

`Source-Commit` tells you which commit holds the original:

```bash
git fetch origin xml
git show SOURCE_COMMIT:act/public/1977/61.xml
```

## What you can't rely on

### History before September 2007

For most older laws, the source has the text as first enacted and then nothing until 3 September 2007, so every change made in between shows up as one commit. If a law was amended during that gap, asking for it "as at 1990" gives you the first text, which is wrong.

Laws that ended before that date are all removed in a single commit, because the source doesn't say when each one ended.

Commits for law from before 1970 don't carry the real date. Use `Version-Date`.

### What counts as in force

Being on `main` doesn't always mean a law is in force. Laws that have been made but haven't started are here too, and so are a few that the source says have ended without giving an end date after 2007. The law's page in the guide has its status.

### Amendments and late versions

`Amended-By` comes from the amendment notes in the text, so it's only as complete as they are. PCO's own editorial changes are counted in `Changes` but have no `Amended-By`.

Sometimes a version turns up late. Its commit goes on top with its true author date and leaves the file alone, and you can read its text from the law's page in the guide.

### Layout and images

Every word of the source is kept, but wide tables are simplified, so check those against the official version.

Many formulas and forms are images. The ones here are the small JPEGs from the official web pages, and some are cut off at the edge, which can cost a formula its last term. Check the official PDF before you use one. The words inside an image can't be searched, and an image that's missing from the source shows as `[Image: …]`.

There's one copy of each image name per law. If the source replaced a picture but kept its name, older versions here show whichever copy this repository has.

### What GitHub leaves out

GitHub may show a very large law, such as the Income Tax Act 2007, as plain text, and it cuts off very large diffs. Git on your own computer does neither.

### What isn't here

- Bills and amendment papers
- Secondary legislation that agencies write and publish themselves
- Documents that a law refers to but does not contain

## Updates

A scheduled job checks for new versions each day and only ever adds commits, so links to old ones keep working.

## Copyright and source

New Zealand legislation has no copyright, under section 27 of the Copyright Act 1994. Other works that a law includes by reference aren't covered by that.

The source is the [New Zealand Legislation](https://www.legislation.govt.nz/) website and its [developer API](https://www.legislation.govt.nz/learn-more/legislation-data/developer-api/), from the Parliamentary Counsel Office. That office didn't make this repository and doesn't endorse it.

## Report a mistake

First compare the text with the **Official version** link. If the official text has the same mistake, tell the Parliamentary Counsel Office. If only this copy has it, [open an issue](https://github.com/joshmcarthur/nz-legislation/issues) with the file, the section and the `Version-Id`.

Please don't send pull requests to `main`, `guide` or `xml`, because a program writes them. Changes to the program go to the `code` branch.

The idea comes from Brenda Wallace's [legislation](https://github.com/br3nda/legislation) repository.
