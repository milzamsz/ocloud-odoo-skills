# Access and publishing

## Choose the sign-in

| Option | Fits | Watch out for |
|---|---|---|
| Shared password | few readers, no change in Odoo | nobody can be removed alone; change it when someone leaves |
| Odoo sign-in (OCloud: addon `oc_docs_access`) | staff already work in Odoo | needs a module in production; every internal user passes, including outside parties with an internal account |
| Public, only with the owner's approval | text without customer rules or data | check the whole content first; screenshots and exceptions usually rule it out |

An internal account is not the same as "may read everything". Ask the owner to check, in private, which internal accounts belong to a partner, bank or agency before choosing the Odoo sign-in. Report only the kind of account, how many, and the decision; no names in the repository, a pull request or the report.

Before using an Odoo sign-in, prove on a test system that the implementation at hand does all of this; keep the old sign-in until it does:

- a signed ticket that expires within minutes, works in one browser only, and is refused when forged;
- the site never receives the password;
- portal and public users are refused;
- a neutralized copy of the database loses the secret, so it cannot sign tickets for the real site.

## Close every path

- The check runs before every file, not only before pages. Without a configured secret nothing is served.
- Set the host to refuse requests when the check cannot run, for example after a free daily quota.
- Protected answers are never stored in a shared cache. After adding protection, purge the cache of the docs address and remove old public deployments; preview addresses stay reachable otherwise.

## Switch from one sign-in to another

1. Install and configure the Odoo side first; the site keeps the old sign-in meanwhile.
2. Store the secret in both places from a private file and compare a short fingerprint of both. Only then delete the file.
3. Publish, then test a valid and a forged ticket against the live site.
4. Remove the old password and the old deployments last: they stay readable with the old password at their own preview address.

A deploy to production ships everything on the branch. Read what else it contains; when another feature waits for a condition, release only the sign-in from the version that runs now.

## Move addresses

Redirect old addresses to the new ones and test them signed in and signed out. Change the page that opens after sign-in too.

Each language gets addresses in its own words, for example `/panduan/gudang/` and `/en/guide/warehouse/`. Changing only the first part looks unfinished.

- Some site generators pair translations by file name and lose the menu when the names differ. Then keep the file names and rename the finished build from one list of names, before the search index is made.
- Let the build stop when a page is missing from that list, and generate the redirects from the same list.
- Request every old and new address, with and without the final slash. Each must end on the right page in the right language; the search index, sitemap and language menu must show only new addresses.

## Publish

1. Confirm which branch the project publishes from, and whether merging into it publishes by itself.
2. Before that merge, on a new host or when the sign-in changes: test with a build without customer content, or on a local or isolated copy with the same access settings. Request pages, images and the search index without a session.
3. Before that merge, agree with the owner what happens when the check after publishing fails: which version comes back, or that the site is taken offline.
4. Merge, then publish from that branch, or say clearly that another branch is live. With stacked pull requests, look at the branch after merging: a pull request can be "merged" into another one. The difference with the tested commit must be empty.
5. Protected guide: request every published file without a session and count the answers. All must be refused or sent to the sign-in. Then try a wrong password or a portal user, and one real sign-in by a staff member.
6. Guide approved as public: check instead that only the approved content is there.
7. When automatic checks did not run, say so and give the local results. Never report them as passed.
