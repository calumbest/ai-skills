# Google Drive via gws

## Searching and listing

```bash
gws drive files list --params '{"q":"name contains '\''foo'\''","pageSize":20}' 2>/dev/null
```

- The `q` syntax is the Drive API query language (`name contains`, `mimeType =`, `modifiedTime >`, `'<folderId>' in parents`). Single quotes inside `q` need the `'\''` shell escape shown above, or build the command in Python.
- Use `fields` to trim the response, e.g. `"fields":"files(id,name,mimeType,modifiedTime,webViewLink)"`.

## Exporting Google-native files

```bash
gws drive files export --params '{"fileId":"<id>","mimeType":"text/plain"}'
```

- **The exported content goes to a file in the working directory; stdout gets only a status JSON.** Redirecting stdout captures the status, not the document.
- **The filename is not fixed.** The extension follows the requested mimeType (`text/plain` → `download.txt`). Read the real name from the status JSON's `saved_file` field and `mv -f "$saved_file" <dest>`; never hardcode `download.bin`.
- This is the cheapest way to read a long Doc when you don't need structure (tabs, tables, indices).

## Uploading

```bash
gws drive +upload /path/to/file.pdf --name 'file.pdf' --parent <FOLDER_ID>
```

`+upload` is a helper with its own flags (file is a positional argument; `--name` and `--parent` optional). It does NOT accept `--params` or `--json` — passing them errors.

To create a Google Doc from content, do NOT upload or use `gws drive files create`; use `gws docs documents create` (see `docs.md`).

## The Drive desktop mount (`~/Library/CloudStorage/GoogleDrive-*`)

If the machine has Google Drive for desktop, files are also readable at that mount. Its FUSE layer breaks tools that work everywhere else:

- **`find -newermt` is unreliable there.** It silently returns nothing for files that exist with matching mtimes. Judge recency with `ls -t` or per-file `stat`; never report a file as absent from a `find` result on that mount.
- **Multithreaded multi-column parquet reads flake there** (`Couldn't deserialize thrift` errors, even segfaults) on files that are intact. Check `ParquetFile(path).metadata` and a single-column read before concluding corruption; read column-by-column with `use_threads=False`.
- General rule: on that mount, a failed read is evidence about the reader, not the file. Verify before reporting a file missing or corrupt.
