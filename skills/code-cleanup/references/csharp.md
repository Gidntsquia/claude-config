# C#: practices, tools, proof

## Rules

From https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions :

1. Catch only what can be handled here; no bare `Exception` without a filter.
2. `using` in place of a `try`/`finally` that only disposes.
3. `async`/`await` for input and output.
4. `var` only when the type is plain from the right-hand side.
5. Language keywords (`string`, `int`), not `String`, `Int32`.
6. Comments on their own line; XML comments on public members.

From https://github.com/dotnet/runtime/blob/main/docs/coding-guidelines/coding-style.md :

7. Visibility is written out; `readonly` where possible.
8. Internal and private types are `static` or `sealed` unless something derives from them.
9. `nameof(...)` in place of a string.
10. A file with its own consistent style keeps it.

And: rethrow with `throw;`, not `throw ex;`, which loses where it came from.
https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca2200

Not mechanically: LINQ rewrites (`IQueryable` to `IEnumerable` changes how a query runs); sealing, renaming or removing what
reflection, dependency injection, serialisation or a game engine reaches by name; XML comments on everything.

## Tools

The .NET SDK is needed for all but the last; `dotnet tool exec <package>` runs a tool without installing it.

| Command | Finds |
|---|---|
| `dotnet format --verify-no-changes --severity warn` | layout and style |
| build with `EnforceCodeStyleInBuild=true` and `.editorconfig` raising IDE0005, IDE0051, IDE0052, IDE0060, CA1031, CA1502 to warning | unused code, broad catches, big functions |
| `roslynator find-symbol <solution> --unused` (without `--remove`) | unused symbols |
| `npx jscpd --format csharp .` | duplicates |

https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview

## Proof

Build before and after and compare the output of `ilspycmd -il` (https://github.com/icsharpcode/ILSpy), then run the tests. The DLLs
themselves may differ after a comment edit: a deterministic build promises the same bytes only for the same source files.
https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/compiler-options/code-generation#deterministic

## Only a reader finds

`catch (Exception ex) { _logger.LogError(ex, "failed"); return null; }`; an `IFooService` with one `FooService` that only forwards to
a repository; `if (x == null)` on a private parameter that is never null.
