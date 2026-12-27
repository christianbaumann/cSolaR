Feature: Run the CI job locally on a prepared runner image

  Scenario: The image is built for the locked Playwright version
    Given package-lock.json had named Playwright 1.66.1
    When the CI job is run locally
    Then the runner image will be built for Playwright 1.66.1

  Scenario: A new Playwright version rebuilds the image
    Given the CI job had been run locally with Playwright 1.66.1
    And a commit had since changed package-lock.json to Playwright 1.67.0
    When the CI job is run locally
    Then the runner image will be built for Playwright 1.67.0

  Scenario: Unchanged versions ask for the same image
    Given the CI job had been run locally with Playwright 1.66.1
    When the CI job is run locally
    Then the image build will have the same inputs as before

  Scenario: An uncommitted Playwright version is ignored
    Given the last commit had named Playwright 1.66.1
    And package-lock.json had been changed to Playwright 1.67.0 without committing
    When the CI job is run locally
    Then the runner image will be built for Playwright 1.66.1

  Scenario: The image gets the ccsh version of the CI job
    Given ci.yml had named ccsh 2.5.0
    When the CI job is run locally
    Then the runner image will be built with ccsh 2.5.0

  Scenario: The CI job runs on the prepared image without pulling it
    Given the runner image had not existed in any registry
    When the CI job is run locally
    Then act will run the job on the image just built
    And act will not pull an image

  Scenario: A failed image build stops the run
    Given the runner image could not be built
    When the CI job is run locally
    Then the run will fail
    And act will not be started

  Scenario: A runner with ccsh installs nothing
    Given a runner had ccsh installed
    When the CI job sets up ccsh
    Then ccsh will not be installed again

  Scenario: A runner without ccsh installs it
    Given a runner had not had ccsh installed
    When the CI job sets up ccsh
    Then ccsh 2.5.0 will be installed
