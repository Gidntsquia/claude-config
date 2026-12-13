# Spec: A recipe box that imports recipes from links, plans a week of dinners and builds the shopping list

## Ask
- First message: "I want one place for my recipes: paste a link and it keeps the recipe, then it plans my dinners for the week and makes the shopping list."
- Who uses it: Just me, on my laptop
- How you'd tell it's right: The shopping list matches what the five dinners need, nothing missing, nothing twice
- Import from: Any recipe page with schema.org Recipe data
- Week plan: Five dinners, no recipe twice in a week
- Phases: Change the phases: stop after Keep recipes so I can try importing

## What to build
"I want one place for my recipes: paste a link and it keeps the recipe, then it plans my dinners for the week and makes the shopping list." The purpose, in the user's words: one place for recipes that also plans the week and makes the list.

## Done when
1. The user pastes a recipe link and sees the recipe's title, ingredients and steps saved in the box (R1–R3).
2. The user opens "This week" and sees five different dinners from the box (R4–R5).
3. The user opens "Shopping list" and sees each ingredient of the five dinners once, with amounts added up (R6–R7).

## Facts
Research ran after round 2 (the import rests on a page format), tier `external`.
- Recipe pages carry their data as schema.org `Recipe` JSON-LD in a `<script type="application/ld+json">` tag — https://schema.org/Recipe — 14:05 ET.
- Ingredient amounts are free text in `recipeIngredient` (for example "2 cups flour"); how to parse them is phase 3's alone, on its Research line.

## Requirements
Parts from: "paste a link and it keeps the recipe, then it plans my dinners for the week and makes the shopping list"
A. Keeping recipes: serves done-check 1
1. (user, "Any recipe page with schema.org Recipe data") Pasting a link saves the page's Recipe title, ingredients and steps; a page without Recipe data shows "No recipe found on this page".
2. (default) The box lists saved recipes by title, newest first, and opens one to show its ingredients and steps.
3. (default) Recipes are kept in a SQLite file in the app folder and are there after a restart.
B. Planning the week: serves done-check 2
4. (user, "Five dinners, no recipe twice in a week") "This week" shows five dinners, Monday to Friday, picked from the box with no recipe twice.
5. (default) "Swap" on a day replaces that dinner with another recipe not already in the week.
C. Shopping list: serves done-check 3
6. (user, "The shopping list matches what the five dinners need") The list shows every ingredient of the week's five dinners once.
7. (default) Amounts of the same ingredient in the same unit are added up ("1 cup + 2 cups milk" shows "3 cups milk"); amounts in different units are listed side by side.

## Phases
Built in this order, one worker session per phase. The Ask, What to build and Done when above hold for every phase.

### Phase 1: Keep recipes
- Serves: done-check 1
- Requirements: 1-3
- Ends with: a pasted link shows up in the box as a saved recipe, and is still there after a restart.
- Checkpoint: `bun test import` passes on the three saved pages in `test/pages/`, and `bun test restart` saves one into a fresh `tmp/box-check.sqlite`, restarts the app on it and finds it there.
- Stop for a look: yes

### Phase 2: Plan the week
- Serves: done-check 2
- Requirements: 4-5
- Ends with: "This week" shows five different dinners and Swap replaces one.
- Checkpoint: `bun test week` passes, including a box of exactly five recipes.

### Phase 3: Shopping list
- Serves: done-check 1, 2, 3
- Requirements: 6-7
- Ends with: the shopping list for the week adds up amounts and lists each ingredient once.
- Checkpoint: `bun test` passes (every earlier phase's tests too); the list for the sample week reads as in `test/pages/week.txt`.
- Research: plans/research/phase-3-amounts.md "## Parsing amounts"

## Constraints
Bun, React + TypeScript + Vite + Tailwind + shadcn/ui; SQLite through `bun:sqlite`.

## Acceptance criteria
- [ ] Done 1 / R1: pasting each link in `test/pages/` saves its title, ingredients and steps; a page with no Recipe data shows the message.
- [ ] Done 1 / R2–R3: the box lists the saved recipes newest first, and after a restart they are still there.
- [ ] Done 2 / R4–R5 (user): "This week" shows five different dinners; Swap changes one day only.
- [ ] Done 3 / R6–R7 (user): the shopping list shows each ingredient once with amounts added up.
