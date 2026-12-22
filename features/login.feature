@db
Feature: Login for household members

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"

  Scenario: A visitor without a login is sent to the login page
    Given the visitor had not logged in
    When the visitor opens the start page
    Then the login page will be shown

  Scenario: The right password opens the portal
    Given Anna had not logged in
    When she logs in as "Anna " with password "sonnenblume-2026"
    Then the start page will be shown

  Scenario Outline: A failed login does not reveal whether the account exists
    Given the visitor had not logged in
    When the visitor logs in as "<name>" with password "<password>"
    Then the message "Benutzername oder Passwort ist falsch." will be shown

    Examples:
      | name | password         |
      | anna | regenschirm-2026 |
      | bob  | sonnenblume-2026 |

  Scenario: A login lasts for weeks
    Given Anna had last used the portal 89 days ago
    When she opens the start page
    Then the start page will be shown

  Scenario: Logout ends the login on this device only
    Given Anna had logged in on her phone and on her laptop
    When she logs out on the laptop
    Then the laptop will be sent to the login page
    And the phone will still show the start page

  Scenario: A new password locks out devices already logged in
    Given Anna had logged in on her phone
    And the admin had set her password to "wintergarten-2027"
    When she opens the start page on her phone
    Then the login page will be shown

  Scenario: Too many failed attempts block further tries for a while
    Given 10 logins had failed from the home connection within 15 minutes
    When Anna logs in with password "sonnenblume-2026"
    Then the message "Zu viele Fehlversuche. Bitte in 15 Minuten erneut versuchen." will be shown
