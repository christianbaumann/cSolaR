Feature: Load the history exported from the former portal

  Scenario: Power values are converted to watts and UTC
    Given a power export had held PV 2.5 kW and grid -1.2 kW at "01.06.2025 12:00"
    When the exports are imported
    Then the website will receive for "2025-06-01T10:00:00Z" pv 2500 and grid -1200

  Scenario: An empty cell stays unknown
    Given a power export had held a row without external power
    When the exports are imported
    Then the website will receive that interval without external power

  Scenario: The rows decide the date, not the file name
    Given "Energie-2025-06-03.csv" had held power rows of "01.06.2025"
    When the exports are imported
    Then the website will receive intervals of "2025-06-01" only

  Scenario: The power export wins over another file
    Given "Leistung-2025-06-01.csv" had held PV 2 kW at "01.06.2025 12:00"
    And "Energie-2025-06-02.csv" had held PV 1 kW at "01.06.2025 12:00"
    When the exports are imported
    Then the website will receive for "2025-06-01T10:00:00Z" pv 2000

  Scenario: The later of two rows with the same time wins
    Given a power export had held PV 1 kW and then 2 kW at "01.06.2025 12:00"
    When the exports are imported
    Then the website will receive for "2025-06-01T10:00:00Z" pv 2000
    And the summary will report 1 conflicting interval

  Scenario: Both hours of the autumn change are kept
    Given a power export had held 1 kW at "26.10.2025 02:00" and, an hour of rows later, 2 kW
    When the exports are imported
    Then the website will receive for "2025-10-26T00:00:00Z" pv 1000
    And the website will receive for "2025-10-26T01:00:00Z" pv 2000

  Scenario: Daily energy is imported in kWh
    Given a daily export had held PV 30.5 and feed-in 12 for "01.10.2025"
    When the exports are imported
    Then the website will receive for the day "2025-10-01" pv_kwh 30.5 and feed_in_kwh 12

  Scenario: An unreadable file stops the import before anything is sent
    Given a power export had held PV 2 kW at "01.06.2025 12:00"
    And "Leistung-2025-06-02.csv" had held an unknown header
    When the exports are imported
    Then the import will fail naming "Leistung-2025-06-02.csv"
    And the website will receive nothing

  Scenario: A dry run writes payloads and sends nothing
    Given power exports had held rows of "01.06.2025" and "03.06.2025"
    When the exports are imported as a dry run
    Then the payloads will be written to disk
    And the website will receive nothing
    And the summary will report 2 power days and 1 missing

  Scenario: A refused upload stops the import
    Given a power export had held PV 2 kW at "01.06.2025 12:00"
    And a daily export had held PV 30.5 and feed-in 12 for "01.10.2025"
    And the website had refused the token
    When the exports are imported
    Then the import will fail after one request
