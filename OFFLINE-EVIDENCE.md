# ShadowDock Evidence Review

A small, standalone, offline utility for validating and summarizing structured
diagnostic observations. It is an initial independent source module, **not** the
complete ShadowDock Windows administration application.

## Run

Python 3.9+; no third-party packages.

```sh
python evidence_review.py synthetic-evidence.json
python -m unittest discover -v
```

The version-1 JSON contract has exactly two top-level fields: integer `schema`
(equal to 1) and nonempty `records`. Each record has exactly these fields:

- `id`: a unique 1–40 character ASCII identifier, consisting of letters, digits,
  underscores or hyphens; must start with an alphanumeric character. IDs are
  compared case-insensitively.
- `kind`: one of `availability`, `configuration`, `integrity`.
- `status`: one of `pass`, `fail`, `unknown`.

The input must be a regular local file containing UTF-8 JSON, at most 256 KiB and 1,000 records. Duplicate JSON
keys and ambiguous IDs are rejected, rather than silently overwritten. No other
fields are accepted. Output is deterministic JSON counts by kind and status
with totals, without record IDs or the input path. Exit code 0 means the schema
was accepted; 2 means invalid input or an unreadable file. It is not a verdict
on operational health or evidence authenticity.

Only supply local files you are authorized to review. This tool neither collects
evidence nor contacts endpoints, and it does not change the file. It does not
verify signatures, timestamps or the truth of records. Real systems and Windows
runtime acceptance are outside this module's scope.

Original implementation intended for Apache-2.0 licensing; no third-party code
or binaries are bundled.
