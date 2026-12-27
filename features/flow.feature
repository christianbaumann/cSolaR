@web @db
Feature: Live energy flow on the overview

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in

  Scenario: Current values are shown
    Given the house had just sent 900 W of solar power and 2100 W of consumption
    And the car had just been charging with 1400 W at 55 %
    When Anna opens the overview
    Then "Solar" will show "0,90 kW"
    And "Haus" will show "0,70 kW"
    And "Auto" will show "1,40 kW"
    And "Auto" will show "55 %"
    And the status will be "Online" with the time of the values

  Scenario: The unit stands beside a centred number
    Given Anna had used a phone 360 pixels wide
    And the house had just sent 12340 W of solar power
    When Anna opens the overview
    Then the number at "Solar" will be centred under its icon
    And the unit at "Solar" will stand on the line of the number, to its right

  Scenario Outline: Each layout places the devices around the house
    Given Anna had chosen the layout "<layout>"
    When Anna opens the overview
    Then around "Haus" there will be "<above>" above, "<left>" left, "<right>" right and "<below>" below
    And the picture <ring> a ring

    Examples:
      | layout | above | left  | right    | below    | ring          |
      | Stern  | Solar | Netz  | Batterie | Auto     | will not have |
      | Ring   | Auto  | Solar | Netz     | Batterie | will have     |

  Scenario Outline: The picture fits a narrow phone
    Given Anna had chosen the layout "<layout>"
    And Anna had used a phone 320 pixels wide
    And the house had just sent -100000 W of grid power
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then the whole flow picture will fit the screen
    And the number at "Netz" will be centred under its icon

    Examples:
      | layout |
      | Stern  |
      | Ring   |

  Scenario Outline: The texts of each layout stay apart
    Given Anna had chosen the layout "<layout>"
    And Anna had used a screen <width> pixels wide
    And the house had just sent 5210 W of solar power and 2160 W of consumption
    And the house had just sent -1750 W of grid power
    And the house had just sent -1300 W of battery power
    And the battery had just been at 64 %
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then no text of the flow picture will overlap another

    Examples:
      | layout        | width |
      | Stern         | 320   |
      | Stern         | 360   |
      | Stern         | 1280  |
      | Ring          | 320   |
      | Ring          | 360   |
      | Ring          | 1280  |
      | Direkte Wege  | 320   |
      | Direkte Wege  | 360   |
      | Direkte Wege  | 1280  |
      | Sankey        | 320   |
      | Sankey        | 360   |
      | Sankey        | 1280  |
      | Sammelschiene | 320   |
      | Sammelschiene | 360   |
      | Sammelschiene | 1280  |

  Scenario Outline: The dots move with the energy
    Given Anna had chosen the layout "<layout>"
    And the house had just sent <power> W of <source> power
    When Anna opens the overview
    Then "<node>" will show "<value>"
    And "<node>" will show "<direction>"
    And the dots will move from <from> to <to>

    Examples:
      | layout | power | source  | node     | value   | direction   | from        | to          |
      | Stern  | -1200 | grid    | Netz     | 1,20 kW | Einspeisung | the house   | the grid    |
      | Stern  | 800   | grid    | Netz     | 0,80 kW | Bezug       | the grid    | the house   |
      | Stern  | -600  | battery | Batterie | 0,60 kW | Laden       | the house   | the battery |
      | Stern  | 500   | battery | Batterie | 0,50 kW | Entladen    | the battery | the house   |
      | Ring   | -1200 | grid    | Netz     | 1,20 kW | Einspeisung | the house   | the grid    |
      | Ring   | 800   | grid    | Netz     | 0,80 kW | Bezug       | the grid    | the house   |
      | Ring   | -600  | battery | Batterie | 0,60 kW | Laden       | the house   | the battery |
      | Ring   | 500   | battery | Batterie | 0,50 kW | Entladen    | the battery | the house   |

  Scenario: The dots run up to the numbers
    Given the car had just been charging with 1400 W at 55 %
    And the house had just sent 900 W of solar power
    When Anna opens the overview
    Then the dots of "Solar" will run without a gap from the number at "Solar" to the icon at "Haus"
    And the dots of "Auto" will run without a gap from the number at "Haus" to the icon at "Auto"

  Scenario: The picture scrolls beneath the navigation
    Given the house had just sent 900 W of solar power
    When Anna opens the overview
    Then the navigation will stay above "Batterie" scrolled beneath it

  Scenario: The battery level stands under its icon
    Given the battery had just been at 62 %
    When Anna opens the overview
    Then the level at "Batterie" will stand under its icon, inside the circle

  Scenario: A negligible flow does not move
    Given the house had just sent 12 W of battery power
    When Anna opens the overview
    Then "Batterie" will show "0,01 kW"
    And there will be no dots at "Batterie"

  Scenario: New values appear without a reload
    Given the house had sent 900 W of solar power 10 seconds ago
    And Anna had opened the overview
    When the house sends 1500 W of solar power
    Then "Solar" will show "1,50 kW" within 30 seconds, without a reload

  Scenario: Old values are marked offline
    Given the house had sent 900 W of solar power 3 minutes ago
    When Anna opens the overview
    Then the status will be "Offline · zuletzt" with the time of the values
    And "Solar" will be grey
    And there will be no dots

  Scenario: An open page notices that values stopped
    Given the house had just sent 900 W of solar power
    And Anna had opened the overview
    When 3 minutes pass without new values
    Then the status will be "Offline"

  Scenario: An unreachable website does not leave values looking current
    Given the house had just sent 900 W of solar power
    And Anna had opened the overview
    When the website stops answering for 3 minutes
    Then the status will be "Offline"
    And "Solar" will be grey

  Scenario: One old value greys only itself
    Given the house had sent 900 W of solar power 3 minutes ago
    And the house had just sent 800 W of grid power
    When Anna opens the overview
    Then "Solar" will be grey
    And "Netz" will not be grey
    And the status will be "Online"

  Scenario: A fault is shown
    Given the house had just sent 900 W of solar power
    And the inverter had just reported "Störung (Code 0100)"
    When Anna opens the overview
    Then the status will be "Störung"
    And the overview will show "Störung (Code 0100)"
    And there will be no dots
    And "Solar" will not be grey

  Scenario: An unplugged car shows its last charge level
    Given the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then "Auto" will show "Nicht verbunden"
    And "Auto" will show 55 % with the time it was read

  Scenario: The ring line stays off the date of an old charge level
    Given Anna had chosen the layout "Ring"
    And the car had shown 55 % yesterday
    And the car had just been unplugged
    When Anna opens the overview
    Then the ring will not cross the date of the charge level

  Scenario: Missing car data leaves the rest working
    Given the house had just sent 900 W of solar power
    When Anna opens the overview
    Then "Auto" will show "–"
    And the status will be "Online"

  Scenario: An ended login leads to the login page
    Given Anna had opened the overview
    When her password is changed
    And the overview reads the values again
    Then the login page will be shown

  Scenario Outline: The dots have the colour of their series
    Given the house had just sent 900 W of solar power
    And the house had just sent 800 W of grid power
    And the house had just sent 500 W of battery power
    And the car had just been charging with 1400 W at 55 %
    When Anna opens the overview
    Then the dots at "<node>" will be <colour>

    Examples:
      | node     | colour  |
      | Solar    | #d0191e |
      | Netz     | #33b2c5 |
      | Batterie | #17a01a |
      | Auto     | #e07b00 |
