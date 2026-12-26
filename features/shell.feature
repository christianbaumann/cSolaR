@web @db
Feature: Portal shell on phone and computer

  Background:
    Given the account "anna" had been created with password "sonnenblume-2026"
    And Anna had logged in

  Scenario Outline: The reports are one tap away on phone and computer
    Given Anna had opened "Übersicht" on a <device>
    When she selects "Berichte"
    Then "Berichte" will be marked as the current page
    And the navigation will be at the <position> of the screen
    And the reports "Leistung" and "Energie" will be shown

    Examples:
      | device   | position |
      | phone    | bottom   |
      | computer | top      |

  Scenario: The settings are one tap away
    Given Anna had opened "Übersicht" on a phone
    When she selects "Einstellungen"
    Then "Einstellungen" will be marked as the current page

  Scenario: The chosen theme stays after a reload
    Given Anna had chosen the theme "Dunkel"
    When she reloads the page
    Then the portal will be shown dark
    And the theme button will read "Dunkel"

  Scenario: Back after logout shows no portal page
    Given Anna had opened "Berichte"
    And she had logged out with "Abmelden"
    When she goes back in the browser
    Then the login page will be shown

  Scenario Outline: A narrow phone needs no sideways scrolling
    Given Anna had used a phone 360 pixels wide
    When she opens "<page>"
    Then the page will not scroll sideways

    Examples:
      | page          |
      | Übersicht     |
      | Berichte      |
      | Einstellungen |
