@web @db
Feature: The flow layout is chosen per device
  Each account keeps one layout for the phone and one for the computer.
  A screen narrower than 720 pixels (45rem) counts as a phone.

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in

  Scenario Outline: A new account sees the star
    When Anna opens "Übersicht" on a <device>
    Then the flow picture will be "Stern"

    Examples:
      | device   |
      | phone    |
      | computer |

  Scenario: A saved choice is shown as chosen
    Given Anna had opened "Einstellungen"
    When she saves "Ring" for the phone and "Stern" for the computer
    Then "Ring" will be selected for the phone
    And "Stern" will be selected for the computer

  Scenario Outline: The screen width decides which choice applies
    Given Anna had chosen "Ring" for the phone and "Stern" for the computer
    And Anna had used a screen <width> pixels wide
    When Anna opens the overview
    Then the flow picture will be "<layout>"

    Examples:
      | width | layout |
      | 719   | Ring   |
      | 720   | Stern  |

  Scenario: The choice follows the account to another browser
    Given Anna had chosen "Ring" for the phone and "Ring" for the computer
    And she had logged out with "Abmelden"
    When she logs in on another computer
    Then the flow picture will be "Ring"

  Scenario: A choice leaves other accounts unchanged
    Given Ben had chosen "Ring" for the phone and "Ring" for the computer
    When Anna opens the overview
    Then the flow picture will be "Stern"
