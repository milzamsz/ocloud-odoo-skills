# Sharing the page

The built folder is static: `index.html`, `process.js`, optional `media.js`, screenshots, and video.

Before publishing anything, ask the user:

- the host and the account it belongs to;
- whether access must be restricted, and how (identity-based access is preferred over a shared password);
- whether the screenshots or video contain client data. If they do, the page must not be public.

Pattern for a static host with a shared password and a large video (example: Cloudflare Pages):

- A middleware function checks a password held as a host secret and sets an HttpOnly, Secure cookie. It also sends `X-Robots-Tag: noindex`, and every file, the video included, sits behind it.
- Static hosts cap the size of a single file (Cloudflare Pages: 25 MiB). Keep the video in private object storage (for example R2) and stream it through a function that honours HTTP Range requests, so seeking works. Point `_video.src` in `media.js` at that function's path.
- Deploy with the host's CLI and record the project name, account, and how to rotate the password, in the delivery note but not in the skill or the page.

Setting up such a project:

- On Cloudflare Pages, create the project with a minimal body (name and production branch), then add the storage binding with a project edit. A create call that already carries deployment configs has failed with a server error.
- The user types the shared password themselves into the host's secret prompt (for example in their own terminal). Confirm afterwards that the secret is listed. Deploy again after a binding or secret change, because both apply to new deployments only.
- Deploying before the secret exists is safe if the middleware refuses every request when no password is set.

Several maps on one site:

- A homepage lists one card per map, with the overview PNG as thumbnail, a one-line summary, the update date, and a "Proposal" tag for to-be maps. Each map sits in its own folder, copied from its source folder by a build script that leaves the sources untouched.
- Set `home: {"href": "/", "label": "← Home"}` in each map's `process.json` for the way back. The homepage uses the same theme rule and `localStorage` key (`pf-theme`) as the maps, so the choice carries over.
- Point `_video.src` at an absolute path (`/media/<key>`), so it still works for a map in a subfolder.
- The build script fails when a pattern it rewrites is missing, so a template change cannot silently drop a link or a video path.
- After deploy, check that every path, the video included, is refused without the cookie. With the user logged in, check each map, the Index, the Home link, and a Range request for the video (206).

A four-digit or otherwise short shared password can be guessed: say so when the user picks one.
