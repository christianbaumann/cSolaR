Feature: Recover the measurements missing before the collector start

  Scenario: An hourly mean fills its 12 intervals
    Given Home Assistant had recorded an hourly grid mean of -1200 W from 10:00
    When the gap is filled
    Then the intervals 10:00 to 10:55 will carry grid -1200

  Scenario: 5-minute values win over the hourly mean
    Given Home Assistant had recorded an hourly grid mean of -1200 W from 10:00
    And it had recorded a 5-minute grid mean of -300 W at 10:05
    When the gap is filled
    Then the interval 10:05 will carry grid -300
    And the interval 10:10 will carry grid -1200

  Scenario: The external generator counts
    Given at 10:00 the inverter had held PV 2000 W and consumer 500 W
    And at 10:00 the external generator had held -300 W
    When the gap is filled
    Then the interval 10:00 will carry pv 2300
    And the interval 10:00 will carry consumption 800

  Scenario: Daily energy comes from the total counters
    Given the PV total had risen by 8 kWh on a day whose day counter had carried over
    When the gap is filled
    Then that day will carry pv_kwh 8

  Scenario: A missing hour stays empty
    Given Home Assistant had recorded every hour of a day but the one from 10:00
    When the gap is filled
    Then no interval from 10:00 to 10:55 will be in the payloads
    And the report will name that day with 23 of 24 hours

  Scenario: A falling counter is left out
    Given the grid draw total had dropped during a day
    When the gap is filled
    Then that day will carry no grid_draw_kwh
    And the report will name grid_draw_kwh of that day

  Scenario: Nothing measured by the collector is overwritten
    Given the collector had started at 14:00
    When the gap is filled up to that time
    Then the last interval will be 13:55
    And that date will carry no daily energy

  Scenario: Payloads are only sent on request
    Given Home Assistant had recorded an hourly grid mean of -1200 W from 10:00
    When the gap is filled without the send option
    Then the payloads will be on disk
    And the website will have received nothing

  Scenario: A day without daily energy keeps its intervals
    Given the total counters had been unreadable at a day's first midnight
    When the gap is filled
    Then that day's intervals will still be sent
    And the report will name the day as without daily energy
