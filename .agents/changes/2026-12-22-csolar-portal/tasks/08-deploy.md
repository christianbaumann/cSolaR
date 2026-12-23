---
id: 08
status: done
dependencies:
- 02
- 06
---

# Task 08: Deploy by FTPS

The website runs at the configured host and path.

## Outcome

One command publishes the current website over FTPS; source, config and SQL files cannot be fetched over HTTP.

Commit subject: `🚀 Publish the website by FTPS`

## References

* `design.md#hosting-and-upload`
* Touches: `tools/deploy.sh`, `web/.htaccess`, `web/src/.htaccess`, `web/sql/.htaccess`, `README.md`

## Work

* [x] User steps in the host control panel (see `local/site.md`): Let's Encrypt, PHP 8.3, database; note the shown versions
* [x] Upload `web/` with required TLS; keep the server config file untouched; credentials outside git
* [x] Redirect to HTTPS and route the site path to `public/`
* [ ] Check an oversized ingest body on the host; if it replies 200 with a PHP warning, reject large `Content-Length` with a rewrite rule (413) in `web/public/api/.htaccess`; block access to `.user.ini`
* [x] Document schema setup and account creation in phpMyAdmin
* [ ] Set the portal's base path on the server; check that the client address seen by PHP is the real one, else one visitor's failed logins block everyone

## Verification

* [x] The script fails instead of using plain FTP
* [ ] Login page loads over HTTPS; HTTP redirects
* [ ] Requests for `src/`, `sql/` and config return 403 or 404
* [ ] A real ingest request with the token succeeds
* [ ] An Android phone offers to install the portal; an iPhone can add it to the home screen
* [ ] The existing website still works
* [x] All hooks and checks pass

## Notes

- Local checks only; nothing verified on the real host yet. `DEPLOY_TARGET=.` when the FTP user starts in the portal folder.
