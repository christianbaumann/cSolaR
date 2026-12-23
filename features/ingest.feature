@db
Feature: Store measurements sent to the website

  Background:
    Given the website was set up with the sender token "secret-token"

  Scenario: A valid payload is stored
    Given nothing had been stored
    When a sender delivers with token "secret-token":
      | part   | time or date         | field  | value |
      | live   | 2026-06-01T10:00:30Z | pv     | 4000  |
      | bucket | 2026-06-01T10:00:00Z | pv     | 3982  |
      | day    | 2026-05-31           | pv_kwh | 28.4  |
    Then the request will be accepted
    And the website will hold these values

  Scenario: Sending the same payload again changes nothing
    Given a sender had delivered the bucket "2026-06-01T10:00:00Z" with pv 3982
    When the sender delivers the same payload again
    Then the request will be accepted
    And the website will hold one bucket "2026-06-01T10:00:00Z" with pv 3982

  Scenario Outline: A sender without the right token stores nothing
    When a sender delivers a valid payload with <token>
    Then the request will be refused as unauthorised
    And nothing will be stored

    Examples:
      | token               |
      | no token            |
      | token "wrong-token" |

  Scenario Outline: An invalid payload stores nothing
    When a sender delivers a payload with a valid day and <defect>
    Then the request will be refused as invalid
    And the reply will not reveal internal details
    And nothing will be stored

    Examples:
      | defect                             |
      | a bucket with pv "4 kW"            |
      | a day dated "2027-02-29"           |
      | a live time one hour in the future |

  Scenario: A field missing from a later payload keeps its value
    Given the bucket "2026-06-01T10:00:00Z" had been stored with pv_a 2095 and pv 3982
    When a sender delivers that bucket with only pv 4000
    Then the bucket will hold pv_a 2095 and pv 4000

  Scenario: A source missing from a payload keeps its values and time
    Given house pv 4000 and car soc 55 had been stored at "2026-06-01T10:00:30Z"
    When a sender delivers only house pv 3500 at "2026-06-01T10:05:00Z"
    Then the house will show pv 3500 as of "2026-06-01T10:05:00Z"
    And the car will show soc 55 as of "2026-06-01T10:00:30Z"

  Scenario: A late live snapshot is ignored
    Given house pv 4000 had been stored at "2026-06-01T10:00:30Z"
    When a sender delivers house pv 100 at "2026-06-01T10:00:00Z"
    Then the request will be accepted
    And the house will show pv 4000 as of "2026-06-01T10:00:30Z"

  Scenario: A value missing from a later snapshot keeps its own time
    Given house pv 4000 and grid -1200 had been stored at "2026-06-01T10:00:30Z"
    When a sender delivers only house pv 3500 at "2026-06-01T10:05:00Z"
    Then the house will show pv 3500 as of "2026-06-01T10:05:00Z"
    And the house will show grid -1200 as of "2026-06-01T10:00:30Z"

  Scenario: A late snapshot fills a missing value but overwrites nothing newer
    Given house pv 4000 had been stored at "2026-06-01T10:00:30Z"
    When a sender delivers house pv 100 and consumption 600 at "2026-06-01T10:00:00Z"
    Then the house will show pv 4000 as of "2026-06-01T10:00:30Z"
    And the house will show consumption 600 as of "2026-06-01T10:00:00Z"

  Scenario: The car charge level keeps its time while the car is unplugged
    Given car soc 55 had been stored at "2026-06-01T10:00:30Z"
    When a sender delivers that the car is unplugged at "2026-06-01T10:05:00Z"
    Then the car will show unplugged as of "2026-06-01T10:05:00Z"
    And the car will show soc 55 as of "2026-06-01T10:00:30Z"

  Scenario: An empty fault list clears a fault
    Given the fault "battery fault" had been stored at "2026-06-01T10:00:00Z"
    When a sender delivers an empty fault list at "2026-06-01T10:00:30Z"
    Then the house will show no fault as of "2026-06-01T10:00:30Z"

  Scenario: A snapshot without a fault list keeps the fault and its time
    Given the fault "battery fault" had been stored at "2026-06-01T10:00:00Z"
    When a sender delivers only house pv 3500 at "2026-06-01T10:05:00Z"
    Then the house will show the fault "battery fault" as of "2026-06-01T10:00:00Z"
