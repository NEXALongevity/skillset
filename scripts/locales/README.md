# Website translations

The five editions in `skills.<language>.json` are concise reading copies of each Skill and its fictional examples. The original `skills/<slug>/SKILL.md` and example files remain the source for agents. A website translation carries no separate medical approval. Keep the review scope, attribution, evidence limits and safety boundaries in sync with the source.

Each file maps every published slug to an array in this order.

1. Title
2. Card and page introduction
3. When to use
4. Inputs
5. Ordered list of steps
6. Output
7. Boundaries
8. List of examples, each containing a title, input and output in source order

Update all five copies when changing the source. The builder extracts machine field names from the original Markdown. Raw JSON, tool names, commands and user input keep their original values. Hospitals use their published international names outside Chinese.

Use `site.psv` for shared labels. The header identifies the locale of each column. Page-specific labels also live in `i18n_data.py`, `guide_i18n.py`, `playground_i18n.py` and `trace_i18n.py`. Prefer `label(key)` when adding text to the site generator. Use `t(key)` for interactive views and rerender on `nexa:lang` without repeating network requests.

Run from the repository root.

```sh
python3 scripts/build_site.py
python3 -m unittest discover -s tests
```

Check a deep link with `?lang=en`, switch through the full menu, expand examples, navigate to a second page, then reload. Check Arabic layout direction and the mobile hospital table. Commit the regenerated site with the source changes.
