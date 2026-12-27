Feature: Run the check groups of a push side by side

  The groups are Python, PHP, JavaScript and the browser tests.

  Scenario: The groups run at the same time
    When a commit is pushed
    Then the limits and the hosting image will have been checked first
    And every group will have been running at the same time
    And the push will succeed

  Scenario: Each group is printed as a whole
    Given every group had written two lines, taking turns with the others
    When the commit is pushed
    Then the two lines of each group will be printed together

  Scenario: A failing group fails the push after all have ended
    Given the Python tests had failed at once, with a message
    And the other groups had taken longer
    When the commit is pushed
    Then the push will fail
    And the message of the Python tests will be printed
    And every other group will have ended

  Scenario: Every failing group is reported
    Given the Python and the browser tests had failed, each with a message
    When the commit is pushed
    Then the push will fail
    And both messages will be printed
    And the failed groups "python e2e" will be named

  Scenario: A failed first check starts no group
    Given the limits had not been met
    When the commit is pushed
    Then the push will fail
    And no group will have been started

  Scenario: No group holds the lock of the checkout
    When a commit is pushed by groups that refuse to hold the lock
    Then the push will succeed

  Scenario: An interrupted push leaves no process behind
    Given every group had been busy with a push
    When the push is interrupted with Ctrl-C
    Then no process of the push will be left
    And the lock of the checkout will be free
    And the next push will run every check

  Scenario: An interrupted group starts nothing more
    Given a group had been busy with a tool that ends successfully when interrupted
    When the push is interrupted with Ctrl-C
    Then the group will not go on to its next tool

  Scenario: A process that ignores the interrupt is killed
    Given a group had been busy with a tool that ignores the interrupt
    When the push is interrupted with Ctrl-C
    Then no process of the push will be left
