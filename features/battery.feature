@web @db
Feature: The battery icon shows its charge

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in

  Scenario: The icon is filled to the charge level
    Given the battery had just been at 40 %
    When Anna opens the overview
    Then the battery icon will be filled to 40 %

  Scenario: An unknown charge leaves the icon empty
    Given the house had just sent 900 W of solar power
    When Anna opens the overview
    Then the battery icon will be empty

  Scenario: An old charge level is grey
    Given the battery had been at 40 % 3 minutes ago
    When Anna opens the overview
    Then the battery icon will be grey
