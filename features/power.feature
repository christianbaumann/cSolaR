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
    Then the CSV export will hold 3500 W of generation for 21.06.2026 12:00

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
    Then the CSV export will hold 1000 W of generation for 18.06.2026 12:00
    And the CSV export will hold 2000 W of generation for 19.06.2026 12:00

  Scenario: A hidden series is left out of the export
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And Anna had opened the reports
    When she hides "Netz"
    Then the CSV export will have no column for "Netz"

  Scenario: Missing intervals stay missing
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And the house had generated 3000 W on 21.06.2026 at 12:10
    When Anna opens the reports
    Then the CSV export will have no values for 21.06.2026 12:05

  Scenario: A day without data says so
    Given Anna had opened the reports
    When she chooses the day 01.01.2026
    Then the reports will say "Keine Daten für diesen Zeitraum"
    And the export will not be available

  Scenario: A failed load is not shown as an empty day
    Given the website had stopped delivering power values
    When Anna opens the reports
    Then the reports will say "Daten konnten nicht geladen werden"
    And the reports will not say "Keine Daten für diesen Zeitraum"

  Scenario: The chart can be saved as a picture
    Given the house had generated 3500 W on 21.06.2026 at 12:00
    And Anna had opened the reports
    When she saves the chart as a picture
    Then a PNG picture for 21.06.2026 will be downloaded
