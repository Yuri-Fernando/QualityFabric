# Business-readable specification (not attached to a BDD runner; tracked in the backlog).
Feature: Customer onboarding with mock CRM and billing
  As a telecom product owner
  I want consistent account, CRM, subscription and invoice records
  So that activation can be trusted

  @P0 @BR-001
  Scenario: Activated customer has one invoice
    Given an email that does not exist in the test system
    When the API receives a valid PRO account registration
    Then the API returns HTTP 201
    And the mock CRM and billing records are created
    And SQL reconciliation shows exactly one invoice of 9900 cents

  @P0 @BR-003
  Scenario: Replayed idempotency key does not create a second invoice
    Given an account creation with an idempotency key
    When the identical request is sent again
    Then the API returns HTTP 200
    And the original invoice id is returned

  @P0 @BR-005
  Scenario Outline: Unavailable provider does not create partial local data
    Given the local test mode is enabled
    When a valid account is requested with fault <fault>
    Then the API returns HTTP 503
    And the local account, CRM, billing and invoice tables remain unchanged
    Examples:
      | fault               |
      | crm_unavailable     |
      | billing_unavailable |
