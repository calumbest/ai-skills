# Google Sheets via gws

## Reading

```bash
gws sheets spreadsheets values get --params '{"spreadsheetId":"<id>","range":"Sheet1!A1:H30"}' 2>/dev/null
```

- **A range without a tab prefix reads the FIRST tab, but shared Sheet URLs point at a specific tab via `gid=`.** Before reading cells from a shared link, resolve the gid to its tab title and prefix the range with it. The default tab can return plausible-looking wrong numbers at the same cell addresses.

```bash
gws sheets spreadsheets get --params '{"spreadsheetId":"<id>","fields":"sheets.properties(sheetId,title)"}'
# Match sheetId to the URL's gid=, then use "That Tab Name!A1:H30"
```

- Request only the range you need; whole-sheet reads waste context and can exceed output limits.

## Writing

Append rows:

```bash
gws sheets +append --spreadsheet <id> --values 'col1,col2'            # one simple row
gws sheets +append --spreadsheet <id> --json-values '[["a","b"],["c","d"]]'  # multi-row / typed
```

`+append` is a helper with its own flags — it does NOT accept `--params` or `--json`. For full control (target tab, valueInputOption), use the raw API method: `gws sheets spreadsheets values append --params '{"spreadsheetId":"<id>","range":"Sheet1","valueInputOption":"USER_ENTERED"}' --json '{"values":[["a","b"]]}'`.

- **Before overwriting cells that display `#REF!`, `-`, or calculated values, read the FORMULA view first** (`valueRenderOption: "FORMULA"`). Cells that look empty or broken may be `IMPORTRANGE` targets or array-formula spill zones; writing into them breaks the formula upstream.
- Read the current values back after a write to confirm placement (off-by-one range errors write to the wrong rows silently).
