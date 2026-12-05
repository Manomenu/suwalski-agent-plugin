# Diagram (Mermaid)

The source is written raw inside the script tag: no HTML escaping.

```html
<script type="text/x-mermaid" data-caption="Przepływ eksportu">
stateDiagram-v2
  [*] --> Czeka
  Czeka --> Generuje: klik „Eksportuj”
  Generuje --> Gotowy
  Generuje --> Mail: ponad 100 000 wierszy
</script>
```

- Pick the type by the question it answers: `stateDiagram-v2` (states), `sequenceDiagram` (who
  calls whom), `flowchart` (structure, data flow), `erDiagram` (data model).
- Short labels, real names.
