Feature: Publish the website

  Scenario: Publishing uploads the website
    Given a web host that offers encrypted uploads
    When the website is published
    Then the host will hold every committed page and code file
    And the host will hold no database file

  Scenario: A host without encryption gets nothing
    Given a web host without encryption
    When the website is published
    Then publishing will fail
    And the password will not have been sent

  Scenario: An untrusted certificate stops publishing
    Given a web host whose certificate is not trusted
    When the website is published
    Then publishing will fail
    And the password will not have been sent

  Scenario: The server settings survive
    Given the web host had its own settings file
    When the website is published
    Then the host's settings file will be unchanged

  Scenario: Other files on the web host stay
    Given the web host had held a file of its own
    When the website is published
    Then that file will still be on the host

  Scenario: Uncommitted changes are not published
    Given a web host that offers encrypted uploads
    And a page had been changed without committing it
    When the website is published
    Then publishing will fail
    And nothing will be uploaded

  Scenario: A missing target folder stops publishing
    Given a web host without the target folder
    When the website is published
    Then publishing will fail
    And nothing will be uploaded

  Scenario: An interrupted upload is reported
    Given a web host that rejects the file "public/index.php"
    When the website is published
    Then publishing will fail
    And the message will name "public/index.php"

  @db
  Scenario Outline: Private files cannot be fetched
    Given the portal had been published under "/cSolaR/"
    When a visitor requests "/cSolaR/<file>"
    Then the request will be refused

    Examples:
      | file             |
      | src/config.php   |
      | src/Settings.php |
      | public/login.php |
      | .user.ini        |

  @db
  Scenario: The portal answers under its address
    Given the portal had been published under "/cSolaR/"
    When a visitor opens "/cSolaR/" over HTTPS
    Then the login page will be shown

  @db
  Scenario: An unencrypted visit is redirected
    Given the portal had been published under "/cSolaR/"
    When a visitor opens "/cSolaR/" without encryption
    Then they will be sent to the same page over HTTPS

  @db
  Scenario: An unencrypted data delivery is refused
    Given the portal had been published under "/cSolaR/"
    When data is delivered to "/cSolaR/api/ingest.php" without encryption
    Then the delivery will be refused without a redirect

  @db
  Scenario: The existing website is unaffected
    Given the portal had been published under "/cSolaR/"
    When a visitor opens "/" without encryption
    Then the existing website will be shown
