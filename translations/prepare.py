"""Put the Vietnamese TA2 column in a copy of a Blender atlas for Z-Translate."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
VI = "Tiếng Việt"


def read_terms():
    # Each semicolon-separated row in TA2.csv is itself a single quoted field.
    with (HERE.parent / "TA2.csv").open(encoding="utf-8-sig", newline="") as src:
        rows = (row[0].split(";") for row in csv.reader(src) if row)
        header = next(rows)
        if len(set(header)) != len(header):
            raise ValueError("Duplicate TA2 column")
        en, vi = header.index("English"), header.index(VI)
        labels = {}
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"Wrong number of columns for {row[0]!r}")
            if not any(row):
                continue
            key, value = row[en], row[vi]
            if key in labels or not key or not value.strip() or value != value.strip():
                raise ValueError(f"Invalid or duplicate term {key!r}")
            labels[key] = dict(zip(header, row))
    refs = (HERE / "vi-references.txt").read_text(encoding="utf-8").splitlines()
    if len(refs) != len(set(refs)) or set(refs).difference(labels):
        raise ValueError("English reference list contains duplicate or unknown names")
    return labels, set(refs)


def terminology():
    terms, references = read_terms()
    return {key: term[VI] for key, term in terms.items()}, references


def extend_table(text, terms, refs):
    """Preserve row order, NAVIDs and all existing languages. Match by English."""
    lines = [line.split(";") for line in text.splitlines() if line.strip()]
    if len(lines) < 2:
        raise ValueError("Missing translation rows")
    header, *rows = lines
    if (len(set(header)) != len(header) or header[0] not in ("NAVID", "English")
            or "English" not in header):
        raise ValueError("Expected an English or NAVID key and an English column")
    if any(lang.strip().casefold() in ("vietnamese", VI.casefold()) for lang in header):
        raise ValueError("Vietnamese already exists in this file")
    english = header.index("English")
    legacy = header[0] == "English"
    human = header == ["English", "Latin", "Français", "Español", "Portugues"]
    latin = {}
    if human:
        for key, term in terms.items():
            latin.setdefault(term["Latin"], []).append(key)
    output = [(["NAVID"] if legacy else []) + header + [VI]]
    seen = set()
    references = {}
    matches = 0
    for row in rows:
        if len(row) != len(header) or not row[0] or row[0] in seen:
            raise ValueError(f"Invalid or duplicate key {row[0]!r}")
        seen.add(row[0])
        name = row[english]
        key = name
        if human and key not in terms:
            candidates = latin.get(row[1], [])
            if len(candidates) == 1:
                key = candidates[0]
        matches += key in terms
        if key in refs:
            references[name] = key
        # The old template uses English names as its mesh keys.
        prefix = [row[0]] if legacy else []
        value = terms[key][VI] if key in terms else name or row[0]
        output.append(prefix + row + [value])
    if not matches:
        raise ValueError("No matching terms")
    if human:
        # Retain every original row, then include terms missing from the old atlas.
        for key, term in terms.items():
            if key not in seen:
                output.append([key] + [term[col] for col in header] + [term[VI]])
                if key in refs:
                    references[key] = key
    return "\n".join(";".join(row) for row in output), references, matches


def build(path):
    import bpy

    if path.exists() or path.suffix.lower() != ".blend":
        raise ValueError("Use a new .blend output path")
    texts = bpy.data.texts
    current = texts.get("0.Translations")
    source = current or texts.get("Translations")
    notes = "0.References." + VI
    if source is None or notes in texts or VI in texts:
        raise ValueError("Open an atlas without existing Vietnamese references")
    table, refs, count = extend_table(source.as_string(), *read_terms())
    names = "\n".join(k if k == v else k + "\t" + v for k, v in refs.items())
    if current is None:
        for collection in bpy.data.collections:
            if "NAVID" not in collection:
                collection["NAVID"] = collection.name
        # Its older embedded operator uses the same identifier as Z-Translate.
        old_script = texts.get("z-anatomy.py")
        if old_script:
            old_script.use_module = False
        current = texts.new("0.Translations")
    display = texts.new(VI)
    display.use_fake_user = True
    display["z_anatomy_caption"] = True
    for block, body in ((current, table), (texts.new(notes), names)):
        block.from_string(body)
        block.use_fake_user = True
        block.cursor_set(0)
    result = bpy.ops.wm.save_as_mainfile(
        filepath=str(path), copy=True, compress=True, check_existing=True
    )
    if "FINISHED" not in result:
        raise RuntimeError(f"Could not save {path}")
    print(f"Matched {count} names, stored {len(set(refs.values()))} English references")


if __name__ == "__main__":
    if "--" in sys.argv:
        build(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
    else:
        names, references = terminology()
        print(f"{len(names)} Vietnamese names, {len(references)} English references")
