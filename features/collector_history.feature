Feature: Keep 5-minute values and daily energy through outages

  Scenario: An interval is sent as its average
    Given the inverter had reported 1000 W solar at 10:01
    And the inverter had reported 3000 W solar at 10:03
    When the interval ends at 10:05
    Then the website will receive 2000 W solar for the interval at 10:00

  Scenario: An unreadable value does not lower the average
    Given the house had drawn 800 W from the grid at 10:01
    And Home Assistant had reported no value for grid power at 10:02
    And the house had drawn 400 W from the grid at 10:03
    When the interval ends at 10:05
    Then the website will receive 600 W grid for the interval at 10:00

  Scenario: An interval without readings is not sent
    Given Home Assistant had been unreachable from 10:00 to 10:05
    When the interval ends at 10:05
    Then the website will receive no interval

  Scenario: A restart within an interval keeps the earlier readings
    Given the inverter had reported 1000 W solar at 10:01
    And the collector had been restarted
    And the inverter had reported 3000 W solar at 10:03
    When the interval ends at 10:05
    Then the website will receive 2000 W solar for the interval at 10:00

  Scenario: Intervals missed during an outage arrive later
    Given the website had been unreachable from 10:00 to 12:00
    When the collector takes a reading at 12:01
    Then the website will receive all 24 intervals from 10:00, oldest first

  Scenario: Waiting intervals survive a restart
    Given the website had been unreachable from 10:00 to 10:15
    And the collector had been restarted
    When the collector takes a reading at 10:16
    Then the website will receive all 3 intervals from 10:00, oldest first

  Scenario Outline: A temporary refusal keeps the data
    Given the website had refused deliveries with HTTP <status> from 10:00 to 10:10
    When the collector takes a reading at 10:11
    Then the website will receive all 2 intervals from 10:00, oldest first

    Examples:
      | status |
      | 401    |
      | 500    |

  Scenario: One invalid interval does not block the others
    Given the website had been unreachable from 10:00 to 10:15
    And the website had considered the interval at 10:05 invalid
    When the collector takes a reading at 10:16
    Then the website will receive the intervals at 10:00 and 10:10
    And the interval at 10:05 will stay on the Pi
    And the log will name the refused interval at 10:05

  Scenario: A finished day arrives after midnight
    Given the day counters had last shown 28.4 kWh solar at 23:59 local time on 2026-06-01
    When the collector takes a reading at 00:11 local time on 2026-06-02
    Then the website will receive 28.4 kWh solar for 2026-06-01

  Scenario: A finished day survives an outage over midnight
    Given the website had been unreachable since 23:00 local time on 2026-06-01
    And the day counters had last shown 28.4 kWh solar at 23:59 local time on 2026-06-01
    And the collector had taken a reading at 00:11 local time on 2026-06-02
    When the website is reachable again at 01:00 local time on 2026-06-02
    Then the website will receive 28.4 kWh solar for 2026-06-01

  Scenario: A day missed by a stopped collector is taken from Home Assistant's history
    Given the collector had been stopped at 14:00 local time on 2026-06-01
    And Home Assistant had last recorded 28.4 kWh solar for 2026-06-01
    When the collector takes a reading at 08:00 local time on 2026-06-02
    Then the website will receive 28.4 kWh solar for 2026-06-01

  Scenario: A missed day is fetched later when the history is not available
    Given the collector had been stopped at 14:00 local time on 2026-06-01
    And Home Assistant had last recorded 28.4 kWh solar for 2026-06-01
    And Home Assistant's history had been unreadable at 08:00 local time on 2026-06-02
    When the history is readable again at 09:00 local time on 2026-06-02
    Then the website will receive 28.4 kWh solar for 2026-06-01
