# Code

Code appears on a page only when a contract must be agreed: a new public signature, type, schema
or config shape the reader has to accept. Never an implementation, never a diff; at most ~15 lines.

```html
<script type="text/x-code" data-file="src/reports/export.ts" data-start="1"
  data-notes='[{"lines":"1","label":"Kontrakt","note":"strumień wierszy, nie tablica"}]'>
export function streamCsv(rows: AsyncIterable<Row>, out: Writable): Promise<void>
</script>
```

- Raw code, no escaping, except that `</script>` is written `<\/script>` and `<!--` is `<\!--`.
- `data-notes` is a JSON array in single quotes; `lines` is `"12"`, `"12-18"` or `"3,7-9"`,
  counted from `data-start`. Optional: `data-lang`, `data-title`, `data-summary`.
