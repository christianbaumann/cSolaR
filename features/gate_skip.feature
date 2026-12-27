Feature: Skip checks for a file state that already passed

  Scenario: A passed state is not checked again
    Given a commit had passed every check on push
    And Docker and the database had been stopped
    When the same commit is pushed again
    Then no check will run
    And the push will succeed
    And the message will say that this state already passed

  Scenario Outline: A change to documents only is not checked
    Given a commit had passed every check on push
    And a commit changing only "<file>" had been added
    When the branch is pushed
    Then no check will run

    Examples:
      | file                                  |
      | README.md                             |
      | .agents/changes/demo/tasks/01-demo.md |
      | .agents/changes/demo/notes.txt        |

  Scenario Outline: A change to any other file is checked
    Given a commit had passed every check on push
    And a commit changing only "<file>" had been added
    When the branch is pushed
    Then every check will run

    Examples:
      | file                     |
      | web/public/index.php     |
      | third_party/demo/LICENSE |

  Scenario Outline: Uncommitted work is checked and not recorded
    Given a commit had passed every check on push
    And the file "web/public/index.php" had been <state>
    When the branch is pushed twice
    Then every check will run both times

    Examples:
      | state                 |
      | edited, not committed |
      | created, not tracked  |

  Scenario: A failed push is not remembered
    Given a check had failed on the push of a commit
    When the same commit is pushed again
    Then every check will run

  Scenario: A commit made during the checks is not recorded
    Given a new commit had been made while the checks of a push ran
    When that commit is pushed
    Then every check will run

  Scenario: A pass in one worktree counts in another
    Given a commit had passed every check on push in a task worktree
    When the same commit is pushed from the feature worktree
    Then no check will run

  Scenario: A full run can be forced
    Given a commit had passed every check on push
    When the commit is pushed with CSOLAR_FULL=1
    Then every check will run

  Scenario: The pull request gate runs on a passed state
    Given a commit had passed every check on push
    When the pull request gate is run on that commit
    Then the CI job will run

  Scenario: A passed pull request gate spares the next push
    Given a commit had passed the pull request gate
    When that commit is pushed
    Then no check will run

  Scenario: A failed forced run takes the pass back
    Given a commit had passed every check on push
    And a forced run of that commit had failed
    When the same commit is pushed again
    Then every check will run

  Scenario: An interrupted forced run takes the pass back
    Given a commit had passed every check on push
    And a forced run of that commit had been killed
    When the same commit is pushed again
    Then every check will run

  Scenario: A failed forced run with uncommitted work takes the pass back
    Given a commit had passed every check on push
    And a forced run with an uncommitted change had failed
    And the change had been undone
    When the same commit is pushed again
    Then every check will run

  Scenario: A failed pull request gate takes the pass back
    Given a commit had passed every check on push
    And the pull request gate had failed on that commit
    When the same commit is pushed again
    Then every check will run

  Scenario: A passed forced run is remembered again
    Given a commit had passed every check on push
    And a forced run of that commit had passed
    When the same commit is pushed again
    Then no check will run
