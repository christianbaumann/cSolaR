Feature: One gate run at a time in each checkout

  Scenario: Pushes in different checkouts run at the same time
    Given two checkouts of the repository
    When both push while the checks of the other are running
    Then every check will run in both

  Scenario: A second run in the same checkout waits
    Given the checks of a push were running
    When a forced push is started in the same checkout
    Then it will say that it is waiting
    And it will run no check until the first push has ended
    And every check will run after that

  Scenario: A state that passed during the wait is not checked again
    Given the checks of a push were running
    When the same commit is pushed again in the same checkout
    Then it will say that it is waiting
    And it will run no check at all

  Scenario: A skipped push does not wait
    Given a commit had passed every check on push
    And another run had held the lock of the checkout
    When the same commit is pushed again
    Then no check will run
    And the push will succeed

  Scenario: A push still wrapped in the old lock ends
    Given the old lock of all checkouts had been held around the push
    When the branch is pushed
    Then every check will run

  Scenario: A process left behind by a check does not hold the lock
    Given a check had left a process running
    When a forced push is made in the same checkout
    Then every check will run
