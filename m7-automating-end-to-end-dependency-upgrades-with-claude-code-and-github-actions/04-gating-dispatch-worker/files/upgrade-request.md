### Package name

winston

### Target version

3

### Breaking-change notes

winston 3 removes new winston.Logger in favor of winston.createLogger. winston 3 ships its own TypeScript types, so src/winston.d.ts can go.

### Acceptance checks

npm run lint, npm run typecheck and npm test pass. npm test takes more than five minutes, so run it in the foreground with a 10-minute timeout and wait for its result before opening the pull request.
