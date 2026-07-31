#!/usr/bin/env python3
"""4/4 -> 12/8 and 2/4 -> 6/8, with written swing. No dependencies beyond the
Python standard library, works on macOS, Windows and Linux.

Usage: python3 convertir_swing_musicxml.py file1.musicxml [file2.musicxml ...]
The original is never changed.  A sibling file ending in _swing.musicxml is made.
"""
from copy import deepcopy
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

SOURCE_METERS = {(4, 4): (12, 8), (2, 4): (6, 8)}

def first(element, tag): return element.find(tag)

def values_for(divisions):
    # (duration, MusicXML type, number of dots), longest first
    unit = divisions
    if unit % 4:
        raise ValueError('La división debe ser múltiplo de 4.')
    # A plain whole note is deliberately omitted: in compound meters it is
    # usually clearer to tie values at dotted-quarter beat boundaries.
    return ((unit*6, 'whole', 1), (unit*3, 'half', 1), (unit*2, 'half', 0),
            (unit*3//2, 'quarter', 1), (unit, 'quarter', 0),
            (unit*3//4, 'eighth', 1), (unit//2, 'eighth', 0),
            (unit*3//8, '16th', 1), (unit//4, '16th', 0))

def swing_position(position, source_divisions, factor):
    """Map a binary source offset to its 2:1 swing location."""
    quarter, remainder = divmod(position, source_divisions)
    half = source_divisions // 2
    if remainder <= half:
        mapped = remainder * 2
    else:
        mapped = source_divisions + (remainder - half)
    return (quarter * source_divisions * 3 // 2 + mapped) * factor

def decompose(duration, values):
    result = []
    for value in values:
        while duration >= value[0]:
            result.append(value)
            duration -= value[0]
    if duration:
        raise ValueError(f'No se puede escribir exactamente una duración de {duration}.')
    return result

def set_value(note, value):
    duration, note_type, dots = value
    first(note, 'duration').text = str(duration)
    type_node = first(note, 'type')
    if type_node is None: return
    type_node.text = note_type
    for dot in list(note.findall('dot')): note.remove(dot)
    index = list(note).index(type_node) + 1
    for _ in range(dots):
        note.insert(index, ET.Element('dot')); index += 1

def has_tie_start(note):
    return any(tie.get('type') == 'start' for tie in note.findall('tie'))

def remove_tie_start(note):
    for tie in list(note.findall('tie')):
        if tie.get('type') == 'start': note.remove(tie)
    for notations in note.findall('notations'):
        for tied in list(notations.findall('tied')):
            if tied.get('type') == 'start': notations.remove(tied)

def add_tie(note, kind):
    if not any(tie.get('type') == kind for tie in note.findall('tie')):
        note.insert(list(note).index(first(note, 'duration')) + 1, ET.Element('tie', {'type': kind}))
    notations = first(note, 'notations')
    if notations is None: notations = ET.SubElement(note, 'notations')
    if not any(tied.get('type') == kind for tied in notations.findall('tied')):
        notations.append(ET.Element('tied', {'type': kind}))

def continuation(note, value):
    result = deepcopy(note)
    for tag in ('lyric', 'accidental', 'tie', 'notations'):
        for item in list(result.findall(tag)): result.remove(item)
    set_value(result, value)
    return result

def convert_measure(measure, source_divisions, target_divisions, factor):
    vals = values_for(target_divisions)
    items = list(measure); index = 0; cursor = 0
    while index < len(items):
        item = items[index]
        if item.tag in ('backup', 'forward'):
            duration = first(item, 'duration')
            if duration is not None:
                old = int(duration.text)
                if item.tag == 'backup':
                    duration.text = str(swing_position(cursor, source_divisions, factor) - swing_position(cursor-old, source_divisions, factor)); cursor -= old
                else:
                    duration.text = str(swing_position(cursor+old, source_divisions, factor) - swing_position(cursor, source_divisions, factor)); cursor += old
            index += 1; continue
        if item.tag != 'note' or first(item, 'chord') is not None:
            index += 1; continue
        chord = [item]; next_index = index + 1
        while next_index < len(items) and items[next_index].tag == 'note' and first(items[next_index], 'chord') is not None:
            chord.append(items[next_index]); next_index += 1
        duration = first(item, 'duration')
        if duration is None:
            index = next_index; continue
        old = int(duration.text)
        rhythm = decompose(swing_position(cursor+old, source_divisions, factor) - swing_position(cursor, source_divisions, factor), vals)
        copies = []
        for note in chord:
            original_tie_start = has_tie_start(note)
            set_value(note, rhythm[0])
            if len(rhythm) > 1 and first(note, 'rest') is None:
                remove_tie_start(note); add_tie(note, 'start')
            note_copies = [continuation(note, value) for value in rhythm[1:]]
            for n, fragment in enumerate(note_copies):
                if first(fragment, 'rest') is None:
                    add_tie(fragment, 'stop')
                    if n < len(note_copies)-1 or original_tie_start: add_tie(fragment, 'start')
            copies.append(note_copies)
        if any(copies):
            at = list(measure).index(chord[-1]) + 1
            for n in range(max(map(len, copies))):
                for group in copies:
                    if n < len(group): measure.insert(at, group[n]); at += 1
            items = list(measure); next_index += sum(map(len, copies))
        cursor += old; index = next_index

def update_directions(measure, source_divisions, factor):
    for direction in list(measure.findall('direction')):
        words = direction.find('./direction-type/words')
        if words is not None and 'swing' in (words.text or '').lower():
            measure.remove(direction); continue
        metro = direction.find('./direction-type/metronome')
        if metro is not None and metro.findtext('beat-unit') == 'quarter':
            beat = first(metro, 'beat-unit')
            if first(metro, 'beat-unit-dot') is None:
                metro.insert(list(metro).index(beat)+1, ET.Element('beat-unit-dot'))
            sound = first(direction, 'sound')
            if sound is not None and sound.get('tempo'):
                sound.set('tempo', str(float(sound.get('tempo')) * 1.5).rstrip('0').rstrip('.'))
        offset = first(direction, 'offset')
        if offset is not None:
            offset.text = str(swing_position(int(offset.text), source_divisions, factor))

def convert_file(path):
    tree = ET.parse(path); root = tree.getroot(); current_meter = None; current_divisions = None
    for part in root.findall('part'):
        current_meter = None; current_divisions = None
        for measure in part.findall('measure'):
            attrs = first(measure, 'attributes')
            if attrs is not None:
                div = first(attrs, 'divisions')
                if div is not None: current_divisions = int(div.text)
                time = first(attrs, 'time')
                if time is not None: current_meter = (int(first(time,'beats').text), int(first(time,'beat-type').text))
            if current_meter not in SOURCE_METERS: continue
            if not current_divisions:
                raise ValueError('No encuentro <divisions> antes de un compás a convertir.')
            factor = 1 if current_divisions % 4 == 0 else 2
            source_divisions, target_divisions = current_divisions, current_divisions * factor
            if factor != 1:
                # Integer durations are required for 16th-note swing subdivisions.
                for duration in measure.findall('.//duration'):
                    duration.text = str(int(duration.text) * factor)
                # Only a measure that explicitly declares divisions needs editing;
                # subsequent measures inherit the declaration already changed.
                if attrs is not None and first(attrs, 'divisions') is not None:
                    first(attrs, 'divisions').text = str(target_divisions)
                source_divisions *= factor
            convert_measure(measure, source_divisions, target_divisions, 1)
            update_directions(measure, source_divisions, 1)
            if attrs is not None and first(attrs, 'time') is not None:
                beats, beat_type = SOURCE_METERS[current_meter]
                first(first(attrs,'time'),'beats').text = str(beats)
                first(first(attrs,'time'),'beat-type').text = str(beat_type)
            # Keep the original meter in memory so following measures that inherit
            # it are converted too; the XML itself was already rewritten above.
    ET.indent(tree, space='  ')
    target = path.with_name(path.stem + '_swing.musicxml')
    tree.write(target, encoding='UTF-8', xml_declaration=True)
    print(target)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('Uso: python3 convertir_swing_musicxml.py archivo1.musicxml [archivo2.musicxml ...]')
    for filename in sys.argv[1:]:
        try: convert_file(Path(filename))
        except Exception as error: print(f'ERROR: {filename}: {error}', file=sys.stderr)
