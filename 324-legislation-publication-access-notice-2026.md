---
title: "Legislation (Publication) Access Notice 2026"
work: "secondary-legislation/pco-drafted/2026/324"
number: "SL 2026/324"
made: "2026-10-05"
gazetted: "2026-10-06"
---

<a id="LMS1685383"></a>

# Legislation (Publication) Access Notice 2026

[All versions](https://github.com/joshmcarthur/nz-legislation/blob/guide/secondary-legislation/pco-drafted/2026/324-legislation-publication-access-notice-2026.md) · [History](https://github.com/joshmcarthur/nz-legislation/commits/main/secondary-legislation/pco-drafted/2026/324-legislation-publication-access-notice-2026.md) · [Blame](https://github.com/joshmcarthur/nz-legislation/blame/main/secondary-legislation/pco-drafted/2026/324-legislation-publication-access-notice-2026.md) · [Official version](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2026/324/en/2026-10-05/) · [How to use this](https://github.com/joshmcarthur/nz-legislation#readme)

This notice is made by the Chief Parliamentary Counsel under section 152 of the [Legislation Act 2019](../../../act/public/2019/58-legislation-act-2019.md#DLM7298104).

**Notice**

<a id="LMS1685386"></a>

#### 1 Title

This notice is the Legislation (Publication) Access Notice 2026.

<a id="LMS1685387"></a>

#### 2 Commencement

This notice comes into force on 2 November 2026.

<a id="LMS1685398"></a>

#### 3 Interpretation

In this notice, unless the context otherwise requires,—

**Act** means the [Legislation Act 2019](../../../act/public/2019/58-legislation-act-2019.md#DLM7298104)

**consolidation** means a version of secondary legislation published under [section 73(1)(c)](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) of the Act

**consolidated metadata file** has the same meaning as in [regulation 16(7)](280-legislation-publication-regulations-2026.md#LMS1625835) of the regulations

**instrument ID**—

- (a) has the same meaning as in [regulation 3](280-legislation-publication-regulations-2026.md#LMS1625731) of the regulations; and
- (b) in the case of secondary legislation included in the consolidated metadata file under [clause 7](#LMS1685405), means a unique identifier allocated to the secondary legislation in accordance with [clause 5](#LMS1685400) (applied as if that clause applied to the legislation)

**regulations** means the [Legislation (Publication) Regulations 2026](280-legislation-publication-regulations-2026.md#LMS1625722).

<a id="LMS1685399"></a>

#### 4 Transitional, savings, and related provisions

The transitional, savings, and related provisions (if any) set out in [Schedule 1](#LMS1685408) have effect according to their terms.

<a id="LMS1685400"></a>

#### 5 Allocation of instrument ID

(1) This clause applies for the purposes of [regulation 15(3)](280-legislation-publication-regulations-2026.md#LMS1657049) of the regulations when an administering agency is allocating an instrument ID to an instrument of its secondary legislation.

(2) An administering agency must,—

- (a) in accordance with subclause (3), allocate an instrument ID in the format \<agency code\>\<space character\>\<year\>/\<instrument code\>:
- (b) ensure that the instrument ID is the same for each version of the secondary legislation.

  **Example**

  **Example**

  The administering agency publishes 3 versions of the ABC Notice 2027 as follows:

  - the notice as originally made:
  - a consolidation of the notice that incorporates amendments so that it shows the law as at 10 July 2030:
  - a further consolidation of the notice that incorporates amendments so that it shows the law as at 1 August 2030.

  The agency must ensure that the instrument ID remains the same for all of the versions.

(3) For the purposes of subclause (2)(a),—

- (a) the \<agency code\> must be a code assigned by the PCO for the administering agency; and
- (b) the \<year\> must be the year in which the secondary legislation was originally made; and
- (c) the \<instrument code\> must be a combination of up to 6 digits or letters that is allocated by the administering agency to ensure that the instrument ID for the secondary legislation is unique. Each digit must be from 0 to 9 and each letter must be uppercase.

**Example**

**Examples**

MBIE 2027/12, MPI 2027/F25, and IRD 2010/DEP47

<a id="LMS1685403"></a>

#### 6 Consolidated metadata file

(1) This clause applies for the purposes of [regulation 16(5)](280-legislation-publication-regulations-2026.md#LMS1625835) of the regulations.

(2) An administering agency must maintain a consolidated metadata file as follows:

- (a) the file must be in a comma-separated values (CSV) format:
- (b) the file must be encoded in Unicode Transformation Format, 8-bit (UTF-8):
- (c) the file must contain a column for each field set out in the first column of the table in [Schedule 2](#LMS1685411) (a **required field**):
- (d) the first row of the file must be a header row with the names of each required field appearing above the corresponding column:
- (e) the required fields must appear with the exact names shown in the table in [Schedule 2](#LMS1685411) (including an underscore in place of a space):
- (f) under the header row, the file must contain a row for each version of—
  - (i) the secondary legislation that the agency publishes under [section 73](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) or [75](../../../act/public/2019/58-legislation-act-2019.md#LMS260406) of the Act; and
  - (ii) the secondary legislation included in the file on behalf of another agency as referred to in [regulation 14(2)(e)](280-legislation-publication-regulations-2026.md#LMS1644268) of the regulations; and
  - (iii) the secondary legislation referred to in [clause 5(a)](280-legislation-publication-regulations-2026.md#LMS1644329) of Schedule 1 of the regulations; and
  - (iv) the secondary legislation referred to in [clause 7](#LMS1685405) that the administering agency chooses to include in the file:

  **Example**

  **Examples**

  *See* the example in [clause 5(2)(b)](#LMS1685400). The administering agency’s consolidated metadata file must contain a row for the ABC Notice 2027 as originally made and a row for each consolidation.

  The ABC Amendment Notice 2030 amends the ABC Notice 2027. The file must contain a row for the amendment notice (because the amendment notice itself is secondary legislation).

  The administering agency also publishes on its internet site the secondary legislation of another agency. *See* [regulation 14](280-legislation-publication-regulations-2026.md#LMS1644268) of the regulations. The administering agency’s consolidated metadata file must contain a row for each version of this legislation.

- (g) each row for a version of secondary legislation must contain the information for each required field in accordance with the second column of the table in [Schedule 2](#LMS1685411):
- (h) if the secondary legislation is published on an internet site in 1 or more formats other than PDF or HTML,—
  - (i) the file must contain a column for each of those other formats; and
  - (ii) in the header row, the name of a column for a format must be in the form \<format\>\_url, where the format is a series of lowercase letters; and

    **Example**

    **Example**

    The secondary legislation is published in docx format. The name of the column for this format is docx\_url

  - (iii) the required content of a column for a format is an up-to-date URL to the secondary legislation in that format.

(3) In [Schedule 2](#LMS1685411), **secondary legislation** means the version of secondary legislation in the corresponding row.

<a id="LMS1685405"></a>

#### 7 Agency may choose to include non-transitioned legislation in its consolidated metadata file

(1) For the purposes of [regulation 16](280-legislation-publication-regulations-2026.md#LMS1625835) and [clause 5(b)](280-legislation-publication-regulations-2026.md#LMS1644329) of Schedule 1 of the regulations, an administering agency may include agency-published legislation that is not transitioned in its consolidated metadata file.

(2) This clause applies to agency-published legislation administered by—

- (a) the administering agency; or
- (b) another agency on behalf of which the administering agency acts as referred to in [regulation 14(2)(e)](280-legislation-publication-regulations-2026.md#LMS1644268) of the regulations.

(3) In this clause, agency-published legislation is **not transitioned** if—

- (a) it is legislation to which [clause 15](../../../act/public/2019/58-legislation-act-2019.md#LMS43303) of Schedule 1 of the Act applies; and
- (b) either—
  - (i) it has not been published under [clause 15(3)](../../../act/public/2019/58-legislation-act-2019.md#LMS43303) of that schedule; or
  - (ii) it is otherwise not published under [section 73](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) or [75](../../../act/public/2019/58-legislation-act-2019.md#LMS260406) of the Act (as in force on and after 2 November 2026).

**Example**

**Example**

Agency A administers the ABC Notice 2015. The notice will be revoked before its publication deadline.

The existing publication requirements (that applied before 2 November 2026) continue to apply to the ABC Notice 2015. *See* [clause 1](../../../act/public/2019/58-legislation-act-2019.md#DLM7298527) of Schedule 1 of the regulations for an overview of the transitional arrangements.

The new publication requirements (including the requirement for agency A to maintain a consolidated metadata file) do not apply to the ABC Notice 2015. However, this clause allows agency A to choose to include the notice in its consolidated metadata file.

<a id="LMS1685408"></a>

## Schedule 1 Transitional, savings, or related provisions

[cl 4](#LMS1685399)

<a id="LMS1685407"></a>

## Part 1 Provisions relating to this notice as made

There are no transitional, savings, or related provisions in this notice as made.

<a id="LMS1685411"></a>

## Schedule 2 Required fields and other requirements for consolidated metadata file

[cl 6](#LMS1685403)

| **Required field** | **Requirements for including information for required field** |
| --- | --- |
| title | The required content in the title column is the Title of the secondary legislation.<br>**Example**<br>**Example**<br>ABC Notice 2027 |
| instrument\_id | The required content in the instrument\_id column is the instrument ID allocated to the secondary legislation.<br>**Example**<br>**Example**<br>MBIE 2027/12 |
| empowering\_provisions | The required content in the empowering\_provisions column is the empowering provision or provisions for the secondary legislation.<br>The content must be in the following format:<br>- (a) for an empowering provision in a section of an Act, the format is \<Title of empowering Act\>, s \<section number\>\<subsection number (if any)\>:<br>**Example**<br>**Examples**<br>ABC Act 2027, s 10<br>ABC Act 2027, s 20(1)<br>- (b) for an empowering provision in a regulation, rule, or clause of secondary legislation (other than a clause in a schedule), the format is \<Title of empowering secondary legislation\>, r \<regulation, rule, or clause number\>\<subclause number (if any)\>:<br>**Example**<br>**Examples**<br>ABC Regulations 2027, r 10<br>ABC Regulations 2027, r 20(1)<br>- (c) for an empowering provision in a schedule of an Act or secondary legislation, the format is \<Title of empowering Act or secondary legislation\>, sch \<schedule number\> cl \<clause number\>\<subclause number (if any)\>:<br>**Example**<br>**Examples**<br>ABC Act 2027, sch 1 cl 10<br>ABC Regulations 2027, sch 2 cl 20(1)<br>If the secondary legislation has more than 1 empowering provision, each empowering provision must be separated by a semicolon followed by a space character.<br>**Example**<br>**Example**<br>XYZ Act 2015, s 20(1); XYZ Act 2015, s 20(2) |
| classification | The required content in the classification column is whether the secondary legislation is principal legislation or amendment legislation, using only the words Principal or Amendment.<br>Any secondary legislation that is new principal legislation must be described as Principal even if it also contains amendments to other legislation. |
| amends | The required content in the amends column is the instrument ID for each instrument of secondary legislation amended by the secondary legislation.<br>Each reference must be separated by a semicolon and a space character.<br>**Example**<br>**Example**<br>The row is for the ABC Amendment Notice 2030.<br>The ABC Amendment Notice 2030 amends the ABC Notice 2027 (which has an instrument ID of MBIE 2027/12). It also amends the XYZ Notice 2027 (which has an instrument ID of MBIE 2027/20).<br>The content in the amends column is MBIE 2027/12; MBIE 2027/20 |
| incorporates | The incorporates column applies only to a row for a consolidation.<br>The required content in the incorporates column is the details of all of the legislation (**amending legislation**) that makes amendments that are incorporated into the consolidation.<br>However, amending legislation does not need to be included if it is agency-published legislation that does not have an instrument ID.<br>The amending legislation must be specified by reference to—<br>- (a) its instrument ID (if it is agency-published legislation that has an instrument ID); or<br>- (b) its Title (if it is an Act or secondary legislation published by the PCO).<br>Each reference must be separated by a semicolon and a space character.<br>**Example**<br>**Example**<br>The ABC Notice 2027 is amended by the ABC Amendment Notice 2030 (which has an instrument ID of MBIE 2030/28). It is also amended by the ABC Amendment Act 2030.<br>A consolidation of the ABC Notice 2027 is published. The content in the incorporates column for this version is MBIE 2030/28; ABC Amendment Act 2030 |
| date\_made | The required content in the date\_made column is the date on which the secondary legislation is originally made.<br>The date must be in the format DD/MM/YYYY.<br>**Example**<br>**Example**<br>The ABC Notice 2027 is made on 1 July 2027.<br>The content in the date\_made column is 01/07/2027<br>The content is the same regardless of whether the row is for—<br>- a version of the notice as originally made; or<br>- a version of the notice that is a consolidation. |
| date\_as\_at | The date\_as\_at column applies only to a row for a consolidation.<br>The required content in the date\_as\_at column is, for the consolidation, the stated date for the purposes of [section 73(2)](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) of the Act.<br>**Example**<br>**Guidance note**<br>Under [section 73(2)](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) of the Act, a consolidation must incorporate the amendments made to the secondary legislation so that it shows the law as at its stated date.<br>The date must be in the format DD/MM/YYYY. |
| date\_of\_publication | The required content in the date\_of\_publication column is—<br>- (a) the date on which the secondary legislation is first published under [section 73(1)(a)](../../../act/public/2019/58-legislation-act-2019.md#LMS260120) of the Act; or<br>- (b) the date of first publication under [clause 3(3)](280-legislation-publication-regulations-2026.md#LMS1625741) of Schedule 1 of the regulations.<br>The date must be in the format DD/MM/YYYY.<br>If the secondary legislation is included in the consolidated metadata file under [clause 7](#LMS1685405), paragraph (b) applies (as if [clause 3(3)](280-legislation-publication-regulations-2026.md#LMS1625741) of Schedule 1 of the regulations applied to the legislation). |
| date\_of\_commencement | The required content in the date\_of\_commencement column is the earliest of any 1 or more dates on which the secondary legislation comes into force.<br>For that purpose, the coming into force of the following must be disregarded:<br>- (a) the secondary legislation’s Title and commencement provisions:<br>- (b) any provision identifying any principal legislation amended.<br>The date must be in the format DD/MM/YYYY.<br>**Example**<br>**Example**<br>The ABC Amendment Notice 2030 states that some of its provisions come into force on 10 July 2030 and other provisions come into force on 1 August 2030.<br>The notice is made on 1 July 2030. Under [section 26(3)](../../../act/public/2019/58-legislation-act-2019.md#DLM7298273) of the Act, the Title and commencement provisions, and a provision that identifies the principal legislation being amended, come into force on its making on that date. For the purposes of this column, this is disregarded.<br>The content in the date\_of\_commencement column is 10/07/2030 |
| date\_end | The date\_end column applies to—<br>- (a) secondary legislation as originally made (unless a consolidation of the secondary legislation has been published); or<br>- (b) the most recent consolidation of the secondary legislation (if any).<br>However, the column applies only if the secondary legislation (or other legislation) states a date on which the secondary legislation will entirely cease, or has entirely ceased, to be in force.<br>The required content in the date\_end column is the stated date on which the secondary legislation will entirely cease, or has entirely ceased, to be in force.<br>The date must be in the format DD/MM/YYYY.<br>**Example**<br>**Example**<br>The ABC Notice 2027 states that the notice is revoked on 1 December 2030.<br>The content in the date\_end column is 01/12/2030 |
| date\_end\_reason | The date\_end\_reason column applies if information is included for the secondary legislation in the date\_end column.<br>The required content in the date\_end\_reason column is the reason why the secondary legislation will entirely cease, or has entirely ceased, to be in force on the date specified in the date\_end column. The content must be 1 of these words: Revoked, Expired, or Disallowed. |
| administering\_agency | The required content in the administering\_agency column is the full official name of the administering agency for the secondary legislation (for example, the name specified in [Schedule 2](../../../act/public/2020/40-public-service-act-2020.md#LMS207451) of the Public Service Act 2020). |
| official\_versions | The official\_versions column applies to an official electronic version of the secondary legislation under [section 78(1A)](../../../act/public/2019/58-legislation-act-2019.md#DLM7298365) of the Act.<br>The required content in the official\_versions column is each format in which the secondary legislation is published as an official electronic version.<br>A format must be specified in 1 of the following ways:<br>- (a) using the term pdf or html:<br>- (b) using another format name in a series of lowercase letters. The name must use the same series of lowercase letters that is used under [clause 6(2)(h)(ii)](#LMS1685403).<br>**Example**<br>**Example**<br>An official version of secondary legislation is published in docx format. Under [clause 6(2)(h)(ii)](#LMS1685403), the name of the column for this format is docx\_url<br>The format is specified as docx<br>If there is more than 1 format, each format must be separated by a semicolon followed by a space character. |
| pdf\_url | If the secondary legislation is published in PDF format, the required content in the pdf\_url column is an up-to-date URL to the PDF. |
| html\_url | If the secondary legislation is published in HTML format, the required content in the html\_url column is an up-to-date URL to the HTML. |
| transition\_status | The transition\_status column applies to secondary legislation to which [clause 15](../../../act/public/2019/58-legislation-act-2019.md#LMS43303) of Schedule 1 of the Act applies.<br>If the secondary legislation is published under [clause 15(3)(a)](../../../act/public/2019/58-legislation-act-2019.md#LMS43303) of Schedule 1 of the Act, the content of the transition\_status column is the word Transitioned.<br>If the secondary legislation is included in the consolidated metadata file under [clause 7](#LMS1685405), the content of the transition\_status column is the words Not Transitioned. |

Dated at Wellington this 5th day of October 2026.

Richard Wallace,<br>Deputy Chief Parliamentary Counsel, Drafting.

<a id="LMS1685413"></a>

## Explanatory note

**This note is not part of the notice but is intended to indicate its general effect.**

This notice, which comes into force on 2 November 2026, prescribes the following matters for the purposes of the [Legislation (Publication) Regulations 2026](280-legislation-publication-regulations-2026.md#LMS1625722):

- how an administering agency must allocate unique identifiers to its agency-published legislation:
- how an administering agency must maintain a consolidated metadata file for its agency-published legislation.

The prescribed matters support the Parliamentary Counsel Office (the **PCO**) in performing its functions under [section 130](../../../act/public/2019/58-legislation-act-2019.md#DLM7298453) of the Legislation Act 2019 in relation to agency-published legislation (for example, the prescribed matters assist the PCO in maintaining the legislation website as a single point of access to legislation).

**Consistency with principles of responsible regulation**

The Parliamentary Counsel Office provided the following documents relating to its review of this secondary legislation, and its process for developing it, for consistency with the principles of responsible regulation under the [Regulatory Standards Act 2025](../../../act/public/2025/68-regulatory-standards-act-2025.md#LMS1016438):

- a consistency accountability statement in October 2026:
- a summary of underpinning analysis in October 2026.

Copies of these documents can be found at—

- https://www.pco.govt.nz/corporate-publications/proactive-releases/cas-legislation-publication-access-notice-2026

The Parliamentary Counsel Office considers that a statement from the maker under [section 14(1)(b)](../../../act/public/2025/68-regulatory-standards-act-2025.md#LMS1016717) of the Regulatory Standards Act 2025 is not required for this secondary legislation.

Issued under the authority of the [Legislation Act 2019](../../../act/public/2019/58-legislation-act-2019.md#DLM7298104).

Date of notification in *Gazette*: 6 October 2026.

This notice is administered by the Parliamentary Counsel Office.
