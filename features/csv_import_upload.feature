@db
Feature: Store the imported history

  Scenario: Importing twice creates no duplicates
    Given a power export and a daily export
    When they are imported twice
    Then the website will hold each interval and each day once
