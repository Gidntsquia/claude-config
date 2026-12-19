# GDScript (Godot 4): practices, tools, proof

## Rules

From https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html :

1. One statement a line; the ternary is the exception.
2. `snake_case` files, functions and variables; `PascalCase` classes and nodes; `CONSTANT_CASE` constants.
3. A leading `_` on private members and overridable methods.
4. Signals in the past tense.
5. Order: signals, enums, constants, exports, variables, `@onready`, then methods.
6. No member variable that only one method uses.
7. Locals next to their first use.
8. `:=` when the type is plain on that line; otherwise the type is written.
9. `and`, `or`, `not`; no needless parentheses.
10. Comments on their own line.

And: nothing with a side effect inside `assert`, which a release build skips.
https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html

Not mechanically: renaming exported variables, nodes, signals or handlers, because `.tscn` files and string calls use the names;
reordering variables whose first values depend on each other; removing a callback's unused parameter (give it a leading `_`); typing
everything at once.

## Tools

| Command | Finds |
|---|---|
| `uvx --from "gdtoolkit==4.*" gdlint .` | unused arguments and variables, too many returns or arguments |
| `uvx --from "gdtoolkit==4.*" gdradon cc .` | where the big functions are |
| `uvx --from "gdtoolkit==4.*" gdformat --check .` | layout |
| `npx jscpd --format gdscript .` | duplicates |
| the project settings `debug/gdscript/warnings/*`: `untyped_declaration`, `unsafe_method_access`, `return_value_discarded` | unchecked results, when the game is opened |

https://github.com/Scony/godot-gdscript-toolkit . No tool finds unused functions across a project: search `.gd`, `.tscn` and `.tres`
for each name.

## Proof

`uvx --from "gdtoolkit==4.*" gdparse -p <file>` before and after, without the line that names the file: equal after a comment or
layout change. Then `godot --headless --path . --import`, `godot --headless --check-only --script <file>` and a run with
`--quit-after <frames>`. https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html

## Only a reader finds

`if file == null: return` without `FileAccess.get_open_error()`; an autoload that only re-emits another node's signal;
`if $Sprite != null`, where `$` already reports a missing node.
