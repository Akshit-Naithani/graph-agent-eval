# Failures: qwen3:8b / v2 / full / 504 nodes / T=0.7 seed 1

Run `20261221-215922_finance_x4_qwen3-8b_v2_full_t0.7_s1`: 3 of 43 questions failed.

Tags are automatic first guesses. Read each trace and correct them.

## fin-031 (hard, exposure)

**Q:** If Ashorfield Telecom defaults, which banks are exposed because they lend to Ashorfield Telecom or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Quillgate Bank', 'Verorgate Bank', 'Quillstone Bank', 'Ivoorbury Bank']

**Got:** ['Quillstone Bank', 'Quillgate Bank', 'Ivorbury Bank', 'Verorgate Bank']

**Tags:** hallucinated_entity, wrong_items  |  F1 0.75  |  steps 8

Missing ids: ['B36']  
Not in graph: ['Ivorbury Bank']  

Trace:

1. `find_entity` {"name": "Ashorefield Telecom"} -> {"matches": [{"name": "Ashorfield Telecom", "id": "C149", "type": "company"}, {"name": "Elmarfield Telecom", "id": "C195", "type": "company"}, {"name": "Ashilton Telecom", "id": "C229", "type": "compa
2. `get_neighbors` {"entity": "Ashorfield Telecom", "relation": "country"} -> {"entity": "Ashorfield Telecom", "relation": "country", "results": [{"name": "Germany", "id": "K02"}]}
3. `subsidiaries` {"entity": "Ashorfield Telecom"} -> {"entity": "Ashorfield Telecom", "subsidiaries": [{"name": "Saranholm Telecom", "id": "C292", "parent": "Ashorfield Telecom", "parent_pct": 100}, {"name": "Fenmere Software", "id": "C294", "parent": "
4. `get_neighbors` {"entity": "Ashorfield Telecom", "relation": "lenders"} -> {"entity": "Ashorfield Telecom", "relation": "lenders", "results": [{"name": "Quillstone Bank", "id": "B30", "amount_m": 40}]}
5. `get_neighbors` {"entity": "Saranholm Telecom", "relation": "lenders"} -> {"entity": "Saranholm Telecom", "relation": "lenders", "results": [{"name": "Quillgate Bank", "id": "B15", "amount_m": 40}, {"name": "Ivoorbury Bank", "id": "B36", "amount_m": 40}]}
6. `get_neighbors` {"entity": "Fenmere Software", "relation": "lenders"} -> {"entity": "Fenmere Software", "relation": "lenders", "results": [{"name": "Quillgate Bank", "id": "B15", "amount_m": 25}, {"name": "Verorgate Bank", "id": "B16", "amount_m": 75}]}
7. `get_neighbors` {"entity": "Belangate Construction", "relation": "lenders"} -> {"entity": "Belangate Construction", "relation": "lenders", "results": []}

Model explanation: These banks are exposed as they lend to Ashorfield Telecom or its subsidiaries.

## fin-032 (hard, exposure)

**Q:** If Kesorhaven Group defaults, which banks are exposed because they lend to Kesorhaven Group or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Beleswick Bank', 'Zelorton Bank', 'Sararfield Bank', 'Quillgate Bank', 'Talorwood Bank', 'Ivoorbury Bank']

**Got:** ['Beleswick Bank', 'Sararfield Bank', 'Talorwood Bank', 'Zelorton Bank', 'Ivoirbury Bank', 'Quillgate Bank']

**Tags:** hallucinated_entity, wrong_items  |  F1 0.83  |  steps 8

Missing ids: ['B36']  
Not in graph: ['Ivoirbury Bank']  

Trace:

1. `find_entity` {"name": "Kesorhaven Group"} -> {"matches": [{"name": "Kesorhaven Group", "id": "C012", "type": "company"}, {"name": "Kesmore Group", "id": "C016", "type": "company"}, {"name": "Kesorton Group", "id": "C002", "type": "company"}, {"n
2. `subsidiaries` {"entity": "Kesorhaven Group"} -> {"entity": "Kesorhaven Group", "subsidiaries": [{"name": "Hartorbridge Software", "id": "C095", "parent": "Kesorhaven Group", "parent_pct": 59}, {"name": "Fenesbridge Construction", "id": "C192", "par
3. `get_neighbors` {"entity": "Kesorhaven Group", "relation": "lenders"} -> {"entity": "Kesorhaven Group", "relation": "lenders", "results": [{"name": "Beleswick Bank", "id": "B01", "amount_m": 20}, {"name": "Sararfield Bank", "id": "B06", "amount_m": 75}, {"name": "Talorwood
4. `get_neighbors` {"entity": "Hartorbridge Software", "relation": "lenders"} -> {"entity": "Hartorbridge Software", "relation": "lenders", "results": []}
5. `get_neighbors` {"entity": "Fenesbridge Construction", "relation": "lenders"} -> {"entity": "Fenesbridge Construction", "relation": "lenders", "results": [{"name": "Zelorton Bank", "id": "B02", "amount_m": 5}, {"name": "Ivoorbury Bank", "id": "B36", "amount_m": 20}]}
6. `get_neighbors` {"entity": "Kesilvale Software", "relation": "lenders"} -> {"entity": "Kesilvale Software", "relation": "lenders", "results": []}
7. `get_neighbors` {"entity": "Ulenholm Energy", "relation": "lenders"} -> {"entity": "Ulenholm Energy", "relation": "lenders", "results": [{"name": "Quillgate Bank", "id": "B15", "amount_m": 25}]}

Model explanation: These banks are exposed because they lend to Kesorhaven Group or its subsidiaries.

## fin-039 (hard, sanctions)

**Q:** Is Penilfield Group sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. Answer yes or no.

**Expected:** ['no']

**Got:** ['yes']

**Tags:** ignored_tool_result, wrong_yes_no  |  F1 0.00  |  steps 3


Trace:

1. `find_entity` {"name": "Penilfield Group"} -> {"matches": [{"name": "Penilfield Group", "id": "C004", "type": "company"}, {"name": "Penanfield Group", "id": "C028", "type": "company"}, {"name": "Elmesfield Group", "id": "C057", "type": "company"}
2. `sanctions_check` {"entity": "Penilfield Group"} -> {"entity": "Penilfield Group", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 49, "sanctioned_owners": [{"name": "Felix Jandreau", "pct": 49}]}

Model explanation: Penilfield Group is sanctioned under the 50% rule because sanctioned entities together directly own 50% or more of it.
