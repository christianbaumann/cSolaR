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
    And the house had just sent -600 W of battery power
    When Anna opens the overview
    Then the battery icon will be empty
    And the battery icon will stand still

  Scenario: An old charge level is grey
    Given the battery had been at 40 % 3 minutes ago
    And the house had just sent -600 W of battery power
    When Anna opens the overview
    Then the battery icon will be grey
    And the battery icon will stand still

  Scenario Outline: The icon moves only while the battery charges
    Given the battery had just been at 40 %
    And the house had just sent <power> W of battery power
    When Anna opens the overview
    Then the battery icon <movement>

    Examples:
      | power | movement         |
      | -600  | will be moving   |
      | 500   | will stand still |
      | 12    | will stand still |

  Scenario: Reduced motion stops the icon
    Given Anna had asked her device for reduced motion
    And the battery had just been at 40 %
    And the house had just sent -600 W of battery power
    When Anna opens the overview
    Then the battery icon will stand still
