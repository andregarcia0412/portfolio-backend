# Plate Identifier (Identificador de Placas)

## Quick facts

- **What it is:** a small web app that tells you which Brazilian state issued a vehicle license plate, based on the plate's letters.
- **Author:** André Paiva Garcia — developed solo.
- **Context:** university coursework.
- **Started:** May 2026.
- **Type:** single-page frontend application (no backend).
- **Main technologies:** React 19, TypeScript, Vite 8, Tailwind CSS 4, React Compiler.
- **Live demo:** https://identificador-placas.vercel.app
- **Repository:** https://github.com/andregarcia0412/identificador-placas

## Summary

In Brazil, vehicle plates in the Mercosul format look like `ABC1D23`: three letters, a digit, a letter and two digits. The first three letters (the prefix) were distributed to each state in alphabetical blocks. Plate Identifier lets the user type a plate and answers which state it belongs to. It covers three states: **Mato Grosso (MT)**, **Mato Grosso do Sul (MS)** and **Tocantins (TO)**. The interface text is in Portuguese.

## How it works

### Prefix ranges instead of a list of prefixes

Because plate prefixes were assigned to states in alphabetical blocks, each state is stored as a short list of **ranges** with a start and an end prefix (for example `JXZ` to `KAU`), instead of a long list of every possible prefix. Finding the state of a plate means checking whether its prefix falls inside one of a state's ranges. The ranges live in `src/constants/plates.ts`.

### Search

1. The user types the plate into the input field.
2. The input is validated with the regular expression `^[A-Z]{3}[0-9][A-Z][0-9]{2}$` and a maximum length of 7, and the search button only becomes active when the plate has a valid Mercosul format.
3. The app checks the plate prefix against the ranges of MT, MS and TO and shows the result: the state's name and abbreviation, or a "not found" message.

### Counting the possible plates

The project also includes a utility (`src/utils/totalPlates.ts`) that calculates how many plates are theoretically possible for each state. It converts each 3-letter prefix into a base-26 number (A = 0 ... Z = 25), counts how many prefixes each state's ranges contain, and multiplies that by the number of combinations of the rest of the plate (10 × 26 × 10 × 10 = 26,000 per prefix).

### UI state and components

- The screen state is modelled with a TypeScript **discriminated union**: `idle`, `found` (with the region) or `not_found`. This makes invalid combinations impossible to represent.
- The main `App` component holds all the state; `Button`, `Card`, `Input` and `ResultCard` are simple presentational components.
- The result card plays an entry animation every time a search runs. This is done by changing the component's React `key`, which forces React to recreate it and replay the CSS animation even when the result text is the same.
- The **React Compiler** handles memoisation automatically, so the code does not need `useMemo` or `useCallback`.
- Styling uses Tailwind CSS 4, configured directly in CSS with the `@theme` directive.

## Skills demonstrated

React 19 with TypeScript, modelling UI state with discriminated unions, input validation with regular expressions, range-based lookup and simple combinatorics, Tailwind CSS 4, the React Compiler, and deploying a frontend on Vercel.

## Links

- Live demo: https://identificador-placas.vercel.app
- Repository: https://github.com/andregarcia0412/identificador-placas
