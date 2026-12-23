Feature: Send the current values of house and car to the website

  Scenario: Current values of house and car arrive
    Given the inverter had reported 4000 W solar and 650 W house consumption
    And the car had been charging with 1400 W at 55 %
    When the collector takes a reading
    Then the website will receive these values as of that moment

  Scenario: Total generation includes the external generator
    Given the inverter had reported 3000 W from its strings and 1500 W from the external generator
    When the collector takes a reading
    Then the website will receive 4500 W solar

  Scenario: House consumption includes the external generator
    Given the inverter had reported 300 W consumption and 200 W from the external generator
    When the collector takes a reading
    Then the website will receive 500 W consumption

  Scenario Outline: The sign tells the direction of power
    Given the house had been <situation>
    When the collector takes a reading
    Then the website will receive <value>

    Examples:
      | situation                        | value        |
      | feeding 1200 W into the grid     | grid -1200   |
      | drawing 800 W from the grid      | grid 800     |
      | charging the battery with 600 W  | battery -600 |
      | discharging the battery with 500 W | battery 500 |

  Scenario: An unplugged car is reported without a charge level
    Given the car had been unplugged
    When the collector takes a reading
    Then the website will receive the car as not connected and not charging
    And the website will receive no charge level

  Scenario: A car evcc no longer flags as connected is reported as unplugged
    Given evcc had left the connected and charging flags of the unplugged car out of its reply
    When the collector takes a reading
    Then the website will receive the car as not connected and not charging
    And the website will receive no charge level

  Scenario: The charge level can be switched off
    Given the charge level had been switched off in the settings
    And the car had been plugged in at 55 %
    When the collector takes a reading
    Then the website will receive the car values without a charge level

  Scenario: House values arrive while evcc is unreachable
    Given evcc had been unreachable
    When the collector takes a reading
    Then the website will receive the house values
    And the website will receive no car values

  Scenario: Car values arrive while Home Assistant is unreachable
    Given Home Assistant had been unreachable
    When the collector takes a reading
    Then the website will receive the car values
    And the website will receive no house values

  Scenario: Nothing is sent when neither source answers
    Given evcc had been unreachable
    And Home Assistant had been unreachable
    When the collector takes a reading
    Then the website will receive nothing

  Scenario: An unreadable inverter value is left out
    Given Home Assistant had reported no value for grid power
    When the collector takes a reading
    Then the website will receive the car values
    And the website will receive the house values without grid power

  Scenario: A reported fault reaches the website
    Given the inverter had reported the fault code "0100"
    When the collector takes a reading
    Then the website will receive the fault "Störung (Code 0100)"

  Scenario: An unknown fault state is not reported as fault-free
    Given Home Assistant had reported no value for faults
    When the collector takes a reading
    Then the website will receive the house values without a fault list

  Scenario: Values missed during a website outage are not sent later
    Given the website had been unreachable while the inverter reported 4000 W solar
    And the inverter then reported 3500 W solar
    When the collector takes a reading
    Then the website will receive only 3500 W solar

  Scenario: A refused delivery does not stop the collector
    Given the website had refused the previous reading
    When the collector takes a reading
    Then the website will receive that reading
    And the log will name the refusal
