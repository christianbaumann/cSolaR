@web @db @stats
Feature: Energy statistics on the overview

  Background:
    Given Anna had logged in

  Scenario: Today's figures are shown first
    Given these kWh had been measured today
      | generation | feed-in | consumption | grid draw |
      | 21,4       | 7,7     | 16,7        | 3,0       |
    When Anna opens the overview
    Then the period "Heute" will be selected
    And the statistics "Autarkie" will be "82 %"
    And the statistics "Eigenverbrauch" will be "64 %"
    And the statistics "Erzeugt" will be "21,4 kWh"
    And the statistics "Eingespeist" will be "7,7 kWh"
    And the statistics "Selbst verbraucht" will be "13,7 kWh"
    And the statistics "Netzbezug" will be "3,0 kWh"
    And the statistics "Verbraucht" will be "16,7 kWh"

  Scenario: The month covers today
    Given these kWh had been measured today
      | generation | feed-in | consumption | grid draw |
      | 21,4       | 7,7     | 16,7        | 3,0       |
    And Anna had opened the overview
    When she selects the period "Monat"
    Then the statistics "Erzeugt" will be "21,4 kWh"
    And the statistics "Eingespeist" will be "7,7 kWh"
    And the statistics "Selbst verbraucht" will be "13,7 kWh"
    And the statistics "Netzbezug" will be "3,0 kWh"
    And the statistics "Verbraucht" will be "16,7 kWh"

  Scenario: The total comes from the inverter's lifetime counters
    Given the inverter's lifetime counters in kWh had shown
      | generation | feed-in | consumption | grid draw |
      | 12000      | 4000    | 10000       | 2000      |
    And Anna had opened the overview
    When she selects the period "Gesamt"
    Then the statistics "Erzeugt" will be "12.000 kWh"
    And the statistics "Autarkie" will be "80 %"
    And the statistics "Eigenverbrauch" will be "67 %"
    And the statistics "Netzbezug" will be "2.000 kWh"
    And the statistics "Verbraucht" will be "10.000 kWh"

  Scenario: A day without generation shows no self-consumption ratio
    Given these kWh had been measured today
      | generation | feed-in | consumption | grid draw |
      | 0,0        | 0,0     | 5,0         | 5,0       |
    When Anna opens the overview
    Then the statistics "Eigenverbrauch" will be "–"
    And the statistics "Autarkie" will be "0 %"

  Scenario: Nothing measured yet shows dashes
    When Anna opens the overview
    Then the statistics "Autarkie" will be "–"
    And the statistics "Eigenverbrauch" will be "–"
    And the statistics "Erzeugt" will be "–"
    And the statistics "Eingespeist" will be "–"
    And the statistics "Selbst verbraucht" will be "–"
    And the statistics "Netzbezug" will be "–"
    And the statistics "Verbraucht" will be "–"

  Scenario: The consumption spans the width below the other figures
    Given Anna had used a phone 360 pixels wide
    When Anna opens the overview
    Then "Verbraucht" will stand below the four figures, as wide as two of them
    And the page will not scroll sideways

  Scenario: The ratio bars have the colours of the series
    When Anna opens the overview
    Then the bar of "Autarkie" will be #17a01a
    And the bar of "Eigenverbrauch" will be #f1d96a
