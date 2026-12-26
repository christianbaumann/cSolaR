@web @db @energy
Feature: Energy report

  Background:
    Given Anna had logged in

  Scenario: Yesterday shows all five values
    Given these kWh had been recorded for yesterday
      | generation | feed-in | consumption | grid draw |
      | 20         | 8       | 15          | 3         |
    And Anna had opened the reports
    When she chooses the energy period "Gestern"
    Then the energy sums will be
      | Erzeugung      | 20,0 kWh |
      | Eigenverbrauch | 12,0 kWh |
      | Einspeisung    | 8,0 kWh  |
      | Verbrauch      | 15,0 kWh |
      | Netzbezug      | 3,0 kWh  |

  Scenario: A period adds up its days
    Given 10 kWh had been generated on each of the last 7 days
    And Anna had opened the reports
    When she chooses the energy period "Letzte 7 Tage"
    Then the energy sum "Erzeugung" will be "70,0 kWh"
    And the energy chart will have 7 bars

  Scenario: An earlier period can be browsed
    Given 12 kWh had been generated in the previous month
    And Anna had opened the reports
    And she had chosen the energy period "Monat"
    When she goes one period back
    Then the previous month will be shown
    And the energy sum "Erzeugung" will be "12,0 kWh"

  Scenario: Sums add unrounded values
    Given 0,04 kWh of PV had been generated on each of three days of the previous month
    And Anna had opened the reports
    And she had chosen the energy period "Monat"
    When she goes one period back
    Then the energy sum "Erzeugung" will be "0,1 kWh"

  Scenario: A day with too few measurements is marked
    Given only half of yesterday had been measured
    And Anna had opened the reports
    When she chooses the energy period "Gestern"
    Then the energy report will note "Daten lückenhaft"

  Scenario: A period without data says so
    When Anna opens the reports
    Then the energy report will say "Keine Daten für diesen Zeitraum"

  Scenario: A hidden value leaves the sums
    Given these kWh had been recorded for yesterday
      | generation | feed-in | consumption | grid draw |
      | 20         | 8       | 15          | 3         |
    And Anna had opened the reports
    And she had chosen the energy period "Gestern"
    When she unticks the energy value "Verbrauch"
    Then the energy sums will not list "Verbrauch"

  Scenario: A hidden value leaves the chart
    Given 20,5 kWh had been generated yesterday
    And Anna had opened the reports
    And she had chosen the energy period "Gestern"
    When she shows only the energy value "Erzeugung"
    Then the energy chart will show 20,5 kWh of "Erzeugung" and nothing else

  Scenario Outline: The chart comes before the series and the sums
    Given 20,5 kWh had been generated yesterday
    When Anna opens "Berichte" on a <device>
    Then the energy report will show its chart, then its series, then its sums

    Examples:
      | device   |
      | phone    |
      | computer |

  Scenario Outline: Each energy value has its colour
    Given these kWh had been recorded for yesterday
      | generation | feed-in | consumption | grid draw |
      | 20         | 8       | 15          | 3         |
    And Anna had opened the reports
    When she chooses the energy period "Gestern"
    Then the bar and the underline of "<value>" will be <colour>

    Examples:
      | value          | colour  |
      | Erzeugung      | #e06666 |
      | Eigenverbrauch | #f1d96a |
      | Einspeisung    | #22a422 |
      | Verbrauch      | #9a9a9a |
      | Netzbezug      | #7cd3e2 |
