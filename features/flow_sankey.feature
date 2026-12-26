@web @db
Feature: Flow layout "Sankey"
  Sources stand left, consumers right; a band is as wide as its power.

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in
    And Anna had chosen the layout "Sankey"

  Scenario: Bands lead from the source to its consumers
    Given the house had just sent these watts
      | solar | consumption | battery | grid  | car  |
      | 5210  | 2160        | -1300   | -1750 | 1400 |
    And the battery had just been at 64 %
    When Anna opens the overview
    Then "Solar" will stand left of "Haus", "Auto", "Batterie" and "Netz"
    And the bands from widest to narrowest will lead to "Netz", "Auto", "Batterie", "Haus"
    And "Batterie" will show "64 %"
    And "Netz" will show "Einspeisung"

  Scenario: A supplying battery stands with the sources
    Given the house had just sent these watts
      | solar | consumption | battery | grid | car |
      | 0     | 600         | 400     | 200  | 0   |
    When Anna opens the overview
    Then "Batterie" and "Netz" will stand left of "Haus"

  Scenario: A small flow stays visible
    Given the house had just sent these watts
      | solar | consumption | battery | grid  | car |
      | 5000  | 60          | 0       | -4940 | 0   |
    When Anna opens the overview
    Then the band to "Haus" will be at least 3 pixels wide

  Scenario: An unknown value shows a dash and no band
    Given the house had just sent 900 W of solar power
    When Anna opens the overview
    Then "Haus" will show "–"
    And "Solar" will show "0,90 kW"
    And there will be no bands

  Scenario: An idle node stays without a band
    Given the house had just sent these watts
      | solar | consumption | battery | grid | car |
      | 900   | 500         | 0       | -400 | 0   |
    And the battery had just been at 64 %
    When Anna opens the overview
    Then "Batterie" will show "0,00 kW" and "64 %"
    And there will be no band to "Batterie"

  Scenario: Old values leave a readable picture without bands
    Given the house had sent 900 W of solar power 3 minutes ago
    And the house had also sent these watts 3 minutes ago
      | consumption | battery | grid |
      | 500         | 0       | -400 |
    When Anna opens the overview
    Then "Solar" will show "0,90 kW"
    And "Solar" will be grey
    And there will be no bands

  Scenario: Labels stay apart on a narrow phone
    Given Anna had used a phone 320 pixels wide
    And the house had just sent these watts
      | solar  | consumption | battery | grid    | car |
      | 100200 | 120         | -80     | -100000 | 60  |
    When Anna opens the overview
    Then the whole flow picture will fit the screen
    And no text of the flow picture will overlap another

  Scenario: Labels stay apart on a wider phone
    Given Anna had used a phone 360 pixels wide
    And the house had just sent these watts
      | solar | consumption | battery | grid  | car  |
      | 5210  | 2160        | -1300   | -1750 | 1400 |
    And the battery had just been at 64 %
    And the car had shown 55 % an hour ago
    And the car had just been unplugged
    When Anna opens the overview
    Then no text of the flow picture will overlap another

  Scenario: A picture that was hidden lays itself out
    Given Anna had chosen "Ring" for the phone and "Sankey" for the computer
    And Anna had used a phone 360 pixels wide
    And the house had just sent 900 W of solar power
    And Anna had opened the overview
    When she widens the window to 1280 pixels
    Then the labels of the flow picture will stand apart

  Scenario: The battery icon fills while it charges
    Given the battery had just been at 40 %
    And the house had just sent -600 W of battery power
    When Anna opens the overview
    Then the battery icon will be moving
