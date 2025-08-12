# Insure360‑GH ERD (Mermaid)

```mermaid
erDiagram
    Party {{uuid party_id PK}} ||--o{ Policy : owns
    Product {{uuid product_id PK}} ||--o{ Policy : instantiates
    Policy {{uuid policy_id PK}} ||--o{ Cashflow : "generates"
    ContractGroup {{uuid group_id PK}} ||--o{ Cashflow : aggregates
    ContractGroup ||--|| CSM : "measured by"
    Cashflow }o--|| Curve : "discounted by"
    ContractGroup }o--|| RAParam : "RA parameters"
    Policy }o--o{ ReinsuranceHeld : "ceded via"
    JournalEntry }o--o{ ContractGroup : "posts by cohort"

    Party {{
      uuid party_id PK
      string type
    }}
    Product {{
      uuid product_id PK
      string line_of_business
      string ifrs17_model
      json pricing_rules
    }}
    Policy {{
      uuid policy_id PK
      uuid product_id FK
      uuid policyholder_id FK
      date inception_date
      date expiry_date
      string status
    }}
    ContractGroup {{
      uuid group_id PK
      uuid portfolio_id
      int  annual_cohort_year
      string onerous_flag
      string aggregation_basis
    }}
    Cashflow {{
      uuid cf_id PK
      uuid policy_id FK
      uuid group_id FK
      date cf_date
      string cf_type
      decimal amount
      string currency
    }}
    Curve {{
      uuid curve_id PK
      string type
      date as_of
      json term_structure
    }}
    RAParam {{
      uuid ra_id PK
      string method
      decimal confidence_level
      json assumptions
    }}
    CSM {{
      uuid csm_id PK
      uuid group_id FK
      decimal opening_csm
      decimal services_released
      decimal experience_adj
      decimal assumption_change
      decimal finance_accretion
      decimal closing_csm
    }}
    ReinsuranceHeld {{
      uuid ri_id PK
      string treaty_type
      decimal share
      date effective_from
      date effective_to
    }}
    JournalEntry {{
      uuid je_id PK
      date je_date
      string je_type
      json lines
      string oci_policy
      string posted_status
    }}
```

### Ops/Enterprise extensions

```mermaid
erDiagram
    Quote ||--o{ UWDecision : "evaluated by"
    Policy ||--o{ Claim : "may have"
    Claim ||--o{ Reserve : "has"
    Policy ||--o{ Billing : "billed by"
    Employee ||--o{ JournalEntry : "posted by"
    Lead ||--o{ Opportunity : "progresses to"
    Campaign ||--o{ Lead : "generates"

    Quote {{uuid quote_id PK, uuid product_id, uuid party_id, decimal premium_indicative}}
    UWDecision {{uuid decision_id PK, uuid quote_id FK, string decision, string reason}}
    Claim {{uuid claim_id PK, uuid policy_id FK, date loss_date, string description, string status}}
    Reserve {{uuid reserve_id PK, uuid claim_id FK, decimal amount, string currency}}
    Billing {{uuid bill_id PK, uuid policy_id FK, decimal amount, string method}}
    Employee {{uuid employee_id PK, string name, string role, date start_date}}
    Lead {{uuid lead_id PK, string name, string contact, string source}}
    Opportunity {{uuid opp_id PK, uuid lead_id FK, string stage, decimal value}}
    Campaign {{uuid campaign_id PK, string name, date start_date, string channel, decimal budget}}
```
