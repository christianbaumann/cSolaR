---
id: 06
status: done
dependencies:
- 01
---

# Task 06: Login and accounts

Only household members can see the data.

## Outcome

A visitor without a session is sent to the login page. Accounts are created and passwords reset by the admin without a server shell.

Commit subject: `✨ (auth): Restrict the portal to household accounts`

## References

* `design.md#accounts`
* Touches: `web/src/Auth/`, `web/public/login.php`, `web/public/logout.php`, `web/sql/02_users.sql`, `tools/create_user.php`, `features/login.feature`

## Work

* [x] Hold the three amigos session, write the Gherkin scenarios, get approval before code
* [x] Add `requireLogin()` for pages and read APIs
* [x] Use `password_hash`, secure HttpOnly SameSite cookie, CSRF token, delay after failed attempts, log failures
* [x] `tools/create_user.php` runs on the Mac and prints SQL for phpMyAdmin

## Verification

* [x] Right password logs in; wrong password and unknown user give the same message
* [x] Without a session a page redirects and an API returns 401
* [x] Logout ends the session
* [x] Running the printed SQL again for a user resets the password
* [x] All hooks and checks pass
