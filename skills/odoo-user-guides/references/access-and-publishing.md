# Access and publishing

## Choose the sign-in

| Option | Fits | Watch out for |
|---|---|---|
| Shared password | few readers, no change in Odoo | nobody can be removed alone; change it when someone leaves |
| Odoo sign-in (OCloud: addon `oc_docs_access`) | staff already work in Odoo | needs a module in production; every internal user passes, including outside parties with an internal account |
| Public | text without customer rules or data | screenshots and exceptions usually rule it out |

An internal account is not the same as "may read everything". List the internal users who belong to a partner, bank or agency before choosing the Odoo sign-in, and ask the owner.

Odoo sign-in in short: Odoo sends a signed ticket that expires within a minute and is tied to the visitor's browser, and the site starts its own session. The site never sees a password, portal users are refused, and a neutralized copy loses the secret.

## Close every path

- The check runs before every file, not only before pages. Without a configured secret nothing is served.
- Set the host to refuse requests when the check cannot run, for example after a free daily quota.
- Protected answers are never stored in a shared cache. After adding protection, purge the cache of the docs address and remove old public deployments; preview addresses stay reachable otherwise.

## Move addresses

Redirect old addresses to the new ones and test them signed in and signed out. Change the page that opens after sign-in too.

## Publish

1. Merge first, then publish from the main branch, or say clearly that a branch is live.
2. With stacked pull requests, look at the main branch after merging: a pull request can be "merged" into another branch. The difference between main and the tested commit must be empty.
3. Publish, then request every file of the build without a session and count the answers. All must be refused or sent to the sign-in.
4. Try a wrong password, or a portal user, and one real sign-in by a staff member.
5. When automatic checks did not run, say so and give the local results. Never report them as passed.
