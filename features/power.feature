# The browser runs outside Germany: the portal shows German time anyway.
@web @db @abroad
Feature: Power report

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in
    And it had been 21.06.2026 14:00

  Scenario: The reports start with today
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    When Anna opens the reports
    Then the chart will hold 3500 W of generation for 21.06.2026 12:00
    And the chart will show 21.06.2026

  Scenario: Yesterday is one tap away
    Given the house had generated 2000 W on 20.06.2026 at 12:00
    And Anna had opened the reports
    When she chooses "Gestern"
    Then the chart will show 20.06.2026

  Scenario: Two consecutive days are shown together
    Given the house had generated 1000 W on 18.06.2026 at 12:00
    And the house had generated 2000 W on 19.06.2026 at 12:00
    And Anna had opened the reports
    And she had chosen the day 19.06.2026
    When she chooses "2 Tage"
    Then the chart will hold 1000 W of generation for 18.06.2026 12:00
    And the chart will hold 2000 W of generation for 19.06.2026 12:00

  Scenario: A hidden series leaves the chart
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And Anna had opened the reports
    When she hides "Netz"
    Then the chart will not show "Netz"

  Scenario: Missing intervals stay missing
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And the house had generated 3000 W on 21.06.2026 at 12:10
    When Anna opens the reports
    Then the chart will have a gap at 21.06.2026 12:05

  Scenario: A day without data says so
    Given Anna had opened the reports
    When she chooses the day 01.01.2026
    Then the reports will say "Keine Daten für diesen Zeitraum"

  Scenario: A failed load is not shown as an empty day
    Given the website had stopped delivering power values
    When Anna opens the reports
    Then the reports will say "Daten konnten nicht geladen werden"
    And the reports will not say "Keine Daten für diesen Zeitraum"

  Scenario: The reports offer no export
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    When Anna opens the reports
    Then the reports will offer no export

  Scenario Outline: The chart comes before the series
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    When Anna opens "Berichte" on a <device>
    Then the power report will show its chart, then its series

    Examples:
      | device   |
      | phone    |
      | computer |

  Scenario: The charge level is underlined like its line
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    When Anna opens the reports
    Then only the underline of "Ladestand" will be dashed

  Scenario: A phone shows the series compactly
    When Anna opens "Berichte" on a phone
    Then every series will be 24 to 32 pixels high

  Scenario Outline: Each power series has its colour
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    When Anna opens the reports
    Then "<series>" will be drawn and underlined in <colour>

    Examples:
      | series        | colour  |
      | Erzeugung     | #d0191e |
      | Hausverbrauch | #555555 |
      | Netz          | #33b2c5 |
      | Batterie      | #17a01a |
      | Ladestand     | #5a2390 |

  Scenario: Power is filled from zero, the charge level stays a line
    Given the house had fed 1500 W into the grid on 21.06.2026 at 12:00
    When Anna opens the reports
    Then "Netz" will be an area from zero down to -1,5 kW
    And "Ladestand" will be a dashed line without an area

  Scenario: A theme change recolours the drawn chart
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And Anna had opened the reports
    When she chooses the theme "Dunkel"
    Then "Hausverbrauch" and "Ladestand" will be drawn lighter than before
    And "Erzeugung" will be drawn in #d0191e
