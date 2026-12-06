"""Détection et découpage des symboles dans un document SVG."""

import xml.etree.ElementTree as ET
from typing import TypedDict


class Symbol(TypedDict):
    cx: float
    cy: float
    r: float


def lname(tag: str) -> str:
    return tag.rsplit('}', 1)[-1]


def detect_symbols(svg_text: str) -> list[Symbol]:
    root = ET.fromstring(svg_text)
    result: list[Symbol] = []
    seen: set[tuple[float, float, float]] = set()
    for element in root.iter():
        if lname(element.tag) != 'circle':
            continue
        try:
            cx = float(element.attrib['cx'])
            cy = float(element.attrib['cy'])
            radius = float(element.attrib.get('r', '50'))
        except (KeyError, ValueError):
            continue
        key = (cx, cy, radius)
        if radius >= 35 and key not in seen:
            seen.add(key)
            result.append({'cx': cx, 'cy': cy, 'r': radius})
    return result


def cropped_svg(text: str, sym: Symbol) -> bytes:
    root = ET.fromstring(text)
    cx, cy, radius = sym['cx'], sym['cy'], sym['r']
    root.set('viewBox', f'{cx-radius:g} {cy-radius:g} {2*radius:g} {2*radius:g}')
    root.set('width', f'{2*radius:g}')
    root.set('height', f'{2*radius:g}')
    for child in list(root):
        if lname(child.tag) == 'namedview':
            root.remove(child)
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)
