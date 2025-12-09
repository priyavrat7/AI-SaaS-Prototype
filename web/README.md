## Mixing guidance UI

This Next.js 14 App Router project captures experiment inputs and calls the FastAPI backend so reviewers can see the same JSON they would inspect in Postman.

### Commands

```bash
# Add Node.js to PATH (adjust path for your system)
# Apple Silicon Mac: /opt/homebrew/opt/node@20/bin
# Intel Mac: /usr/local/opt/node@20/bin
export PATH="/opt/homebrew/opt/node@20/bin:$PATH"

# From project root
cd web
pnpm install     # first run only
pnpm dev         # http://localhost:3000
pnpm lint        # ESLint + TypeScript checks
```

### Environment variables

Create `web/.env.local` (never commit) to tell the UI where the API lives:

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

### Workflow

1. Fill the form (operator, ratios, temperature, notes).
2. Submit → the UI calls `POST /experiments`.
3. It then chains `POST /experiments/{id}/suggestions`.
4. Both JSON responses render in the right-hand column so we can demo the vertical slice without bouncing to Postman.

All client logic lives in `src/app/page.tsx`. Tailwind tokens live in `src/app/globals.css`. See `ImplementationGuide/FrontEnd/ReadMe.md` for deeper context.
