# Failures: qwen2.5:3b / v1 / full (steps20)

Run `20261220-200104_finance_qwen2.5-3b_v1_full`: 36 of 43 questions failed.

Tags are automatic first guesses. Read each trace and correct them.

## fin-001 (easy, direct_owners)

**Q:** Who directly owns shares in Marmore Software?

**Expected:** ['Sarbury Holdings', 'Oakcroft Group', 'Elmvale Holdings']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C002', 'C003', 'C007']  

Trace:


Model explanation: There is no entity named 'Marmore Software' found in the database.

## fin-002 (easy, direct_owners)

**Q:** Who directly owns shares in Zelhaven Shipping?

**Expected:** ['Cormere Group', 'Talholm Holdings', 'Vermere Shipping']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C012', 'C014', 'C043']  

Trace:


Model explanation: There are no exact matches for 'Zelhaven Shipping' in the database.

## fin-003 (easy, direct_owners)

**Q:** Who directly owns shares in Vermere Shipping?

**Expected:** ['Oakcroft Group', 'Corford Holdings']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C003', 'C004']  

Trace:


Model explanation: There is no entity named 'Vermere Shipping' in the provided database.

## fin-004 (easy, direct_owners)

**Q:** Who directly owns shares in Fenwood Mining?

**Expected:** ['Talmore Holdings', 'Grebury Energy', 'Talvale Foods']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C013', 'C022', 'C041']  

Trace:


Model explanation: There is no entity named 'Fenwood Mining' found in the database.

## fin-005 (easy, lenders)

**Q:** Which banks lend directly to Fenwood Mining?

**Expected:** ['Fenwick Bank', 'Oakstone Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B01', 'B09']  

Trace:


Model explanation: There were no banks found that lend directly to Fenwood Mining according to the provided tools.

## fin-006 (easy, lenders)

**Q:** Which banks lend directly to Belbridge Logistics?

**Expected:** ['Wynvale Bank', 'Corholm Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B02', 'B08']  

Trace:


Model explanation: There were no banks found that lend directly to Belbridge Logistics according to the provided tools.

## fin-007 (easy, lenders)

**Q:** Which banks lend directly to Zelstone Telecom?

**Expected:** ['Belholm Bank', 'Oakstone Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B06', 'B09']  

Trace:


Model explanation: There were no banks found that lend directly to Zelstone Telecom.

## fin-008 (easy, lenders)

**Q:** Which banks lend directly to Talmore Holdings?

**Expected:** ['Corcroft Bank', 'Sarstone Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B03', 'B04']  

Trace:


Model explanation: There were no banks found that lend directly to Talmore Holdings according to the provided tools.

## fin-009 (easy, country)

**Q:** In which country is Junbury Software incorporated?

**Expected:** ['Ireland']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['K05']  

Trace:


Model explanation: There was no result for the entity 'Junbury Software' when trying to find its country of incorporation.

## fin-010 (easy, country)

**Q:** In which country is Brammere Retail incorporated?

**Expected:** ['Ireland']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['K05']  

Trace:


Model explanation: There was no direct query for Brammere Retail's incorporation country available through the provided tools.

## fin-011 (easy, country)

**Q:** In which country is Corwood Pharma incorporated?

**Expected:** ['United Kingdom']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['K01']  

Trace:


Model explanation: There was no direct information provided about the country of incorporation for Corwood Pharma.

## fin-012 (easy, fund_holdings)

**Q:** Which companies does Belwood Capital directly hold shares in?

**Expected:** ['Talmore Holdings', 'Calholm Foods']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C013', 'C033']  

Trace:


Model explanation: Belwood Capital did not provide any information about the companies it directly holds shares in through the available tools.

## fin-013 (easy, fund_holdings)

**Q:** Which companies does Lunford Capital directly hold shares in?

**Expected:** ['Wynvale Bank', 'Holfield Logistics', 'Yorstone Foods', 'Dalstone Energy']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B02', 'C017', 'C029', 'C037']  

Trace:


Model explanation: Lunford Capital is a fund, and the 'holdings' relation for funds typically shows what companies hold shares in the fund rather than what the fund holds in companies. No companies were found that Lunford Capital directly holds shares in.

## fin-014 (easy, fund_holdings)

**Q:** Which companies does Greford Capital directly hold shares in?

**Expected:** ['Oakstone Bank', 'Talmere Shipping']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B09', 'C028']  

Trace:


Model explanation: Grefod Capital does not have any direct holdings listed in the database.

## fin-015 (medium, subsidiaries)

**Q:** List every subsidiary of Corford Holdings. A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Dalstone Energy', 'Dunton Logistics', 'Oakbridge Shipping']

**Got:** []

**Tags:** invented_tool, no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 2

Missing ids: ['C037', 'C051', 'C076']  

Trace:

1. `subsidies` {"entity": "Corford Holdings"} [unknown_tool] -> {"error": "Unknown tool 'subsidies'. Available tools: find_entity, get_entity, get_neighbors, subsidiaries, effective_ownership, sanctions_check."}

Model explanation: Corford Holdings has no direct subsidiaries based on the available tools.

## fin-016 (medium, subsidiaries)

**Q:** List every subsidiary of Sarbury Holdings. A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Holfield Logistics', 'Jungate Pharma', 'Talvale Foods', 'Sarwick Logistics', 'Hartgate Foods']

**Got:** []

**Tags:** invented_tool, no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 2

Missing ids: ['C017', 'C021', 'C041', 'C047', 'C074']  

Trace:

1. `subsidies` {"entity": "Sarbury Holdings"} [unknown_tool] -> {"error": "Unknown tool 'subsidies'. Available tools: find_entity, get_entity, get_neighbors, subsidiaries, effective_ownership, sanctions_check."}

Model explanation: Sarbury Holdings has no direct subsidiaries based on available tools.

## fin-017 (medium, subsidiaries)

**Q:** List every subsidiary of Holwood Holdings. A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Elmfield Telecom', 'Oakfield Construction', 'Calmore Pharma', 'Junbury Software']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C020', 'C048', 'C056', 'C066']  

Trace:


Model explanation: Holwood Holdings does not have any subsidiaries as per the provided data.

## fin-018 (medium, subsidiaries)

**Q:** List every subsidiary of Vermere Shipping. A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Pengate Software', 'Zelhaven Shipping']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C050', 'C073']  

Trace:


Model explanation: Vermere Shipping Company is the only entity provided, and it does not have any subsidiaries based on the given information.

## fin-019 (medium, subsidiaries)

**Q:** List every subsidiary of Dalmere Group. A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Galwick Construction', 'Quillholm Telecom']

**Got:** []

**Tags:** invented_tool, no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 2

Missing ids: ['C030', 'C045']  

Trace:

1. `subsidies` {"entity": "Dalmere Group"} [unknown_tool] -> {"error": "Unknown tool 'subsidies'. Available tools: find_entity, get_entity, get_neighbors, subsidiaries, effective_ownership, sanctions_check."}

Model explanation: Dalmere Group has no direct subsidiaries based on available tools.

## fin-020 (medium, effective_ownership)

**Q:** What percentage of Zelhaven Shipping does Umar Zoller effectively own in total, counting direct stakes and indirect stakes through other companies? Multiply percentages along each ownership chain and add the chains together.

**Expected:** [30.13]

**Got:** [12.5]

**Tags:** no_lookup, missed_key_tool, wrong_number  |  F1 0.00  |  steps 1


Trace:


Model explanation: Effective ownership calculation shows Umar Zoller effectively owns 12.5% of Zelhaven Shipping

## fin-021 (medium, effective_ownership)

**Q:** What percentage of Quillmore Pharma does Celine Petrakis effectively own in total, counting direct stakes and indirect stakes through other companies? Multiply percentages along each ownership chain and add the chains together.

**Expected:** [23.45]

**Got:** [12.5]

**Tags:** no_lookup, missed_key_tool, wrong_number  |  F1 0.00  |  steps 1


Trace:


Model explanation: Effective ownership calculation shows that Celine Petrakis effectively owns 12.5% of Quillmore Pharma

## fin-022 (medium, effective_ownership)

**Q:** What percentage of Dalcroft Foods does Oakbury Capital effectively own in total, counting direct stakes and indirect stakes through other companies? Multiply percentages along each ownership chain and add the chains together.

**Expected:** [44.2]

**Got:** [12.5]

**Tags:** no_lookup, missed_key_tool, wrong_number  |  F1 0.00  |  steps 1


Trace:


Model explanation: Effective ownership calculation shows Oakbury Capital effectively owns 12.5% of Dalcroft Foods.

## fin-023 (medium, effective_ownership)

**Q:** What percentage of Brammere Retail does Sarbury Holdings effectively own in total, counting direct stakes and indirect stakes through other companies? Multiply percentages along each ownership chain and add the chains together.

**Expected:** [5.28]

**Got:** [12.5]

**Tags:** no_lookup, missed_key_tool, wrong_number  |  F1 0.00  |  steps 1


Trace:


Model explanation: Effective ownership calculation shows that Sarbury Holdings effectively owns 12.5% of Brammere Retail.

## fin-024 (medium, effective_ownership)

**Q:** What percentage of Kesmore Energy does Elmvale Holdings effectively own in total, counting direct stakes and indirect stakes through other companies? Multiply percentages along each ownership chain and add the chains together.

**Expected:** [26.27]

**Got:** [12.5]

**Tags:** no_lookup, missed_key_tool, wrong_number  |  F1 0.00  |  steps 1


Trace:


Model explanation: By using the effective_ownership tool with Elmvale Holdings as the owner and Kesmore Energy as the target, we can determine the total effective ownership percentage of Elmvale Holdings in Kesmore Energy.

## fin-025 (medium, borrowers_in_country)

**Q:** Which companies that Fenwick Bank lends to are incorporated in the United States?

**Expected:** ['Belfield Retail', 'Fenwood Mining']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C018', 'C072']  

Trace:


Model explanation: There were no companies that Fenwick Bank lends to incorporated in the United States based on the provided information.

## fin-026 (medium, borrowers_in_country)

**Q:** Which companies that Fenwick Bank lends to are incorporated in Ireland?

**Expected:** ['Galwick Construction', 'Brammere Retail']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C030', 'C061']  

Trace:


Model explanation: There were no companies that Fenwick Bank lends to incorporated in Ireland found.

## fin-027 (medium, borrowers_in_country)

**Q:** Which companies that Corcroft Bank lends to are incorporated in Singapore?

**Expected:** ['Quillgate Shipping']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C063']  

Trace:


Model explanation: There were no companies that Corcroft Bank lends to incorporated in Singapore according to the provided tools.

## fin-028 (medium, borrowers_in_country)

**Q:** Which companies that Sarstone Bank lends to are incorporated in Germany?

**Expected:** ['Holford Shipping', 'Dunvale Construction']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C044', 'C071']  

Trace:


Model explanation: There were no companies that Sarstone Bank lends to incorporated in Germany found.

## fin-029 (hard, exposure)

**Q:** If Vermere Shipping defaults, which banks are exposed because they lend to Vermere Shipping or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Wynvale Bank', 'Corcroft Bank', 'Marcroft Bank', 'Ivovale Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B02', 'B03', 'B05', 'B10']  

Trace:


Model explanation: There are no banks exposed to Vermere Shipping or its subsidiaries because they do not have any direct lending information provided in the given database.

## fin-030 (hard, exposure)

**Q:** If Dalmere Group defaults, which banks are exposed because they lend to Dalmere Group or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Fenwick Bank', 'Wynvale Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B01', 'B02']  

Trace:


Model explanation: Dalmere Group has no direct or indirect exposure to any banks as its subsidiaries and lenders were not provided in the given data.

## fin-031 (hard, exposure)

**Q:** If Dalcroft Foods defaults, which banks are exposed because they lend to Dalcroft Foods or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Sarstone Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B04']  

Trace:


Model explanation: Dalcroft Foods has no direct lenders listed in the provided data.

## fin-032 (hard, exposure)

**Q:** If Holfield Logistics defaults, which banks are exposed because they lend to Holfield Logistics or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Fenwick Bank', 'Wynvale Bank', 'Sarstone Bank', 'Belholm Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B01', 'B02', 'B04', 'B06']  

Trace:


Model explanation: Holfield Logistics has no direct lenders listed in the provided data.

## fin-033 (hard, exposure)

**Q:** If Talvale Foods defaults, which banks are exposed because they lend to Talvale Foods or to any of its subsidiaries? A subsidiary is a company owned more than 50% by the parent or by one of the parent's subsidiaries.

**Expected:** ['Ivovale Bank']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['B10']  

Trace:


Model explanation: Talvale Foods does not have any direct or indirect lenders listed in the provided data.

## fin-039 (hard, sanctions)

**Q:** Is Corford Holdings sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. Answer yes or no.

**Expected:** ['no']

**Got:** ['yes']

**Tags:** ignored_tool_result, wrong_yes_no  |  F1 0.00  |  steps 2


Trace:

1. `sanctions_check` {"entity": "Corford Holdings"} -> {"entity": "Corford Holdings", "on_sanctions_list": false, "sanctioned_under_50pct_rule": false, "pct_owned_by_sanctioned_owners": 49, "sanctioned_owners": [{"name": "Umar Grisham", "pct": 49}]}

Model explanation: Corford Holdings is sanctioned under the 50% rule because it has 49% of its ownership held by Umar Grisham, who is listed on the sanctions list.

## fin-041 (hard, sanctioned_borrowers)

**Q:** Which of the companies that Fenwick Bank lends to are sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. If none are, answer with an empty list.

**Expected:** ['Holfield Logistics', 'Galwick Construction']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C017', 'C030']  

Trace:


Model explanation: Fenwick Bank did not lend to any sanctioned companies based on the provided data.

## fin-042 (hard, sanctioned_borrowers)

**Q:** Which of the companies that Wynvale Bank lends to are sanctioned? Use the 50% rule: an entity is sanctioned if it is on the sanctions list, or if sanctioned entities together directly own 50% or more of it. A company sanctioned under this rule counts as a sanctioned owner of the companies it owns. If none are, answer with an empty list.

**Expected:** ['Dalmere Group', 'Talford Pharma', 'Jungate Pharma', 'Sarwick Logistics', 'Talwood Mining']

**Got:** []

**Tags:** no_lookup, missed_key_tool, wrong_items  |  F1 0.00  |  steps 1

Missing ids: ['C001', 'C019', 'C021', 'C047', 'C060']  

Trace:


Model explanation: Wynvale Bank does not have any sanctioned companies as borrowers according to the provided data and rules.
