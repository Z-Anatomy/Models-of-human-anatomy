# Vietnamese for the human atlas

[TA2.csv](../TA2.csv) contains a single **Tiếng Việt** column alongside the other languages. The column holds 7,298 Vietnamese names. [vi-references.txt](vi-references.txt) lists the 666 English spellings that help readers distinguish specific translations. The reference belongs to the English source entry. For example, *Spine* and *Vertebral column* both translate to *Cột sống*, and only *Spine* takes a reference.

[How the terms were chosen](#how-the-terms-were-chosen) · [Full methodology in English (Word, 2 pages)](Vietnamese-terminology-methodology.docx?raw=1)

## Use in Blender 4.5 LTS

1. Extract the repository's [Z-Anatomy.zip](../Z-Anatomy.zip) beside TA2.csv. Keep the original files intact.
2. From the repository root, use Blender to prepare a separate copy. The command assumes Blender is on the PATH and the output filename is available.

   ```sh
   blender --background --factory-startup --disable-autoexec Z-Anatomy/Startup.blend --python-exit-code 1 --python translations/prepare.py -- Human-VI.blend
   ```

3. In a regular Blender session, install [Z-Translate.zip](https://github.com/Z-Anatomy/Blender-addons/blob/main/Z-Translate.zip) via **Edit → Preferences → Add-ons → Install from Disk**. Enable **Z-Translate**. The old application template uses the same operator name, so open the prepared file in the regular session.
4. For the smaller English reference line, install [z_anatomy_captions.py](z_anatomy_captions.py) the same way and enable **Z-Anatomy selection captions**. It uses the current selection and adds no buttons or language choices.
5. Open **Human-VI.blend** with embedded scripts disabled. In the viewport press **N → Z-Anatomy → Translate → Translate All**. Select **Tiếng Việt** and confirm. Use **English** to switch back.

| Select | Vietnamese heading | Smaller line in the viewport |
| --- | --- | --- |
| Clavicle | Xương đòn | — |
| Trapezoid bone | Xương thê | Trapezoid bone |
| Temporal line | Đường thái dương | — |
| Medial pectoral nerve | Thần kinh ngực trong | Medial pectoral nerve |

The optional caption helper also shows the heading in the atlas text editor. The editor uses a single text size. Vietnamese mode omits the English article. This contribution contains terminology only. The original articles remain available in the file.

## How the terms were chosen

Đỗ Thái Bình used the atlas's 7,298 English entries and their existing *Terminologia Anatomica* (TA2) identifiers as the reference list. The [methodology report](Vietnamese-terminology-methodology.docx?raw=1) describes the source material, AI tools, human decisions and five tables of examples and counts. The following summary covers the terminology contributed here.

### Source review

The 2014 Vietnamese edition of Sobotta retained the English labels on the figures. AI extracted 24,104 paired occurrences with page and figure references. They yielded 6,630 distinct English entries, including 515 with more than one Vietnamese rendering. The editor checked variants against the anatomical structure. For example, the same English label *superior vena cava* appeared with the Vietnamese names for both the superior and inferior vessels. The editor retained *Tĩnh mạch chủ trên*.

After the first review, six AI agents independently translated 6,629 English entries without seeing the existing Vietnamese labels. Differences in form and equivalent synonyms were set aside. The editor reviewed 227 cases for loss of anatomical detail, professional usage, mistaken identity and ambiguity. Consolidation of numbered variants and other edits yielded 6,481 reference entries.

### Three rounds of matching to TA2

| Round | Basis for the Vietnamese names | Entries |
| --- | --- | ---: |
| 1 | 3,689 Sobotta matches, 303 equivalent synonyms and 43 general terms translated by AI | 4,035 |
| 2 | 98 Yokochi matches, 13 equivalent synonyms and 1,469 names assembled or clarified using Sobotta components and context | 1,580 |
| 3 | Blind comparison of four Vietnamese proposals, with Netter consulted where available and selected cases reviewed manually | 1,683 |
| **Total** | **Unique English keys in the atlas** | **7,298** |

In round 2, supporting evidence could cover individual anatomical components. The full TA2 phrase may be absent from the source. In round 3, AI compared only the Vietnamese proposals, with the model names hidden. The editor reviewed cases requiring decisions in groups 9 and 8b and selected entries in group 8a. Final edits harmonised spelling, number and related names while preserving distinctions such as side, location and anatomical level.

### Why some names have an English reference

The author shuffled all 7,298 Vietnamese labels and assigned opaque identifiers. An AI model translated the labels back to English without seeing the original English entries. A second pass specified human anatomy. The original terms were then joined for comparison.

| Screening result | Entries | Display in Vietnamese |
| --- | ---: | --- |
| A · Meaning matched | 6,632 | Vietnamese term |
| B · Back-translation suggested a different meaning | 534 | Vietnamese term with the original English term below |
| C · Meaning remained uncertain | 132 | Vietnamese term with the original English term below |

These results guide review. They cannot establish an error rate or confirm anatomical accuracy. The caption helper shows just the source term for the 666 entries in groups B and C. The working sheets, individual ratings and the 3,786 translated opening excerpts discussed in section 10 of the report are outside this contribution.

## Data and compatibility

The script adds a standard `0.Translations` table to the older model. It matches 7,257 existing rows by English and another 22 by unique Latin spelling. Five unmatched legacy names retain their source spelling. It appends 41 missing TA2 rows so all 7,298 terms remain available. The five existing language columns and the original `Translations` text stay intact. The script fills missing legacy NAVIDs from the original collection names and disables automatic execution of the conflicting legacy operator in the copy.

Newer tables retain their NAVIDs, languages and row count. Matching uses the English column because NAVIDs and TA2 identifiers can describe different structures. Existing Vietnamese translations are protected against replacement. Blender 4.5 limits object names to 63 UTF-8 bytes. The caption helper reads the full name from the table.

The generated `0.References.Tiếng Việt` text stores source terms separately from language names. When a legacy spelling differs, a tab separates it from the canonical spelling. A dedicated text block holds the current caption. Other projects without the prepared data keep their existing interface.

Run `python -m unittest discover -s translations` from the repository root to check the data and the table conversion without Blender.

## Credits

Vietnamese terminology and editorial review by **Đỗ Thái Bình**. This material is for study. Independent anatomical review and corrections are welcome. To suggest a correction, include the English key, the proposed Vietnamese name and an anatomical reference.

The Vietnamese terminology follows [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) with attribution to Z-Anatomy and the Vietnamese contributor. See the [project licensing notes](../License.txt).
