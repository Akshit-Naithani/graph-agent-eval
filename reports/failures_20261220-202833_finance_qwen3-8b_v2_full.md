# Failures: qwen3:8b / v2 / full (steps20)

Run `20261220-202833_finance_qwen3-8b_v2_full`: 3 of 43 questions failed.

Tags are automatic first guesses. Read each trace and correct them.

## fin-026 (medium, borrowers_in_country)

**Q:** Which companies that Fenwick Bank lends to are incorporated in Ireland?

**Expected:** ['Galwick Construction', 'Brammere Retail']

**Got:** ['Brammere Retail']

**Tags:** incomplete_answer  |  F1 0.67  |  steps 7

Missing ids: ['C030']  

Trace:

1. `find_entity` {"name": "Fenwick Bank"} -> {"matches": [{"name": "Fenwick Bank", "id": "B01", "type": "bank"}]}
2. `get_neighbors` {"entity": "Fenwick Bank", "relation": "borrowers"} -> {"entity": "Fenwick Bank", "relation": "borrowers", "results": [{"name": "Corford Holdings", "id": "C004", "amount_m": 10}, {"name": "Holwood Holdings", "id": "C008", "amount_m": 15}, {"name": "Holfie
3. `get_neighbors` {"entity": "Holfield Logistics", "relation": "country"} -> {"entity": "Holfield Logistics", "relation": "country", "results": [{"name": "Netherlands", "id": "K03"}]}
4. `get_neighbors` {"entity": "Belfield Retail", "relation": "country"} -> {"entity": "Belfield Retail", "relation": "country", "results": [{"name": "United States", "id": "K07"}]}
5. `get_neighbors` {"entity": "Kesvale Software", "relation": "country"} -> {"entity": "Kesvale Software", "relation": "country", "results": [{"name": "Luxembourg", "id": "K04"}]}
6. `get_neighbors` {"entity": "Brammere Retail", "relation": "country"} -> {"entity": "Brammere Retail", "relation": "country", "results": [{"name": "Ireland", "id": "K05"}]}

Model explanation: Brammere Retail is a company that Fenwick Bank lends to and is incorporated in Ireland.

## fin-028 (medium, borrowers_in_country)

**Q:** Which companies that Sarstone Bank lends to are incorporated in Germany?

**Expected:** ['Holford Shipping', 'Dunvale Construction']

**Got:** ['Holford Shipping']

**Tags:** incomplete_answer  |  F1 0.67  |  steps 6

Missing ids: ['C071']  

Trace:

1. `find_entity` {"name": "Sarstone Bank"} -> {"matches": [{"name": "Sarstone Bank", "id": "B04", "type": "bank"}, {"name": "Oakstone Bank", "id": "B09", "type": "bank"}, {"name": "Holstone Bank", "id": "B07", "type": "bank"}, {"name": "Marcroft 
2. `get_neighbors` {"entity": "Sarstone Bank", "relation": "borrowers"} -> {"entity": "Sarstone Bank", "relation": "borrowers", "results": [{"name": "Talmore Holdings", "id": "C013", "amount_m": 25}, {"name": "Kescroft Energy", "id": "C027", "amount_m": 5}, {"name": "Holford
3. `get_neighbors` {"entity": "Talmore Holdings", "relation": "country"} -> {"entity": "Talmore Holdings", "relation": "country", "results": [{"name": "Ireland", "id": "K05"}]}
4. `get_neighbors` {"entity": "Kescroft Energy", "relation": "country"} -> {"entity": "Kescroft Energy", "relation": "country", "results": [{"name": "United Kingdom", "id": "K01"}]}
5. `get_neighbors` {"entity": "Holford Shipping", "relation": "country"} -> {"entity": "Holford Shipping", "relation": "country", "results": [{"name": "Germany", "id": "K02"}]}

Model explanation: Holford Shipping is a company that Sarstone Bank lends to and is incorporated in Germany.

## fin-039 (hard, sanctions)

**Q:** Is Corford Holdings sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. Answer yes or no.

**Expected:** ['no']

**Got:** ['yes']

**Tags:** ignored_tool_result, wrong_yes_no  |  F1 0.00  |  steps 3


Trace:

1. `find_entity` {"name": "Corford Holdings"} -> {"matches": [{"name": "Corford Holdings", "id": "C004", "type": "company"}, {"name": "Holwood Holdings", "id": "C008", "type": "company"}, {"name": "Talmore Holdings", "id": "C013", "type": "company"}
2. `sanctions_check` {"entity": "Corford Holdings"} -> {"entity": "Corford Holdings", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 49, "sanctioned_owners": [{"name": "Umar Grisham", "pct": 49}]}

Model explanation: Corford Holdings is sanctioned under the 50% rule because sanctioned entities own 49% of it.
