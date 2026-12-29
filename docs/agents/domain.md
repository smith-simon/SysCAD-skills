# Domain Docs

How the engineering skills should consume this repo's domain documentation.

## Before exploring, read these

- `GLOSSARY.md` at the repo root, if it exists
- `docs/adr/`, read ADRs that touch the area being worked on

If these files do not exist, proceed silently. Do not flag their absence or suggest creating them upfront. The `/domain-modeling` skill creates domain documentation when terms or decisions get resolved.

## File structure

Single-context repository:

```text
/
├── GLOSSARY.md
├── docs/
│   └── adr/
└── src/
```

## Use the glossary's vocabulary

Use the terms defined in `GLOSSARY.md` in issue titles, proposals, hypotheses, and test names. Do not introduce synonyms when the glossary avoids them.

If a needed concept is absent, note it for `/domain-modeling` rather than silently inventing project language.

## Flag ADR conflicts

If an output contradicts an existing ADR, surface that contradiction explicitly rather than silently overriding the decision.
