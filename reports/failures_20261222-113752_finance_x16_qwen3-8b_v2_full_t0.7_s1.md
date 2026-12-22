# Failures: qwen3:8b / v2 / full / 1992 nodes / T=0.7 seed 1

Run `20261222-113752_finance_x16_qwen3-8b_v2_full_t0.7_s1`: 4 of 43 questions failed.

Tags are automatic first guesses. Read each trace and correct them.

## fin-030 (hard, exposure)

**Q:** If Junilhaven Logistics defaults, which banks are exposed because they lend to Junilhaven Logistics or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Zelton Bank', 'Hartarcroft Bank', 'Lunorfield Bank']

**Got:** ['Lunorfield Bank']

**Tags:** incomplete_answer  |  F1 0.50  |  steps 5

Missing ids: ['B010', 'B106']  

Trace:

1. `find_entity` {"name": "Junilhaven Logistics"} -> {"matches": [{"name": "Junilhaven Logistics", "id": "C0707", "type": "company"}, {"name": "Lunilhaven Logistics", "id": "C1091", "type": "company"}, {"name": "Junhaven Logistics", "id": "C0274", "type
2. `get_neighbors` {"entity": "Junilhaven Logistics", "relation": "country"} -> {"entity": "Junilhaven Logistics", "relation": "country", "results": [{"name": "United States", "id": "K07"}]}
3. `subsidiaries` {"entity": "Junilhaven Logistics"} -> {"entity": "Junilhaven Logistics", "subsidiaries": [{"name": "Calilton Energy", "id": "C0939", "parent": "Junilhaven Logistics", "parent_pct": 100}]}
4. `get_neighbors` {"entity": "Calilton Energy", "relation": "lenders"} -> {"entity": "Calilton Energy", "relation": "lenders", "results": [{"name": "Lunorfield Bank", "id": "B145", "amount_m": 100}]}

Model explanation: Lunorfield Bank is exposed because it lends to Calilton Energy, a subsidiary of Junilhaven Logistics.

## fin-032 (hard, exposure)

**Q:** If Ivoanholm Software defaults, which banks are exposed because they lend to Ivoanholm Software or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Quillfield Bank', 'Fenarvale Bank']

**Got:** ['Quillfield Bank']

**Tags:** incomplete_answer  |  F1 0.67  |  steps 5

Missing ids: ['B146']  

Trace:

1. `find_entity` {"name": "Ivoanholm Software"} -> {"matches": [{"name": "Ivoanholm Software", "id": "C0569", "type": "company"}, {"name": "Ivoarholm Software", "id": "C1236", "type": "company"}, {"name": "Verorholm Software", "id": "C1014", "type": "
2. `get_neighbors` {"entity": "Ivoanholm Software", "relation": "country"} -> {"entity": "Ivoanholm Software", "relation": "country", "results": [{"name": "United States", "id": "K07"}]}
3. `subsidiaries` {"entity": "Ivoanholm Software"} -> {"entity": "Ivoanholm Software", "subsidiaries": [{"name": "Asharvale Logistics", "id": "C1177", "parent": "Ivoanholm Software", "parent_pct": 100}]}
4. `get_neighbors` {"entity": "Asharvale Logistics", "relation": "lenders"} -> {"entity": "Asharvale Logistics", "relation": "lenders", "results": [{"name": "Quillfield Bank", "id": "B058", "amount_m": 150}]}

Model explanation: Quillfield Bank is exposed because it lends to Asharvale Logistics, a subsidiary of Ivoanholm Software.

## fin-039 (hard, sanctions)

**Q:** Is Ashanmore Group sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. Answer yes or no.

**Expected:** ['no']

**Got:** ['yes']

**Tags:** ignored_tool_result, wrong_yes_no  |  F1 0.00  |  steps 3


Trace:

1. `find_entity` {"name": "Ashanmore Group"} -> {"matches": [{"name": "Ashanmore Group", "id": "C0004", "type": "company"}, {"name": "Ivoanmore Group", "id": "C0115", "type": "company"}, {"name": "Ashorhaven Group", "id": "C0116", "type": "company"
2. `sanctions_check` {"entity": "Ashanmore Group"} -> {"entity": "Ashanmore Group", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 49, "sanctioned_owners": [{"name": "Ines Falkner", "pct": 49}]}

Model explanation: Ashanmore Group is sanctioned under the 50% rule because sanctioned entities own 49% of it.

## fin-043 (hard, sanctioned_borrowers)

**Q:** Which of the companies that Fenarholm Bank lends to are sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. If none are, answer with an empty list.

**Expected:** []

**Got:** ['Ivoirstone Construction', 'Elmilfield Mining']

**Tags:** hallucinated_entity, extra_items  |  F1 0.00  |  steps 13

Extra ids: ['C0888']  
Not in graph: ['Ivoirstone Construction']  

Trace:

1. `find_entity` {"name": "Fenarholm Bank"} -> {"matches": [{"name": "Fenarholm Bank", "id": "B013", "type": "bank"}, {"name": "Fenenholm Bank", "id": "B147", "type": "bank"}, {"name": "Talenholm Bank", "id": "B088", "type": "bank"}, {"name": "Sar
2. `get_neighbors` {"entity": "Fenarholm Bank", "relation": "borrowers"} -> {"entity": "Fenarholm Bank", "relation": "borrowers", "results": [{"name": "Ivoorstone Construction", "id": "C0481", "amount_m": 50}, {"name": "Dalanbridge Software", "id": "C0579", "amount_m": 100}, 
3. `sanctions_check` {"entity": "Ivoorstone Construction"} -> {"entity": "Ivoorstone Construction", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 5, "sanctioned_owners": [{"name": "Quillwood Holdings", "pct":
4. `sanctions_check` {"entity": "Dalanbridge Software"} -> {"entity": "Dalanbridge Software", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
5. `sanctions_check` {"entity": "Noresgate Construction"} -> {"entity": "Noresgate Construction", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
6. `sanctions_check` {"entity": "Ivomore Mining"} -> {"entity": "Ivomore Mining", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
7. `sanctions_check` {"entity": "Holorvale Mining"} -> {"entity": "Holorvale Mining", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
8. `sanctions_check` {"entity": "Elmilfield Mining"} -> {"entity": "Elmilfield Mining", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 43, "sanctioned_owners": [{"name": "Rosfield Holdings", "pct": 43}]}
9. `sanctions_check` {"entity": "Calgate Pharma"} -> {"entity": "Calgate Pharma", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
10. `sanctions_check` {"entity": "Talgate Telecom"} -> {"entity": "Talgate Telecom", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
11. `sanctions_check` {"entity": "Penilcroft Construction"} -> {"entity": "Penilcroft Construction", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}
12. `sanctions_check` {"entity": "Dunanbury Software"} -> {"entity": "Dunanbury Software", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 0, "sanctioned_owners": []}

Model explanation: These companies are sanctioned under the 50% rule due to ownership by sanctioned entities.
