---
name: excalidraw
description: "Generate Excalidraw diagrams programmatically. Create flowcharts, architecture diagrams, and visual designs from JSON specs or Mermaid syntax. Use for visual planning and documentation."
license: MIT
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
---

# Excalidraw - Programmatic Diagram Generation

## Purpose

Create visual diagrams programmatically for:
- Architecture documentation
- Flowcharts and decision trees
- Interface mockups
- Visual planning
- System diagrams

Outputs `.excalidraw` JSON files that can be opened in:
- Excalidraw.com
- Obsidian (with Excalidraw plugin)
- VS Code (with Excalidraw extension)

## Quick Reference

```bash
# Generate sample diagram
~/.claude/skills/excalidraw/scripts/generate-excalidraw.py \
    --sample \
    -o ~/Obsidian/Datasphere/Diagrams/sample.excalidraw

# From Mermaid flowchart
~/.claude/skills/excalidraw/scripts/generate-excalidraw.py \
    --mermaid flowchart.md \
    -o diagram.excalidraw

# From JSON spec
~/.claude/skills/excalidraw/scripts/generate-excalidraw.py \
    --spec spec.json \
    -o diagram.excalidraw

# Output to stdout
~/.claude/skills/excalidraw/scripts/generate-excalidraw.py \
    --sample \
    -o - --pretty
```

## Mermaid Support

Convert Mermaid flowcharts to Excalidraw:

```mermaid
flowchart TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E((End))
    D --> E
```

**Supported shapes:**
- `[text]` - Rectangle
- `{text}` - Diamond
- `((text))` - Circle/Ellipse
- `(text)` - Rounded rectangle

**Supported connections:**
- `-->` - Arrow
- `-->|label|` - Arrow with label

## JSON Spec Format

Create diagrams from JSON specifications:

```json
{
  "elements": [
    {
      "type": "rectangle",
      "x": 100,
      "y": 100,
      "width": 150,
      "height": 60,
      "text": "Start",
      "fill": "#e8f5e9"
    },
    {
      "type": "diamond",
      "x": 100,
      "y": 200,
      "width": 120,
      "height": 80,
      "text": "Decision?",
      "fill": "#fff3e0"
    },
    {
      "type": "arrow",
      "from": [175, 160],
      "to": [160, 200],
      "label": "check"
    },
    {
      "type": "text",
      "x": 50,
      "y": 50,
      "text": "My Diagram",
      "fontSize": 24
    }
  ]
}
```

## Element Types

| Type | Properties | Description |
|------|------------|-------------|
| `rectangle` | x, y, width, height, text, fill, stroke, rounded | Rectangle shape |
| `ellipse` | x, y, width, height, text, fill, stroke | Circle/ellipse |
| `diamond` | x, y, width, height, text, fill, stroke | Diamond/decision |
| `text` | x, y, text, fontSize, color | Standalone text |
| `arrow` | from, to, label, stroke | Arrow between points |
| `line` | from, to, stroke | Line without arrowhead |

## Color Palette

Suggested Material Design colors for consistent diagrams:

| Purpose | Color | Hex |
|---------|-------|-----|
| Success/Start | Light Green | #e8f5e9 |
| Process | Light Blue | #e3f2fd |
| Decision | Light Orange | #fff3e0 |
| End/Error | Light Pink | #fce4ec |
| Info | Light Purple | #f3e5f5 |
| Warning | Light Amber | #fff8e1 |

## Integration with Obsidian

The Excalidraw plugin for Obsidian can open `.excalidraw` files directly:

```bash
# Generate and save to Datasphere
~/.claude/skills/excalidraw/scripts/generate-excalidraw.py \
    --spec /tmp/diagram-spec.json \
    -o ~/Documents/Datasphere/Diagrams/architecture.excalidraw

# Copy to bishop via SCP if needed
scp diagram.excalidraw bishop:'C:/Users/josh/Documents/Datasphere/Diagrams/'
```

## Use Cases

### Architecture Diagrams

```json
{
  "elements": [
    {"type": "rectangle", "x": 50, "y": 50, "width": 200, "height": 80, "text": "Frontend", "fill": "#e3f2fd"},
    {"type": "rectangle", "x": 50, "y": 200, "width": 200, "height": 80, "text": "API Layer", "fill": "#fff3e0"},
    {"type": "rectangle", "x": 50, "y": 350, "width": 200, "height": 80, "text": "Database", "fill": "#f3e5f5"},
    {"type": "arrow", "from": [150, 130], "to": [150, 200]},
    {"type": "arrow", "from": [150, 280], "to": [150, 350]}
  ]
}
```

### Decision Flowcharts

Use Mermaid syntax for quick flowcharts:

```mermaid
flowchart TD
    Start[User Request] --> Auth{Authenticated?}
    Auth -->|Yes| Process[Process Request]
    Auth -->|No| Login[Show Login]
    Process --> Response[Send Response]
    Login --> Auth
```

### Visual Planning

Create mockups for interface planning by combining rectangles and text.

## Python API

For programmatic generation, import the module directly:

```python
from generate_excalidraw import ExcalidrawDocument

doc = ExcalidrawDocument()

# Add elements
box1 = doc.add_rectangle(100, 100, 150, 60, text="Step 1", fill="#e3f2fd")
box2 = doc.add_rectangle(100, 200, 150, 60, text="Step 2", fill="#e3f2fd")

# Connect with arrow
doc.add_arrow((175, 160), (175, 200), start_id=box1, end_id=box2)

# Save
doc.save("workflow.excalidraw")
```

## Limitations

- Text sizing is approximate (based on character count)
- Auto-layout for Mermaid uses simple grid placement
- No support for freehand drawing or images
- Arrow routing is direct (no path finding)

## Related Skills

- **obsidian** - Vault management (Excalidraw files can be stored in Obsidian)
- **skippy-core** - Visual planning for projects
