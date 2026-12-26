# invoice-api

## Test commands
- `npm test` runs the unit tests.
- `npm run test:integration` runs the integration tests against real invoice fixtures.

Run both before you push a change.

## Boundaries
- `src/utils/` holds money helpers shared by billing, discounts and refunds. Leave it unchanged unless the issue names the file.
