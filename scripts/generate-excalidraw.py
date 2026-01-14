#!/usr/bin/env python3
"""
generate-excalidraw.py - Generate Excalidraw diagrams programmatically

Creates Excalidraw-compatible JSON files with support for:
- Rectangles, ellipses, diamonds (shapes)
- Text elements
- Arrows and lines with connectors
- Grouping elements
- Mermaid-style flowchart input

Usage:
    # From command specification (JSON)
    ./generate-excalidraw.py --spec spec.json --output diagram.excalidraw

    # From Mermaid flowchart
    ./generate-excalidraw.py --mermaid flowchart.md --output diagram.excalidraw

    # Generate sample
    ./generate-excalidraw.py --sample --output sample.excalidraw

Repository: https://github.com/excalidraw/excalidraw
License: MIT
"""

import json
import argparse
import uuid
import sys
import re
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum


class StrokeStyle(Enum):
    SOLID = "solid"
    DASHED = "dashed"
    DOTTED = "dotted"


class FillStyle(Enum):
    HACHURE = "hachure"
    CROSS_HATCH = "cross-hatch"
    SOLID = "solid"


class ArrowType(Enum):
    ARROW = "arrow"
    BAR = "bar"
    DOT = "dot"
    TRIANGLE = "triangle"


@dataclass
class Element:
    """Base Excalidraw element"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: str = "rectangle"
    x: float = 0
    y: float = 0
    width: float = 100
    height: float = 50
    angle: float = 0
    strokeColor: str = "#1e1e1e"
    backgroundColor: str = "transparent"
    fillStyle: str = "solid"
    strokeWidth: int = 2
    strokeStyle: str = "solid"
    roughness: int = 1
    opacity: int = 100
    groupIds: List[str] = field(default_factory=list)
    frameId: Optional[str] = None
    roundness: Optional[Dict] = None
    seed: int = field(default_factory=lambda: int(uuid.uuid4().int % 2147483647))
    version: int = 1
    versionNonce: int = field(default_factory=lambda: int(uuid.uuid4().int % 2147483647))
    isDeleted: bool = False
    boundElements: Optional[List[Dict]] = None
    updated: int = 1704067200000
    link: Optional[str] = None
    locked: bool = False

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        # Remove None values
        return {k: v for k, v in d.items() if v is not None}


@dataclass
class TextElement(Element):
    """Text element"""
    type: str = "text"
    text: str = ""
    fontSize: int = 20
    fontFamily: int = 1  # 1=Virgil, 2=Helvetica, 3=Cascadia
    textAlign: str = "center"
    verticalAlign: str = "middle"
    baseline: int = 18
    containerId: Optional[str] = None
    originalText: str = ""
    lineHeight: float = 1.25

    def __post_init__(self):
        if not self.originalText:
            self.originalText = self.text
        # Estimate dimensions based on text
        if self.width == 100 and self.height == 50:
            self.width = len(self.text) * self.fontSize * 0.6
            self.height = self.fontSize * 1.5


@dataclass
class ArrowElement(Element):
    """Arrow/line element"""
    type: str = "arrow"
    points: List[List[float]] = field(default_factory=lambda: [[0, 0], [100, 0]])
    lastCommittedPoint: Optional[List[float]] = None
    startBinding: Optional[Dict] = None
    endBinding: Optional[Dict] = None
    startArrowhead: Optional[str] = None
    endArrowhead: str = "arrow"

    def __post_init__(self):
        if self.points:
            # Calculate width/height from points
            xs = [p[0] for p in self.points]
            ys = [p[1] for p in self.points]
            self.width = max(xs) - min(xs)
            self.height = max(ys) - min(ys)


class ExcalidrawDocument:
    """Represents an Excalidraw document"""

    def __init__(self):
        self.elements: List[Element] = []
        self.app_state = {
            "gridSize": None,
            "viewBackgroundColor": "#ffffff"
        }
        self.files = {}

    def add_rectangle(
        self,
        x: float,
        y: float,
        width: float = 100,
        height: float = 50,
        text: str = None,
        fill: str = "transparent",
        stroke: str = "#1e1e1e",
        rounded: bool = True,
        **kwargs
    ) -> str:
        """Add a rectangle, optionally with text inside"""
        rect = Element(
            type="rectangle",
            x=x,
            y=y,
            width=width,
            height=height,
            backgroundColor=fill,
            strokeColor=stroke,
            roundness={"type": 3} if rounded else None,
            **kwargs
        )
        self.elements.append(rect)

        if text:
            # Add text centered in rectangle
            text_elem = TextElement(
                x=x + width / 2 - len(text) * 6,
                y=y + height / 2 - 10,
                text=text,
                originalText=text,
                containerId=rect.id,
                width=width - 20,
                height=height - 10,
            )
            rect.boundElements = [{"id": text_elem.id, "type": "text"}]
            self.elements.append(text_elem)

        return rect.id

    def add_ellipse(
        self,
        x: float,
        y: float,
        width: float = 100,
        height: float = 100,
        text: str = None,
        fill: str = "transparent",
        stroke: str = "#1e1e1e",
        **kwargs
    ) -> str:
        """Add an ellipse/circle"""
        elem = Element(
            type="ellipse",
            x=x,
            y=y,
            width=width,
            height=height,
            backgroundColor=fill,
            strokeColor=stroke,
            **kwargs
        )
        self.elements.append(elem)

        if text:
            text_elem = TextElement(
                x=x + width / 2 - len(text) * 6,
                y=y + height / 2 - 10,
                text=text,
                originalText=text,
                containerId=elem.id,
            )
            elem.boundElements = [{"id": text_elem.id, "type": "text"}]
            self.elements.append(text_elem)

        return elem.id

    def add_diamond(
        self,
        x: float,
        y: float,
        width: float = 100,
        height: float = 100,
        text: str = None,
        fill: str = "transparent",
        stroke: str = "#1e1e1e",
        **kwargs
    ) -> str:
        """Add a diamond shape"""
        elem = Element(
            type="diamond",
            x=x,
            y=y,
            width=width,
            height=height,
            backgroundColor=fill,
            strokeColor=stroke,
            **kwargs
        )
        self.elements.append(elem)

        if text:
            text_elem = TextElement(
                x=x + width / 2 - len(text) * 6,
                y=y + height / 2 - 10,
                text=text,
                originalText=text,
                containerId=elem.id,
            )
            elem.boundElements = [{"id": text_elem.id, "type": "text"}]
            self.elements.append(text_elem)

        return elem.id

    def add_text(
        self,
        x: float,
        y: float,
        text: str,
        font_size: int = 20,
        color: str = "#1e1e1e",
        **kwargs
    ) -> str:
        """Add standalone text"""
        elem = TextElement(
            x=x,
            y=y,
            text=text,
            originalText=text,
            fontSize=font_size,
            strokeColor=color,
            **kwargs
        )
        self.elements.append(elem)
        return elem.id

    def add_arrow(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        start_id: str = None,
        end_id: str = None,
        label: str = None,
        stroke: str = "#1e1e1e",
        **kwargs
    ) -> str:
        """Add an arrow between two points or elements"""
        x1, y1 = start
        x2, y2 = end

        points = [[0, 0], [x2 - x1, y2 - y1]]

        arrow = ArrowElement(
            x=x1,
            y=y1,
            points=points,
            strokeColor=stroke,
            **kwargs
        )

        if start_id:
            arrow.startBinding = {
                "elementId": start_id,
                "focus": 0,
                "gap": 5
            }
            # Update the source element's boundElements
            for elem in self.elements:
                if elem.id == start_id:
                    if elem.boundElements is None:
                        elem.boundElements = []
                    elem.boundElements.append({"id": arrow.id, "type": "arrow"})

        if end_id:
            arrow.endBinding = {
                "elementId": end_id,
                "focus": 0,
                "gap": 5
            }
            # Update the target element's boundElements
            for elem in self.elements:
                if elem.id == end_id:
                    if elem.boundElements is None:
                        elem.boundElements = []
                    elem.boundElements.append({"id": arrow.id, "type": "arrow"})

        self.elements.append(arrow)

        if label:
            # Add label at midpoint
            mid_x = x1 + (x2 - x1) / 2
            mid_y = y1 + (y2 - y1) / 2 - 20
            self.add_text(mid_x, mid_y, label, font_size=14)

        return arrow.id

    def add_line(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        stroke: str = "#1e1e1e",
        **kwargs
    ) -> str:
        """Add a line (arrow without arrowhead)"""
        x1, y1 = start
        x2, y2 = end

        line = ArrowElement(
            type="line",
            x=x1,
            y=y1,
            points=[[0, 0], [x2 - x1, y2 - y1]],
            strokeColor=stroke,
            endArrowhead=None,
            **kwargs
        )
        self.elements.append(line)
        return line.id

    def group(self, element_ids: List[str]) -> str:
        """Group elements together"""
        group_id = str(uuid.uuid4())[:8]
        for elem in self.elements:
            if elem.id in element_ids:
                elem.groupIds.append(group_id)
        return group_id

    def to_dict(self) -> Dict[str, Any]:
        """Export as Excalidraw-compatible dictionary"""
        return {
            "type": "excalidraw",
            "version": 2,
            "source": "https://excalidraw.com",
            "elements": [e.to_dict() for e in self.elements],
            "appState": self.app_state,
            "files": self.files
        }

    def to_json(self, indent: int = 2) -> str:
        """Export as JSON string"""
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: str):
        """Save to file"""
        with open(path, 'w') as f:
            f.write(self.to_json())


def parse_mermaid_flowchart(mermaid_text: str) -> ExcalidrawDocument:
    """
    Parse simple Mermaid flowchart syntax and convert to Excalidraw.

    Supported syntax:
        flowchart TD
        A[Rectangle] --> B[Rectangle]
        B --> C{Diamond}
        C -->|Yes| D[Rectangle]
        C -->|No| E[Rectangle]
        A((Circle))
    """
    doc = ExcalidrawDocument()
    nodes: Dict[str, Tuple[str, str, str]] = {}  # id -> (element_id, shape, text)
    edges: List[Tuple[str, str, str]] = []  # (from, to, label)

    lines = mermaid_text.strip().split('\n')

    # Skip header line
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip().startswith('flowchart') or line.strip().startswith('graph'):
            start_idx = i + 1
            break

    # Parse nodes and edges
    node_pattern = re.compile(r'(\w+)(\[.*?\]|\{.*?\}|\(\(.*?\)\)|\(.*?\))?')
    edge_pattern = re.compile(r'(\w+)\s*(-->|---)\s*(\|.*?\|)?\s*(\w+)')

    for line in lines[start_idx:]:
        line = line.strip()
        if not line or line.startswith('%'):
            continue

        # Check for edge
        edge_match = edge_pattern.search(line)
        if edge_match:
            from_id = edge_match.group(1)
            label = edge_match.group(3)
            to_id = edge_match.group(4)
            if label:
                label = label.strip('|')
            edges.append((from_id, to_id, label))

        # Extract nodes from the line
        for match in node_pattern.finditer(line):
            node_id = match.group(1)
            node_def = match.group(2) or ''

            if node_id in nodes:
                continue

            # Determine shape and text
            if node_def.startswith('((') and node_def.endswith('))'):
                shape = 'ellipse'
                text = node_def[2:-2]
            elif node_def.startswith('{') and node_def.endswith('}'):
                shape = 'diamond'
                text = node_def[1:-1]
            elif node_def.startswith('[') and node_def.endswith(']'):
                shape = 'rectangle'
                text = node_def[1:-1]
            elif node_def.startswith('(') and node_def.endswith(')'):
                shape = 'rectangle'  # rounded
                text = node_def[1:-1]
            else:
                shape = 'rectangle'
                text = node_id

            nodes[node_id] = (None, shape, text)

    # Layout nodes (simple grid layout)
    x, y = 100, 100
    col_width = 200
    row_height = 150
    cols = 3
    col = 0

    for node_id, (_, shape, text) in nodes.items():
        if shape == 'rectangle':
            elem_id = doc.add_rectangle(x, y, 150, 60, text=text, fill="#e3f2fd")
        elif shape == 'ellipse':
            elem_id = doc.add_ellipse(x, y, 120, 80, text=text, fill="#f3e5f5")
        elif shape == 'diamond':
            elem_id = doc.add_diamond(x, y, 120, 80, text=text, fill="#fff3e0")
        else:
            elem_id = doc.add_rectangle(x, y, 150, 60, text=text)

        nodes[node_id] = (elem_id, shape, text)

        col += 1
        if col >= cols:
            col = 0
            x = 100
            y += row_height
        else:
            x += col_width

    # Add edges
    for from_id, to_id, label in edges:
        if from_id in nodes and to_id in nodes:
            from_elem_id = nodes[from_id][0]
            to_elem_id = nodes[to_id][0]

            # Get element positions for arrow
            from_elem = next((e for e in doc.elements if e.id == from_elem_id), None)
            to_elem = next((e for e in doc.elements if e.id == to_elem_id), None)

            if from_elem and to_elem:
                start = (from_elem.x + from_elem.width / 2, from_elem.y + from_elem.height)
                end = (to_elem.x + to_elem.width / 2, to_elem.y)
                doc.add_arrow(start, end, from_elem_id, to_elem_id, label=label)

    return doc


def create_sample() -> ExcalidrawDocument:
    """Create a sample diagram"""
    doc = ExcalidrawDocument()

    # Title
    doc.add_text(300, 50, "Sample Excalidraw Diagram", font_size=28)

    # Shapes
    rect1 = doc.add_rectangle(100, 150, 150, 60, text="Start", fill="#e8f5e9")
    rect2 = doc.add_rectangle(100, 300, 150, 60, text="Process", fill="#e3f2fd")
    diamond = doc.add_diamond(350, 200, 120, 80, text="Decision", fill="#fff3e0")
    ellipse = doc.add_ellipse(500, 150, 100, 60, text="End", fill="#fce4ec")

    # Arrows
    doc.add_arrow(
        (175, 210), (175, 300),
        start_id=rect1, end_id=rect2
    )
    doc.add_arrow(
        (250, 180), (350, 220),
        start_id=rect1, end_id=diamond,
        label="check"
    )
    doc.add_arrow(
        (470, 230), (500, 180),
        start_id=diamond, end_id=ellipse,
        label="yes"
    )

    return doc


def load_spec(spec_path: str) -> ExcalidrawDocument:
    """
    Load diagram from JSON specification.

    Spec format:
    {
        "elements": [
            {"type": "rectangle", "x": 100, "y": 100, "width": 150, "height": 60, "text": "Box"},
            {"type": "arrow", "from": [100, 130], "to": [300, 130]}
        ]
    }
    """
    with open(spec_path) as f:
        spec = json.load(f)

    doc = ExcalidrawDocument()

    for elem in spec.get("elements", []):
        elem_type = elem.get("type")

        if elem_type == "rectangle":
            doc.add_rectangle(
                elem.get("x", 0),
                elem.get("y", 0),
                elem.get("width", 100),
                elem.get("height", 50),
                text=elem.get("text"),
                fill=elem.get("fill", "transparent"),
                stroke=elem.get("stroke", "#1e1e1e")
            )
        elif elem_type == "ellipse":
            doc.add_ellipse(
                elem.get("x", 0),
                elem.get("y", 0),
                elem.get("width", 100),
                elem.get("height", 100),
                text=elem.get("text"),
                fill=elem.get("fill", "transparent")
            )
        elif elem_type == "diamond":
            doc.add_diamond(
                elem.get("x", 0),
                elem.get("y", 0),
                elem.get("width", 100),
                elem.get("height", 100),
                text=elem.get("text"),
                fill=elem.get("fill", "transparent")
            )
        elif elem_type == "text":
            doc.add_text(
                elem.get("x", 0),
                elem.get("y", 0),
                elem.get("text", ""),
                font_size=elem.get("fontSize", 20)
            )
        elif elem_type == "arrow":
            doc.add_arrow(
                tuple(elem.get("from", [0, 0])),
                tuple(elem.get("to", [100, 0])),
                label=elem.get("label")
            )
        elif elem_type == "line":
            doc.add_line(
                tuple(elem.get("from", [0, 0])),
                tuple(elem.get("to", [100, 0]))
            )

    return doc


def main():
    parser = argparse.ArgumentParser(
        description="Generate Excalidraw diagrams programmatically"
    )
    parser.add_argument(
        "--spec",
        help="Path to JSON specification file"
    )
    parser.add_argument(
        "--mermaid",
        help="Path to Mermaid flowchart file"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Generate sample diagram"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output path for Excalidraw file"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output"
    )

    args = parser.parse_args()

    if args.sample:
        doc = create_sample()
    elif args.spec:
        doc = load_spec(args.spec)
    elif args.mermaid:
        with open(args.mermaid) as f:
            mermaid_text = f.read()
        doc = parse_mermaid_flowchart(mermaid_text)
    else:
        parser.error("Must specify --spec, --mermaid, or --sample")

    # Save or print
    if args.output == "-":
        print(doc.to_json(indent=2 if args.pretty else None))
    else:
        doc.save(args.output)
        print(f"Saved to {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
