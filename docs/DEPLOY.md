# Deployment — GitHub Pages & PyPI

Two one-time setups turn the repo into a live site + an auto-publishing
package feed. The workflows are already committed; you only flip the switches
below once.

## 1. Landing page → GitHub Pages

The workflow `deploy-pages.yml` ships `site/index.html` to
`https://apc9nine.github.io/forgekit/` on every push to `main`.

**One-time setup (one click):**

1. Open https://github.com/apc9nine/forgekit/settings/pages
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Done — the next push (or the already-run workflow) deploys it.

You can re-run it anytime from the **Actions** tab → `deploy-pages` →
**Run workflow**.

## 2. Packages → PyPI

The workflow `publish-pypi.yml` builds and publishes all three packages
(`forgekit-pdfforge`, `forgekit-tidyfold`, `forgekit-pixsqueeze`) whenever you
push a `v*` tag. It self-skips until the token secret exists.

**One-time setup:**

1. Create an account at https://pypi.org (if you haven't).
2. Create an API token: https://pypi.org/manage/account/token/
   - Scope: **Entire account** (simplest) or limit to the three project names.
3. In GitHub: https://github.com/apc9nine/forgekit/settings/secrets/actions
   → **New repository secret**
   - Name: `PYPI_API_TOKEN`
   - Value: paste `pypi-...`
4. Push a tag (`git tag v1.0.0 && git push origin v1.0.0`) — or run
   `publish-pypi` manually from the Actions tab.

### Alternative: Trusted Publishing (no token)

If you'd rather not store a token, PyPI supports OpenID Connect:

1. Add the repo as a "pending publisher" at
   https://pypi.org/manage/account/publishing/ with:
   - Project name: each of the three `forgekit-*` names
   - Owner: `apc9nine`, Repository: `forgekit`, Workflow: `publish-pypi.yml`
2. Add `permissions: id-token: write` to the publish job and drop the token
   step — the `pypa/gh-action-pypi-publish` action will authenticate via OIDC.

## Cutting a full release (all at once)

```bash
git.exe tag v1.0.0
git.exe push origin v1.0.0
```

This triggers **three** workflows in parallel:
- `build-release` — Windows `.exe` files + checksums → GitHub Release
- `publish-pypi` — wheels/sdist → PyPI (once the token secret exists)
- `deploy-pages` — (on `main` pushes) landing page refresh
