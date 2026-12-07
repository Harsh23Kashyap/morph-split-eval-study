# website

Vite and TypeScript site for this study. build/project_data.py writes public/data.json from validated results only; build/check_projection.py compares dist/data.json back to claims.json and results/; tools/check_export.py accepts an exported draw slip only if it matches data.json.

```
npm ci
npm run build
npm run check
npm run preview
```

SITE_BASE sets the base path at build time (default ./). UI-SPEC.md holds the design spec.
