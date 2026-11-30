# System diagrams

- [Use cases](use-cases.md): current Patient, Pharmacist and Administrator workflows; editable SVG and report PNG.
- [ER diagrams](domain-erd.md): domain and account/branch/allergy/audit views, with keys, cardinalities and schema notes. The `.mmd` files are editable Mermaid sources; SVG and PNG exports are included.
- [Core ER view](core-erd.svg): six central entities in a readable report layout; arrows point from the child FK to its parent PK. Refer to the full ER views for omitted entities and relationships.
- [Architecture](architecture.svg): React, Django, PostgreSQL and managed authentication; PNG export included.

Diagrams were checked against the source on 30 November 2026. Keep sources and image exports together when updating the schema or behavior.

## Re-export

Install Node 24 and a local Chromium browser, then from the repository root:

```powershell
$env:PUPPETEER_SKIP_DOWNLOAD='true'
npm install --prefix .build/diagrams @mermaid-js/mermaid-cli@12.2.0
$env:DIAGRAM_BROWSER='C:\path\to\chrome.exe'
node .build/diagrams/node_modules/@mermaid-js/mermaid-cli/src/cli.js -i docs/diagrams/domain-erd.mmd -o docs/diagrams/domain-erd.svg -p .build/diagrams/browser.json --no-font-embed
node .build/diagrams/node_modules/@mermaid-js/mermaid-cli/src/cli.js -i docs/diagrams/accounts-erd.mmd -o docs/diagrams/accounts-erd.svg -p .build/diagrams/browser.json --no-font-embed
```

Set `executablePath` in the local `.build/diagrams/browser.json` to an installed Chromium executable. The use-case, core ER and architecture SVGs are directly editable vector sources. Export matching PNGs after an edit and review the report layout. Build dependencies remain ignored in `.build/`.
