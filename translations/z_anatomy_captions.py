# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional selection captions for Z-Translate. Does not register a language menu."""
import json
import re

import blf
import bpy
from bpy.app.handlers import persistent

bl_info = {
    "name": "Z-Anatomy selection captions",
    "author": "Z-Anatomy contributors",
    "blender": (4, 5, 0),
    "version": (1, 0, 0),
    "category": "Interface",
}

VI = "Tiếng Việt"
NOTES = "0.References." + VI
ARTICLES = "0.Definitions." + VI
_SUFFIX = re.compile(r"(?:\.(?:st|[lrtgijs]|[oe]\d*[lr]?|\d{3}))+\Z")
_last_selection = None
_handler = None
_owner = object()
_rows = {}
_articles = {}


def read_table(block, notes):
    lines = block.as_string().splitlines()
    header = lines[0].split(";") if lines else []
    if VI not in header or "English" not in header:
        return {}
    en, vi = header.index("English"), header.index(VI)
    refs = {}
    for line in notes.as_string().splitlines():
        key, _, original = line.partition("\t")
        refs[key] = original or key
    rows = {}
    for line in lines[1:]:
        row = line.split(";")
        if len(row) == len(header) and row[vi]:
            rows[row[0]] = row[vi], refs.get(row[en], "")
    return rows


def caption(obj):
    if not obj or not obj.data or not _rows:
        return None
    key = obj.get("z_translate_key", _SUFFIX.sub("", obj.data.name.rstrip("'")))
    row = _rows.get(key)
    if not row:
        return None
    # The stock add-on changes only object names. Match the selected object
    # against its own row, never against a reverse index of translated names.
    name = _SUFFIX.sub("", obj.name.rstrip("'")).removesuffix("\ufffd")
    name = re.sub(r" \[\d+\]$", "", name)
    if name == row[0] or (len(obj.name.encode()) >= 60 and row[0].startswith(name)):
        return row
    return None


def watch_selection():
    """Stock Z-Translate renames the active object without reselecting it."""
    if not _rows:
        return None
    selection_changed()
    return 0.2


def selection_changed():
    global _last_selection
    ctx = bpy.context
    if ctx.screen:
        obj = ctx.active_object
        current = (ctx.screen.as_pointer(), obj.as_pointer(), obj.name) if obj else None
        # Z-Def can select the original text *after* the active object changes.
        # Track its editor as well so callback ordering cannot leave English visible.
        z_def = getattr(ctx.scene, "zanatomy_def", None)
        if current and z_def and z_def.sync_text:
            editor = next((area.spaces.active for area in ctx.screen.areas
                           if area.type == "TEXT_EDITOR"), None)
            if editor and editor.text:
                current += (editor.text.as_pointer(),)
        if current != _last_selection:
            _last_selection = current
            sync()


def draw():
    ctx = bpy.context
    if not _rows or not ctx.space_data.overlay.show_overlays:
        return
    row = caption(ctx.active_object)
    if not row:
        return
    title, note = row
    x, y = 70, ctx.region.height - 85
    width = max(100, ctx.region.width - x - 26 - sum(
        region.width for region in ctx.area.regions if region.type == "UI"
    ))
    blf.enable(0, blf.SHADOW)
    try:
        blf.shadow(0, 5, 0, 0, 0, 1)
        blf.shadow_offset(0, 1, -1)
        for line, size, tint in ((title, 23, 1.0), (note, 15, .84)):
            blf.size(0, size)
            blf.color(0, tint, tint, tint, 1)
            segment = ""
            for word in line.split():
                candidate = (segment + " " + word).strip()
                if segment and blf.dimensions(0, candidate)[0] > width:
                    blf.position(0, x, y, 0)
                    blf.draw(0, segment)
                    y -= size + 6
                    segment = word
                else:
                    segment = candidate
            if segment:
                blf.position(0, x, y, 0)
                blf.draw(0, segment)
                y -= size + 2
    finally:
        blf.disable(0, blf.SHADOW)


def sync():
    """Use a dedicated text for the current caption. Preserve source texts."""
    ctx = bpy.context
    if not ctx.screen:
        return
    obj = ctx.active_object
    row = caption(obj)
    display = bpy.data.texts.get(VI)
    if not display or not display.get("z_anatomy_caption"):
        return
    key = ""
    if obj and obj.data:
        key = obj.get("z_translate_block", _SUFFIX.sub("", obj.data.name.rstrip("'")))
    source = bpy.data.texts.get(key)
    if row:
        title, note = row
        article = _articles.get(key)
        body = ""
        if (isinstance(article, list) and len(article) == 3
                and article[0] == title and isinstance(article[2], str)):
            body = article[2]
        content = title + ("\n" + note if note else "") + ("\n\n" + body if body else "")
        if display.as_string() != content:
            display.from_string(content)
        display.cursor_set(0)
    for area in ctx.screen.areas:
        if area.type != "TEXT_EDITOR":
            continue
        space = area.spaces.active
        if space.text and space.text not in (display, source):
            if space.text.name != "HOW TO ..." and space.text.name not in _rows:
                continue
        # An untranslated selection must never inherit the previous caption.
        if not row and space.text != display and not (obj and obj.get("z_translate_key")):
            continue
        target = display if row else source
        if space.text != target:
            space.text = target
        space.top = 0
        area.tag_redraw()


@persistent
def load(*_args):
    global _rows, _articles, _last_selection
    bpy.msgbus.clear_by_owner(_owner)
    _last_selection = None
    _rows = {}
    _articles = {}
    table, notes = bpy.data.texts.get("0.Translations"), bpy.data.texts.get(NOTES)
    if table and notes:
        _rows = read_table(table, notes)
    if not _rows:
        return
    articles = bpy.data.texts.get(ARTICLES)
    if articles:
        try:
            entries = json.loads(articles.as_string())
            if isinstance(entries, dict):
                _articles = entries
        except ValueError:
            print("Z-Anatomy: invalid optional definition text")
    if not bpy.app.background:
        # Follow selections in the same UI update as Z-Def. The timer also
        # catches object renames made in Python without an RNA notification.
        for key in ((bpy.types.LayerObjects, "active"), (bpy.types.SpaceTextEditor, "text")):
            bpy.msgbus.subscribe_rna(key=key, owner=_owner, args=(), notify=selection_changed)
        if not bpy.app.timers.is_registered(watch_selection):
            bpy.app.timers.register(watch_selection)


def register():
    global _handler
    _handler = bpy.types.SpaceView3D.draw_handler_add(draw, (), 'WINDOW', 'POST_PIXEL')
    bpy.app.handlers.load_post.append(load)
    bpy.app.timers.register(load)


def shutdown():
    bpy.msgbus.clear_by_owner(_owner)
    for callback in (load, watch_selection):
        if bpy.app.timers.is_registered(callback):
            bpy.app.timers.unregister(callback)
    _rows.clear()
    _articles.clear()


def unregister():
    shutdown()
    bpy.app.handlers.load_post.remove(load)
    bpy.types.SpaceView3D.draw_handler_remove(_handler, 'WINDOW')
