# Front-End Implementation Guide

This guide captures everything needed to stand up and iterate on the Next.js web slice that talks to the FastAPI backend.

---

## 1. Prerequisites

```bash
brew install node@20

# Add Node.js to PATH (run from project root)
# Apple Silicon Mac: /opt/homebrew/opt/node@20/bin
# Intel Mac: /usr/local/opt/node@20/bin
export PATH="/opt/homebrew/opt/node@20/bin:$PATH"

node -v
corepack enable
```

Notes:
- Node 20 is kept keg-only by Homebrew. Exporting the PATH per-shell (or adding it to `~/.zshrc`) ensures `node`, `pnpm`, and `next` resolve correctly.
- Corepack ships with Node 20 and enables the pinned pnpm version declared in the project.
- **Path note:** `/opt/homebrew/` is for Apple Silicon Macs. For Intel Macs, use `/usr/local/opt/node@20/bin`.
- All commands should be run from the **project root directory**.

---

## 2. Scaffold (already done, kept here for reproducibility)

```bash
# Run from project root directory
export PATH="/opt/homebrew/opt/node@20/bin:$PATH"

printf 'n\n' | pnpm create next-app@latest web \
  --ts \
  --app \
  --eslint \
  --tailwind \
  --src-dir \
  --import-alias "@/*" \
  --use-pnpm
```

Why the `printf 'n\n'`? The current Next CLI prompts for enabling React Compiler. We stick with “No” for maximum compatibility.

---

## 3. Environment variables

Create `web/.env.local` (never committed) to switch between local API instances or future cloud URLs:

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

If the variable is missing, the UI falls back to `http://localhost:8000`, so the page still works out of the box during local demos.

---

## 4. Useful scripts

All commands assume the PATH export from step 1.

```bash
# Install deps whenever package.json / lockfile changes
cd web && pnpm install

# Run the app on http://localhost:3000
cd web && pnpm dev

# Type and lint checks (CI parity)
cd web && pnpm lint

# Production build preview
cd web && pnpm build && pnpm start
```

---

## 5. What the UI does

1. Collects operator, ratios, temperature, and notes.
2. Calls `POST /experiments` on the FastAPI service.
3. Immediately reuses the same payload with `POST /experiments/{id}/suggestions`.
4. Streams both JSON responses to the right-hand panel so reviewers can verify the vertical slice without Postman.

The file to tweak is `web/src/app/page.tsx` (client component). Tailwind styles live in `web/src/app/globals.css`.