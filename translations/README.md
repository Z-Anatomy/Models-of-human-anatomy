# Vietnamese for the human atlas

[TA2.csv](../TA2.csv) contains a single **Tiếng Việt** column alongside the other languages. The column holds 7,298 Vietnamese names. [vi-references.txt](vi-references.txt) lists the 666 English spellings that help readers distinguish specific translations. The reference belongs to the English source entry. For example, *Spine* and *Vertebral column* both translate to *Cột sống*, and only *Spine* takes a reference.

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

## Data and compatibility

The script adds a standard `0.Translations` table to the older model. It matches 7,257 existing rows by English and another 22 by unique Latin spelling. Five unmatched legacy names retain their source spelling. It appends 41 missing TA2 rows so all 7,298 terms remain available. The five existing language columns and the original `Translations` text stay intact. The script fills missing legacy NAVIDs from the original collection names and disables automatic execution of the conflicting legacy operator in the copy.

Newer tables retain their NAVIDs, languages and row count. Matching uses the English column because NAVIDs and TA2 identifiers can describe different structures. Existing Vietnamese translations are protected against replacement. Blender 4.5 limits object names to 63 UTF-8 bytes. The caption helper reads the full name from the table.

The generated `0.References.Tiếng Việt` text stores source terms separately from language names. When a legacy spelling differs, a tab separates it from the canonical spelling. A dedicated text block holds the current caption. Other projects without the prepared data keep their existing interface.

Run `python -m unittest discover -s translations` from the repository root to check the data and the table conversion without Blender.

## Credits

Vietnamese terminology and editorial review by **Đỗ Thái Bình**. References included Sobotta, Yokochi and selected Netter entries. The workflow used AI-assisted matching, translation proposals, consistency checks and back-translation, with human review of selected differences. This material is for study. Independent anatomical review and corrections are welcome.

The Vietnamese terminology follows [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) with attribution to Z-Anatomy and the Vietnamese contributor. See the [project licensing notes](../License.txt).
