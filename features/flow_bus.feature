@web @db
Feature: Flow layout "Sammelschiene"

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in
    And Anna had chosen the layout "Sammelschiene"

  Scenario: Sources and grid stand above the bus, consumers and battery below
    Given the house had just sent 500 W of battery power
    When Anna opens the overview
    Then "Solar" and "Netz" will stand above the bus
    And "Haus", "Batterie" and "Auto" will stand below the bus

  Scenario: Every value is shown
    Given the house had just sent 5210 W of solar power and 2160 W of consumption
    And the house had just sent -1750 W of grid power
    And the house had just sent -1300 W of battery power
    And the battery had just been at 64 %
    And the car had just been charging with 1400 W at 55 %
    When Anna opens the overview
    Then "Solar" will show "5,21 kW"
    And "Haus" will show "0,76 kW"
    And "Netz" will show "Einspeisung"
    And "Batterie" will show "64 %"
    And "Auto" will show "Lädt"

  Scenario Outline: The dots run through the bus from source to consumer
    Given the house had just sent <power> W of <source> power
    When Anna opens the overview
    Then the dots at "<node>" will move <direction> the bus

    Examples:
      | power | source  | node     | direction |
      | 900   | solar   | Solar    | towards   |
      | 800   | grid    | Netz     | towards   |
      | -1200 | grid    | Netz     | away from |
      | 500   | battery | Batterie | towards   |
      | -600  | battery | Batterie | away from |

  Scenario: House and car draw from the bus
    Given the house had just sent 900 W of solar power and 2100 W of consumption
    And the car had just been charging with 1400 W at 55 %
    When Anna opens the overview
    Then the dots at "Haus" will move away from the bus
    And the dots at "Auto" will move away from the bus

  Scenario: A negligible flow does not move
    Given the house had just sent 12 W of battery power
    When Anna opens the overview
    Then there will be no dots at "Batterie"

  Scenario: Old values are grey and still
    Given the house had sent 900 W of solar power 3 minutes ago
    When Anna opens the overview
    Then "Solar" will be grey
    And there will be no dots

  Scenario: A fault stops the dots
    Given the house had just sent 900 W of solar power
    And the inverter had just reported "Störung (Code 0100)"
    When Anna opens the overview
    Then the overview will show "Störung (Code 0100)"
    And there will be no dots

  Scenario: The picture fits a narrow phone
    Given Anna had used a phone 320 pixels wide
    And the house had just sent -100000 W of grid power
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then the whole flow picture will fit the screen
    And no text of the flow picture will overlap another

  Scenario: Reduced motion stops the dots
    Given Anna had asked her device for reduced motion
    And the house had just sent 900 W of solar power
    When Anna opens the overview
    Then the dots at "Solar" will stand still
