@web @db
Feature: Flow layout "Direkte Wege"
  The paths are an estimate from the totals: solar supplies house and car,
  then the battery, then the grid; battery and grid cover the rest.

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in
    And Anna had chosen the layout "Direkte Wege"

  Scenario Outline: The dots run from each source to its consumers
    Given the house had just sent these watts
      | solar   | consumption   | battery   | grid   | car   |
      | <solar> | <consumption> | <battery> | <grid> | <car> |
    When Anna opens the overview
    Then dots will run on exactly the paths "<paths>"

    Examples:
      | case            | solar | consumption | battery | grid  | car  | paths                                              |
      | solar surplus   | 5210  | 2160        | -1300   | -1750 | 1400 | Solar>Haus, Solar>Auto, Solar>Batterie, Solar>Netz |
      | night           | 0     | 600         | 400     | 200   | 0    | Batterie>Haus, Netz>Haus                           |
      | grid charging   | 0     | 600         | -2000   | 2600  | 0    | Netz>Haus, Netz>Batterie                           |
      | battery feeding | 0     | 600         | 2000    | -1400 | 0    | Batterie>Haus, Batterie>Netz                       |
      | both supply car | 0     | 1100        | 700     | 400   | 500  | Batterie>Haus, Batterie>Auto, Netz>Auto            |

  Scenario: Unknown values give no path
    Given the house had just sent 900 W of solar power
    When Anna opens the overview
    Then "Solar" will show "0,90 kW"
    And there will be no dots

  Scenario: An unknown battery gives no path at all
    Given the house had just sent 900 W of solar power and 500 W of consumption
    And the house had just sent -400 W of grid power
    When Anna opens the overview
    Then there will be no dots

  Scenario: Old values give no path
    Given the house had sent 900 W of solar power 3 minutes ago
    And the house had also sent these watts 3 minutes ago
      | consumption | battery | grid |
      | 500         | 0       | -400 |
    When Anna opens the overview
    Then "Solar" will be grey
    And there will be no dots

  Scenario: A fault stops the dots
    Given the house had just sent 900 W of solar power and 500 W of consumption
    And the house had just sent -400 W of grid power
    And the house had just sent 0 W of battery power
    And the inverter had just reported "Störung (Code 0100)"
    When Anna opens the overview
    Then there will be no dots

  Scenario: The picture fits a narrow phone
    Given Anna had used a phone 320 pixels wide
    And the house had just sent -100000 W of grid power
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then the whole flow picture will fit the screen
    And no text of the flow picture will overlap another

  Scenario Outline: No path passes behind a value or word
    Given Anna had used a screen <width> pixels wide
    And the house had just sent 100200 W of solar power and 120000 W of consumption
    And the house had just sent -100000 W of grid power
    And the house had just sent 100000 W of battery power
    And the battery had just been at 100 %
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then no path of the flow picture will pass behind a value or word

    Examples:
      | width |
      | 320   |
      | 360   |
      | 1280  |

  Scenario: Reduced motion stops the dots
    Given Anna had asked her device for reduced motion
    And the house had just sent 900 W of solar power and 500 W of consumption
    And the house had just sent -400 W of grid power
    And the house had just sent 0 W of battery power
    When Anna opens the overview
    Then the dots on "Solar>Haus" will stand still
