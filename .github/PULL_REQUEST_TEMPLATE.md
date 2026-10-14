## Type

<!-- one: new feat | refactor | fix | chore -->

- [ ] New feature / Refactor / Bug fix / Chore

## Summary

<!-- One short paragraph: what this PR does and why. -->

## Changelog

<!-- Human-readable, one verb-leading bullet per line. No implementation detail. -->

- Added ...
- Fixed ...

## Migration / Env

<!-- Schema, env vars, or infra changes required. Write "None" if not applicable. -->

- [ ] SQLite schema change (api/callqa_api/db/schema.sql)
- [ ] Rubric change (rubrics/), which needs `npm run calibrate` before scores are compared
- [ ] New or renamed env vars (document in `.env.example`)
- [ ] None

Notes: ...

## Privacy

<!-- Anything that changes what is redacted, stored, logged or sent to a provider. Write "None" if not applicable. -->

- None

## Version

- [ ] Root `package.json` version bumped: `0.0.0` -> `0.0.0`

## Verification

- [ ] `npm run check` passes (Ruff, text rules, Biome, mypy, tsc)
- [ ] `npm run test` passes
- [ ] `npm run build` passes

## Follow-up

<!-- Anything intentionally out of scope. Write "None" if not applicable. -->
