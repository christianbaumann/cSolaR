Feature: Test runs of different checkouts and suites stay apart

  Scenario Outline: Each checkout and suite has its own database
    Given the repository had been checked out at "<path>"
    When the <suite> suite picks its database
    Then the database will be "<database>"

    Examples:
      | path                      | suite   | database                     |
      | /home/anna/cSolaR         | pytest  | csolar_test_db5b9612_pytest  |
      | /home/anna/cSolaR         | PHPUnit | csolar_test_db5b9612_phpunit |
      | /home/anna/cSolaR         | browser | csolar_test_db5b9612_e2e     |
      | /home/anna/cSolaR-layouts | pytest  | csolar_test_f41e6464_pytest  |

  Scenario: A checkout reached through a link keeps one database name
    Given a checkout had been opened through a symbolic link
    When Python and PHP each name its database
    Then both names will carry the same hash

  Scenario: Each checkout serves the browser tests on its own port
    Given two checkouts had been made at different paths
    When each prepares its browser tests
    Then their web ports will differ

  Scenario: A chosen web port wins
    Given CSOLAR_WEB_PORT had been set to 9100
    When the browser tests are prepared
    Then the website will be served on port 9100

  @db
  Scenario Outline: A missing database is created
    Given the <suite> database of this checkout had not existed
    When the <suite> suite connects to its database
    Then the test user will be able to create tables in it

    Examples:
      | suite   |
      | pytest  |
      | PHPUnit |
      | browser |

  @db
  Scenario: Resetting one suite leaves another's data
    Given the pytest database had held the account "anna"
    When the PHPUnit suite empties its tables
    Then the pytest database will still hold the account "anna"

  Scenario Outline: The database port can be chosen
    Given CSOLAR_DB_PORT had been set to <port>
    When <language> reads the database settings
    Then it will connect to port <used>

    Examples:
      | language | port    | used  |
      | Python   | 33061   | 33061 |
      | PHP      | 33061   | 33061 |
      | Python   | nothing | 33060 |
      | PHP      | nothing | 33060 |

  Scenario: The PR gate leaves the local database running
    Given the local database had been running
    When the PR gate runs
    Then the local database will not have been stopped
    And the CI job will have been given other database and web ports
