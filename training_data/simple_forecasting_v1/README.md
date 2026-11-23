# Simplified crowd-first forecasting dataset

**Candidate inventory only.** The current user request requires individual background and outcome verification. Use [the verified subset](verification/README.md) for current approved records; provider-labelled exports here are historical preparation artifacts, not the active training release.

373 forecasting questions in 55 conservative families; one dated crowd forecast each. Export splits after exclusions: {'test': 7, 'validation': 109, 'train': 254}. The frozen source inventory retains excluded rows for audit.

The public ForecastBench dataset supplies event wording, descriptions, settlement criteria and explicitly resolved binary labels. Its platform source+ID joins forecasts directly to outcomes. Metaculus then Kalshi receive priority; Polymarket and Manifold add coverage. This broader source policy follows the user request to use public datasets and start with events that already have crowd probabilities. BTF-3 is retained as a supplemental source, not a mandatory cross-dataset join.

No analyst opinions, written reasoning, manual narrative coverage, independent label adjudication or multiple checkpoints are required by this edition. Previous exclusions are preserved. Labels are accepted as public-dataset ground truth, with that limitation recorded. Forecasts are ForecastBench-reported historical platform forecasts; native history is not generally independently verified.

Inputs come from checksum-verified historical public commits. One earliest eligible observation is retained per question; its public-file availability follows the underlying observation and must precede the provider resolution date by at least seven days. This date gap is a conservative screen, not proof of the exact first public resolution time. Missing background is null, not invented; those inputs provide the question and substantive rules only. Some platform descriptions primarily restate settlement rules, rather than supply fresh news.

Train only on `train.jsonl`; use `validation.jsonl` for tuning and `test.jsonl` once for final evaluation. `event_inputs.jsonl` contains no outcomes. `provenance_and_labels_DO_NOT_PROMPT.jsonl` retains source hashes and labels. Correlated questions share families; source IDs do not imply statistical independence. AI-curator scope review and conservative shared-family assignments are recorded. Different outcomes of the same wider event may remain as separate questions in the same split. Family grouping is deliberately broad; held-out scores are a pilot, not a representative benchmark.

The LoRA task is outcome-supervised probabilistic prediction conditioned on crowd probability, not rationale imitation. See `training_recipe.json`. Binary outcomes are targets for a proper probability loss, not instructions to give certain 0/1 forecasts. No model calls or training have run.

## Sources and licensing

ForecastBench: https://github.com/forecastingresearch/forecastbench-datasets — dataset **CC BY-SA 4.0**, confirmed from its pinned README and LICENSE (the attached conversation’s claim of unrestricted use was incorrect). Attribute Forecasting Research Institute and the ForecastBench authors; retain the dataset attribution/share-alike notice when sharing derived data. BTF-3 (separate legacy research branch) is CC BY-NC 4.0 and is not silently mixed into this export.

Rebuild with `python acquire_simple_forecastbench.py` to cache pinned current resolution files, then `python build_simple_forecasting_dataset.py`. Historical question caches are the existing verified numeric-baseline sources. Active registry points only here; legacy checkpoint exports remain audit material.

| Platform | Event questions |
|---|---|
| metaculus | 40 |
| kalshi | 38 |
| polymarket | 271 |
| manifold | 24 |

## Event index

| Split | Source ID | Question |
|---|---|---|
| test | metaculus:24819 | Will the USMCA be extended promptly at its July 2026 joint review? |
| validation | metaculus:37523 | Will the ceasefire between the U.S. and Yemen’s Houthis mediated by Oman be broken before June 2026? |
| train | metaculus:38166 | Will presidential impoundment authority be expanded by the Supreme Court or by law before November 3, 2026? |
| train | metaculus:39142 | Before July 1, 2026, will the U.S. Supreme Court agree to hear a case that could end the constitutional right to same-sex marriage? |
| train | metaculus:39886 | Will Russia, India, and China hold a trilateral (three-way) meeting before September 1, 2026? |
| train | metaculus:41490 | Will Vivek Ramaswamy win the 2026 Ohio gubernatorial election? |
| train | metaculus:41804 | Will Sudan's Emergency Response Rooms win the Nobel Peace Prize in 2026? |
| train | metaculus:42088 | Will the U.S. Supreme Court further cut back campaign finance limitations in National Republican Senatorial Committee v. FEC before January 1, 2027? |
| train | metaculus:42559 | Will any of these New England conventions be cancelled or rescheduled due to measles? |
| train | metaculus:43167 | Will the U.S. Senate pass another budget reconciliation bill before July 4, 2026? |
| validation | metaculus:43259 | Will the United States and Iran hold another face-to-face diplomatic meeting before June 6, 2026? |
| validation | metaculus:22310 | Will President Luiz Inacio Lula da Silva be reelected as Brazil's president in October of 2026? |
| train | metaculus:37137 | Will federal legislation be passed before the 2026 midterm elections offering immunity to banks providing financial services to legal marijuana businesses? |
| train | metaculus:42151 | Will Trump ban U.S. states from using mail-in ballots for the 2026 Midterm Elections? |
| train | metaculus:43437 | Will there be a successful coup in Africa or Latin America before September 1, 2026? |
| train | metaculus:38783 | Will the US government file a denaturalization lawsuit against Elon Musk before July 1, 2026? |
| train | metaculus:39711 | Will Lisa Cook cease to be a member of the Federal Reserve Board of Governors before November 3, 2026? |
| train | metaculus:40730 | Labour Party leadership election before 2027? |
| train | metaculus:43496 | Will Haiti hold the first round of its presidential election before September 1, 2026? |
| train | metaculus:43505 | Will the Senate of the Philippines remove Vice President Sara Duterte from office before September 2026? |
| train | metaculus:40967 | Will Keir Starmer cease to be Prime Minister of the UK during 2026? |
| test | metaculus:43527 | Will federal courts block the USPS mail-in ballot restrictions before Election Day? |
| train | metaculus:43707 | Will the People's Republic of China blockade or quarantine Taiwan before September 1, 2026? |
| validation | metaculus:43637 | Will the 2026 Alberta independence referendum pass? |
| train | metaculus:43822 | Will Iceland vote Yes in the 2026 EU negotiations referendum? |
| validation | metaculus:43941 | Will Karen Bass be reelected Mayor of Los Angeles in 2026? |
| validation | metaculus:43984 | Will the Liberal Party officially nominate Flávio Bolsonaro as its candidate for president of Brazil before August 15, 2026? |
| train | metaculus:43985 | Before September 1, 2026, will Turkish President Recep Tayyip Erdoğan be legally permitted to run for another term? |
| train | metaculus:43986 | Will Ukraine announce a presidential election before September 1, 2026? |
| test | metaculus:43987 | Will the United States provide written notices of withdrawal from the USMCA before September 2026? |
| test | metaculus:44193 | Will North Korea conduct a nuclear test before September 1, 2026? |
| validation | metaculus:44230 | Will the IAEA conduct an on-site inspection at any of Iran's Natanz, Fordow, or Isfahan nuclear sites before September 1, 2026? |
| train | metaculus:44395 | Will any U.S. Supreme Court justice announce their retirement before September 1, 2026? |
| train | metaculus:43844 | Will Hakainde Hichilema receive at least 65% of the vote in the first round of Zambia's 2026 presidential election? |
| validation | metaculus:44406 | Will Vladimir Putin visit Iran before September 1, 2026? |
| train | metaculus:44414 | Will a Tucker Carlson-founded political party file FEC Form 1 before September 2026? |
| train | metaculus:44512 | Will the Government of Albania or Prime Minister Edi Rama resign before September 2026? |
| train | metaculus:44547 | Will Mitch McConnell cast a roll-call vote in the U.S. Senate before September 2026? |
| validation | metaculus:43609 | Will Donald Trump declare a national emergency related to election integrity before November 3, 2026? |
| train | metaculus:43304 | Will there be a nationwide anti-government uprising in Russia between September 20 and November 1, 2026? |
| validation | kalshi:KXALBERTASEPREF-26 | Will the option in Alberta’s 2026 referendum asking whether the Government of Alberta should commence the legal process required under the Canadian Constitution to hold a binding provincial referendum on whether Alberta should separate from Canada pass? |
| train | kalshi:KXATTYGENWI-26-R | Will the Republican party win the Attorney General race in Wisconsin? |
| validation | kalshi:KXBRPRES1R-26OCT04-LSIL | Will Luiz Inácio Lula da Silva win the first round of the 2026 Brazilian presidential election? |
| validation | kalshi:KXCAWEALTHTAX-26 | Will a one-time tax on billionaires ballot initiative in California pass? |
| validation | kalshi:KXCBDECISIONJAPAN-26SEP17-H25 | Will the Bank of Japan Hike 25bps at the September 2026 Monetary Policy Meeting? |
| train | kalshi:KXHOUSERACE-SC07-26-R | Will Republican win the House race for SC-07? |
| train | kalshi:KXLAPRIMARY-05D26-JFLE | Will Jessee Fleenor be the Democratic nominee for LA-05? |
| train | kalshi:KXLOSEPRIMARYSENATED-26NOV03-1 | Will exactly 1 Senate Democratic members lose their primary in 2026? |
| train | kalshi:KXMAYORLA-26-NRAM | Who will win Los Angeles Mayoral Election? [Yes: Nithya Raman] |
| validation | kalshi:KXQUEBECASSEMBLY-26OCT05-PQ | Will PQ win the 2026 Quebec National Assembly election? |
| train | kalshi:GOVPARTYAZ-26-D | Will the Democratic party win the governorship in Arizona |
| train | kalshi:GOVPARTYCT-26-D | Will the Democratic party win the governorship in Connecticut |
| train | kalshi:KXCAELECTION-2604-MTHO | Who will win the 2026 CA-04 House election? [Yes: Mike Thompson] |
| train | kalshi:KXHOUSERACE-CO05-26-R | Will Republican win the House race for CO-05? |
| validation | kalshi:KXMINASGOV-26OCT04-CAZE | Will Cleitinho Azevedo win the 2026 Minas Gerais gubernatorial election? |
| validation | kalshi:KXTORONTOMAYOR-26OCT26-OCHO | Will Olivia Chow win the 2026 Toronto mayoral election? |
| validation | kalshi:KXVANCOUVERMAYOR-26OCT17-JCOU | Will John Coupar win the 2026 Vancouver mayoral election? |
| train | kalshi:HOUSEMI7-26-D | Will Democratic win the House race for MI-7? |
| train | kalshi:HOUSENC1-26-D | Will Democratic win the House race for NC-1? |
| train | kalshi:HOUSEVA2-26-D | Will Democratic win the House race for VA-2? |
| train | kalshi:KXBERNIEENDORSE-26NOV03-CBOO | Will Bernie Sanders endorse Charles Booker in the 2026 United States Senate election in Kentucky before Nov 3, 2026? |
| train | kalshi:KXHOUSEMO5-26-R | Will Republican win the House race for MO-05? |
| train | kalshi:KXHOUSERACE-MD01-26-R | Will Republican win the House race for MD-01? |
| train | kalshi:KXREDISTRICTING-26-FL | What states will redistrict before the 2026 Congressional elections? [Yes: Florida] |
| train | kalshi:GOVPARTYIA-26-D | Will the Democratic party win the governorship in Iowa [Yes: Rob Sand] |
| train | kalshi:KXCBDECISIONEU-26OCT29-H25 | Will the European Central Bank Hike 1-25bps at the October ECB Governing Council monetary policy meeting? [Yes: Hike 1-25bps] |
| train | kalshi:KXCORNYNTALARICO-26NOV03-YES | Will John Cornyn endorse James Talarico in the 2026 Texas U.S. Senate election before Nov 3, 2026? |
| train | kalshi:KXHOUSERACE-GA02-26-D | Will Democratic win the House race for GA-02? [Yes: Sanford Bishop] |
| train | kalshi:KXHOUSERACE-VA05-26-R | Will Republican win the House race for VA-05? [Yes: John McGuire] |
| train | kalshi:KXHOUSETX9-26-D | Will Democratic win the House race for TX-09? [Yes: Leticia Gutierrez] |
| validation | kalshi:KXISRAELKNESSET-26-BEN | Will Bennett 2026 win the next Israeli legislative election? [Yes: Bennett 2026] |
| train | kalshi:KXMDSD2-26-EBUR | Who will win the 2026 Maryland State Senate District 2 general election? [Yes: Eric Van Buren] |
| train | kalshi:KXMIDTERMMOV-TXGOVR-P6 | Will the margin of victory for Republicans in the governor election in Texas be at least 6 percentage points? [Yes: Abbott, 6+ pts] |
| train | kalshi:KXMINLEAD120-26NOV30-JNEG | Will Joe Neguse win the House Minority Leader election for the 120th Congress? [Yes: Joe Neguse] |
| train | kalshi:KXSCHUMEROUT-25-NOV26 | Will Chuck Schumer no longer be Senate Minority Leader in 2026? [Yes: Before Nov 3, 2026] |
| train | kalshi:KXTXRAILROAD-26-BFRE | Who will win the 2026 Texas Railroad Commissioner Election? [Yes: Bo French] |
| train | kalshi:KXUSVIGOV-26-WMOS | Who will win the 2026 U.S. Virgin Islands gubernatorial election? [Yes: Warren Mosler] |
| train | kalshi:SENATEIA-26-D | Will Democratics win the Senate race in Iowa? [Yes: Josh Turek] |
| train | polymarket:0x04f1a10e79a106d18dc45e6087f0757456197ec5c6ffec2506cd066e8215fc62 | Billionaire one-time wealth tax on California ballot? |
| train | polymarket:0x114ba3133f9949f6a34f75caf515b6eb43eecf19a71958fdb0950f4bd94cf10e | Will Bert Mizusawa be the Republican nominee for Senate in Virginia? |
| train | polymarket:0x1522a8bc6e0edaec715b93b1bb35558ff56906ede6bcbe55282267a8a167fa64 | Will Michael Blake be the Democratic nominee for NY-15? |
| validation | polymarket:0x182390641d3b1b47cc64274b9da290efd04221c586651ba190880713da6347d9 | US-Iran nuclear deal before 2027? |
| train | polymarket:0x1a79328ec8dacec06ca77e364bb9da538e529744a601a94fbb7cf78825dbe9e6 | Will Putin visit China by May 31? |
| validation | polymarket:0x1b1a75d6305f5edee255b3f368cca945bde401fea4b2a7e34f2fcca3b3e56cf0 | Will Chong Won-oh win the 2026 Seoul Mayoral Election |
| train | polymarket:0x201305cdb4e6a8c4b4c48f1e24835fce62fbfc75efd608255e36c7d504fde6c8 | Will Adam Steen win the 2026 Iowa Governor Republican primary election? |
| train | polymarket:0x2cd24d17f5680dc6e7b7d67c712a223ae85550745597e81bd2d2b8d073443951 | Will Roberto Sánchez Palomino win the 2026 Peruvian presidential election? |
| train | polymarket:0x3b408ff1bc692be77ce9c3b1044ca4f6a0af3c1d2f245cb096c299005c4a0d48 | Will Derek Dooley be the Republican nominee for Senate in Georgia? |
| train | polymarket:0x3babe91f8d2fac44027f9ba7f0f1a59e61b72419828e6e517f96bbcf4e132498 | Will the Democrats win the Ohio governor race in 2026? |
| train | polymarket:0x3ff129c6f6737846a0b7912778da9c68f3766fbe4c8056224bd12de7e3ecfc10 | Will Micah Lasher be the democratic nominee for NY-12? |
| train | polymarket:0x534ac6a55433b47c4e9781cc185fd2f53dbde66831309628c45d8365768e7dbb | Will the Republican Party win the IL-12 House seat? |
| validation | polymarket:0x619165fe3568255c0a048d9350b5011c19f17bcec0474e867a1a983e6411ceff | Will John Braun advance to the general election for WA-03? |
| train | polymarket:0x6a5695fb003f6ceb9075445d9a8d2b16c142c148de52cd8826c8dad60ff7483f | Will Julie Johnson be the Democratic nominee for TX-33? |
| validation | polymarket:0x7441be9aee85e1c6d85961ca75a9439c0c377f721069e0a93db018cd0220fc14 | Will Kim Doo-kyum win the 2026 Ulsan mayoral election? |
| train | polymarket:0x780eda657742337ca48284a55e7f2103d35484f16e05c49271cf1ed4e8cac89c | Will John Cornyn win the Texas Republican Senate Primary runoff by 9% or more? |
| train | polymarket:0xa2e43598547f2e90e3eee195812c8814202b9b66f6c540d7e15a265cbe93f68f | Will the Republican Party hold below 190 House seats after the 2026 midterm elections? |
| train | polymarket:0xa54bbc1b59db314d4161d11560af2b41204d5b1781feca55746990e5e652385c | Will the Republican Party win the NJ-01 House seat? |
| train | polymarket:0xa661b1f4027adce3243c5c0f8aa085401f17da627ea6a4dcec557b8f695da6cc | Will the Republican Party win the TX-17 House seat? |
| train | polymarket:0xa7cb4135c6d9c36da0e343874dd5b455de739c6d1b9f9f5583dd9320aacf5db2 | Will the Fed increase interest rates by 25 bps after the June 2026 meeting? |
| train | polymarket:0xb5464dc0eb3be267ae75a119dccc9f0504cf51e1491e25a5f02c11f132a151aa | Will the Republican Party win the AZ-04 House seat? |
| train | polymarket:0xb6f26187d7459a50e69881a10ec6b08c4c0ec028ad026de8318378959aed6b50 | Will Joe Baldacci be the Democratic nominee for ME-02? |
| train | polymarket:0xbeaf469ddc59c3aea0d6c7690eb70b69e3077a9d059f79859130636993ca4f98 | Will Chris Stigall be the Republican nominee for MO-06? |
| validation | polymarket:0xcfeec50a34d9429bfdc60d180f391b828924b88bd40c5b2361a43b7375b7a533 | Will Reza Pahlavi enter Iran by May 31? |
| train | polymarket:0xdc00146a77dbe0f17e69b4c5d71e9358b0e9eaae4908ab993e0fff0c566abb11 | Will Antonio Reynoso be the Democratic nominee for NY-07? |
| train | polymarket:0xdcb6cb68a62c550a66018c3e0146588c727fbc7d12254fac95bb8eeb96237f5c | Will the Democratic Party win the WA-04 House seat? |
| train | polymarket:0xde04b189b3f19eaccda02529a3ea67abfc46bff5c0c8fc42d8a2d0ed7b8f0d41 | Will there be no change in Fed interest rates after the June 2026 meeting? |
| validation | polymarket:0xdeb647fdf84101019b915355e56168e6f629e2399763b2c32f86ce63476d8252 | Will Kim Sang-wook win the 2026 Ulsan mayoral election? |
| train | polymarket:0xe3033b163d0e0e30cb3154049f28295dada348030e5c6cdfe58ed0d4e393c7e9 | Will Thomas Massie be the Republican nominee for KY-04? |
| train | polymarket:0xe7214b503451ad8d8e4cd2771eeea83ed3c68b42726288d4285b5cd04c077328 | Will the Republican Party win the NE-01 House seat? |
| train | polymarket:0xf3f9d5386a836f1f15cb961a2a36297a5f6b1df11a7b9976119546d3a4edb0b3 | Will the Republican Party win the AZ-08 House seat? |
| train | polymarket:0x1277ec079bd88b9fb7722274d9d1c4dd16e5b424401e1ff4d528ab5eafe3a084 | Will Russia capture Sofiivka by June 30? |
| train | polymarket:0x1b752eca1cb98032be2d6b30c0e7cb7d7c9c960e50e7ee12b44565ae631fe7ef | Will Bruce Walden advance from the 2026 Alaska Governor primary election? |
| train | polymarket:0x2cfbd8aabc3519021dc16ab0c7e0f42b0fdac191e64bcc3c42c2319c4c0117f3 | Will Donavan McKinney be the Democratic Nominee for MI-13? |
| train | polymarket:0x307a1ed89d60b61002dd5bbf00e1408c5ed2ab3fcdb056191ca7ef9bc34d38f3 | Will the Democratic Party control the Senate after the 2026 Midterm elections? |
| validation | polymarket:0x3fe18d2b6303ee3a7e406aab679dbc0b0f7504dc6b477a31c69c6ffb04e9e11c | Israel strike on Yemen by June 30, 2026? |
| train | polymarket:0x4089fc518d41f586ed7130a32481e974146d860d47000cd5e13bc1e9c69c3e36 | Will the Democratic Party win the AR-03 House seat? |
| test | polymarket:0x6b2696a265decb06d8b9cd4c2316f8d19e20b0faaebdfbf89008d79443e42898 | Daniel Noboa out as President of Ecuador by June 30? |
| train | polymarket:0x6b59b736ef8ec2c0f88139eb426dfcdbe7a0549e3415884f28b07a9b66602544 | Will Phil Weiser win the 2026 Colorado Governor Democratic primary election? |
| train | polymarket:0x789e15c2a1581b37deaabb5fa555d0d8dbfba11b46424c65cd42e73cfe722eaa | Will the Republican Party win the AL-02 House seat? |
| train | polymarket:0x90b3a63203c32bc263c308ed8aabd6114db4cd1c9817e8a9bc9245074dd00157 | Will Steve Cohen be the Democratic Nominee for TN-09? |
| train | polymarket:0x9654f26388e982fb566059486d3af4ded2f80564ea32ec0af4b51e04f1c02a07 | Will the Republicans win the Maine governor race in 2026? |
| train | polymarket:0x9d68465261466ff75df821881efdb495983f40a02e64d6c310dc91b6c8a39597 | Will Mark Tedford be the Republican nominee for OK-01? |
| train | polymarket:0x9da6028526359f1b342620308e871f8479844fb06d7c699dc478a165e39c594d | Will the Democratic Party win the FL-25 House seat? |
| train | polymarket:0xa5d79e71e66c9fe122f8b8b3ca6ab7a0e3048bd8508f130746944e92ed79ddf3 | Will Xavier Becerra win the California Governor Election in 2026? |
| train | polymarket:0xadb3dda930d411bdab3c579f50408b538e66e8b2af8edecdcbcecff7f66aa84b | Ukraine officially agrees to a US backed ceasefire framework by June 30? |
| validation | polymarket:0xc45a4c5c01082f8c727add1be91ab92d6c4fb782dddc6ec0e92b7b992fa62202 | Will JD Vance have a diplomatic meeting with Iran by June 30, 2026? |
| validation | polymarket:0xc587bda904f031a973ad3cb57128ca011bfab0f45e6cb3734ed2227c4d4be419 | Will Oh Se-hoon win the 2026 Seoul Mayoral Election |
| train | polymarket:0xcccfebac7f864e5336935b6ed4069ccebffc66a8e714151f13408e67f461d329 | Will the Democratic Party win the OH-10 House seat? |
| train | polymarket:0xd4a3de1964b1f3fa1edeca40dbc3ef6663a56fda84e804066c23096b615904f9 | Will Byron Donalds be the Republican nominee for Florida Governor? |
| train | polymarket:0xd93366079fab7bcb8a03705969822056b76226a48fd5bb7b1475a5b186cf6f07 | Will the 2026 Midterm Elections happen as scheduled? |
| validation | polymarket:0xdade564249db4b9daad8e06c21e06e2760c7c640b2be1c7016baa48bbfef83d9 | Will Woo Sang-ho win the 2026 Gangwon Province gubernatorial election? |
| validation | polymarket:0xdf8e2dc5860027decbe6164555c3c1c9645c3bd33e16b9dc57ca87125047d4a8 | Will Luiz Inácio Lula da Silva win the 2026 Brazilian presidential election? |
| train | polymarket:0xebca06463a9dcfa46dce21d63313c31db6c58b9ab68c09cceb988378f9c2174f | Will Josh Turek be the Democratic nominee for Senate in Iowa? |
| train | polymarket:0xef720745be0a15b63c392854dacae4227a9deafe11fdf6afe79bdf45754dd10a | Will Marie Gluesenkamp Perez advance to the general election for WA-03? |
| train | polymarket:0xff151c287c87ffd55880f23907f585c7a0a6ef024e2fd93d10ec5ff64141df70 | Will the Democratic Party win the CA-14 House seat? |
| train | polymarket:0x10f136589658b6b86598b8949117d6cccd03ebf6fc9c05ee67f732a363ab6086 | Will the Democratic Party win the MS-02 House seat? |
| train | polymarket:0x13ca60e524f10ba1506803fdb38b78c8a9c1d3a1caf386ef262025e944d159c7 | Will the Republican Party win the WV-02 House seat? |
| train | polymarket:0x16c63b7cc37f012b9f59ee164ec03877914c701d06d48291ae8d6fc08a088b0d | 2026 Balance of Power: D Senate, D House |
| validation | polymarket:0x35fc6fb38021d969a3e0987a7eb51517acfc3b1a3faf3ebfd31afc3874a876d7 | Will the Workers' Party nominate Lula for President of Brazil by August 15? |
| train | polymarket:0x399b69600812f9997ee0dcac06c74c9351f230baa53765eacbc443a77bc520b9 | Will Shri Thanedar be the Democratic Nominee for MI-13? |
| validation | polymarket:0x3f0bc2757babb8bb9971c9f782fe81f9db734c12d84822f1120a90681c991ff8 | Israeli parliament dissolved by June 30? |
| train | polymarket:0x4427ce55f5fc0cc00f2708f914c585442bce7eede689d5daec4671449dc25f8d | Will Matt Claman advance from the 2026 Alaska Governor primary election? |
| train | polymarket:0x521d35b8e294b0e0560063a9ed113cef947281fc4d3fea796f1bfb517e68b795 | Will Andy Biggs win the 2026 Arizona Governor Republican primary election? |
| validation | polymarket:0x707ca13ce9038662dcea98e2b87ffceb55c7dbe6c73a864a3ad04c1d6716f5ee | Will ACM Neto win the 2026 Bahia gubernatorial election? |
| train | polymarket:0x71ee9c148f0e2b386ba959aca5954c5e6c428695bf1a5fca0af9194f40487758 | Will Trump attend NATO Summit? |
| train | polymarket:0x729e6b80e055d18a38a801a195a668488cc35afe00c47bf403d83718a94649b8 | Will Jared Moskowitz be the Democratic Nominee for FL-23? |
| train | polymarket:0x77954e0830eafc9539916c591f717fb0635f6483bc9949524cb46483cd9b9d39 | Will Andy Burnham win the 2026 Makerfield by-election? |
| train | polymarket:0x7e50b661a2bedc670bcf32fc9ece12616f6fc4fba5dbe8526292bf3447374009 | Will Russia capture Kostyantynivka by December 31, 2026? |
| validation | polymarket:0x7e5228c4aa228752fb75ec1ffcb315a5f2fef812d746ceb6601cee285366d1a8 | Will J.D. Vance attend the next US x Iran diplomatic meeting? |
| validation | polymarket:0x7e591fb31786d46761d906abbffbcec8eba519b649909bfb2d7833609a960782 | Will Steve Witkoff attend the next US x Iran diplomatic meeting? |
| train | polymarket:0xa34f2fb5664f2cc079ba616597ab300bbbe6dd91e3d597f5bc45693c6ea20082 | Will Therese Terlaje win the 2026 Guam Governor Democratic primary election? |
| train | polymarket:0xaf874c80349379303164629c3962b1456f667ca1d44edf95e0474dd13483a4b3 | Will the Democrats win the Arizona governor race in 2026? |
| train | polymarket:0xafda84d1726c745016d74267018b34884919eb989a399a46bdd3a4968e4a6f4f | Will Amy Klobuchar win the 2026 Minnesota Governor Democratic primary election? |
| train | polymarket:0xb978324dddffe3330b1f5a825ef57fb214af6c196fd7da7cadf03fc4fad4b597 | Will the Republican Party win the KS-03 House seat? |
| train | polymarket:0xbc6530ac376b0e2f5bc07bc1c34884295d378fd694383a36714b85350520ab12 | Will the Republican Party win the IA-02 House seat? |
| train | polymarket:0xd25c820d3aee1c735c0fa62c36f4905632ab8c6988653b5b4134593b3209eb7f | Will Lisa Demuth win the 2026 Minnesota Governor Republican primary election? |
| train | polymarket:0xde1bcc66938e7784e7dff73e6801ae6a4d70a01992211de2fdce1ae065faa31e | Will Elijah Manley be the Democratic nominee for FL-20? |
| train | polymarket:0x22776ecdacca07302e6cc578cdcf26df93b4233d5a8166cbf131cb32fec425b9 | Will Jerri Green win the 2026 Tennessee Governor Democratic primary election? |
| validation | polymarket:0x2cd4df599867b14e835436e67e524cd04bbd67eaa6454c07b294d9dd0470e6b7 | Will Hamas agree to disarm by June 30? |
| train | polymarket:0x4168c55800f52740c0ca9c326569455ecd66075071e2825f4f4938bed2fafff4 | Will Nathanael Schultz be the Republican nominee for MO-06? |
| train | polymarket:0x65d9ff5dd4b1cd8974f14335c2bd1fc5f133c1228aeb6e5d83c80f7432a120f0 | Will New People (NL) win the second-most seats in the next Russian parliamentary election? |
| train | polymarket:0x66bbf6d55e0296278858b3147689f3df9259374f158f9f028b608baa322a639c | Will the Democrats win the Maine Senate race in 2026? |
| train | polymarket:0x713a1aeadf85325d232ac794cf10115c6500b1e411df8b1c27c3c4262e4db0ef | Will the Republican Party win the FL-22 House seat? |
| train | polymarket:0x7351fc78d06ad1bf25ee4e4f07d6e404451ba7ea062a4ce968ccdea9145a1ec3 | Will Carnita Atwater win the 2026 Tennessee Governor Democratic primary election? |
| train | polymarket:0x80b3af88cb991980e8da1ce86b9794a0957f96ec98c29319dd7ba65e9744d82b | Fed rate hike in 2026? |
| train | polymarket:0x876506d8b2bd7a0d3fa4fe18c024eee6e1dd81ee24c26795dadd6cfe4a7b5d0d | Will the Fed increase interest rates by 25 bps after the September 2026 meeting? |
| train | polymarket:0x8bf1c1536ecb1c08fe13c6b71e8ab1f58bf3461c4cb79f5f1679f869a06aef86 | Will there be no change in Fed interest rates after the July 2026 meeting? |
| train | polymarket:0xa03e53c8b4bfbe4492f127e007c78c661b3638d5c515a10345c4cc93b9cd67f1 | Will the Democratic Party win the NJ-01 House seat? |
| train | polymarket:0xcceae66d81c60f90c9679ab531b865bd7e9f95cc54f7b0634a24095519b10d65 | Will the Republicans win the Florida governor race in 2026? |
| train | polymarket:0xd73237bb27cdc455578e9a0788c358bd79609d394f43a270bde10cde4788105f | SCOTUS bars counting mail ballots after election day? |
| train | polymarket:0xe7d699841d03f695da20c8935f4cdf809057f3b27fa4f382e327ff731b8d75a7 | Will the number of Republican House members who retire in 2026 be between 24 and 27 inclusive? |
| train | polymarket:0x0f1843cae1fa85c263c1f8118554fcff73f8af53d58d0f9fa5283490e69a7d94 | Will Mandela Barnes win the 2026 Wisconsin Governor Democratic primary election? |
| validation | polymarket:0x1a8808d7a309a210b3e413331005c3d7e8cd27d2da4a4acd4ff04b4072d2ed81 | Israel x Iran permanent peace deal by July 31, 2026? |
| train | polymarket:0x21ab0908882e00031041d17716d3c6c56d93dfc5f460c551c33fec2ea33ae112 | Will Jocelyn Benson win the 2026 Michigan Governor Democratic primary election? |
| train | polymarket:0x271e1d96693db79b42a277dc5f64b61a72bc1a0fad85586fd28c7d89b9b96231 | Will Russia capture Kostyantynivka by September 30? |
| train | polymarket:0x502a94e5c525766d5ee7f16c6568131ba1b2cbadb69c703af05a6ef00336ed64 | Will United Russia (ER) gain the most seats in the next Russian parliamentary election? |
| train | polymarket:0x5e95ab3b85ce3e98f7cc841671ddb18807c0819487134925b639402b499f360f | Will the Democratic Party win the CA-45 House seat? |
| train | polymarket:0x94521176f57d2ce81dde01e0b7699ca4279423042d37ed53908f0c8bfefe7e14 | Will the Republicans win the Texas Senate race in 2026? |
| train | polymarket:0x94ffc785f73c9d70c0c9550b2412842d025d20d02f9e9e20a18cc4598944cbc5 | Will United Russia (ER) win the most seats in the next Russian parliamentary election? |
| train | polymarket:0x9743ef770e5caafc6a8676aaa87d4303908ebf31f42826cc152948964d0a05d7 | Will Ashley B. Moody be the Republican nominee for Senate in Florida? |
| train | polymarket:0x99312c2dbd9174f4348d681cd5fba4c89799fd8e5717e63a1c4e5de294a86ad8 | Will the Democratic Party win the CA-24 House seat? |
| train | polymarket:0xa3b36b2d6104d34af4e6c6215fc818e43352e78a748fbfb0b85e3a35f71dec9a | Will there be no change in Fed interest rates after the September 2026 meeting? |
| train | polymarket:0xa9cd0c9ef05fd4d9654ee8d960a84c4d6b68761137484289c89400742b1c98d5 | Will the Republican Party win the TX-23 House seat? |
| train | polymarket:0xb22ee5c54a9320dbe9aed151de3a66febec4ff2884de7562c426416c3a3b4170 | Will the Republican Party win the CA-49 House seat? |
| train | polymarket:0xba002127a4a4ac0e950c838e59055c2cd2985db328153c8c237c9d592467316a | Will Connor Burbridge be the Democratic nominee for Senate in Rhode Island? |
| train | polymarket:0xbbd623c4191ca76dec466507375d6df85b403b7e14f9cbd3d09f2c450ae0cd96 | Will Mike Lindell win the 2026 Minnesota Governor Republican primary election? |
| train | polymarket:0xd73a3ca0e0544f2b5bd4f32fca4a7d4fb691a260b431f5afa58f52a41c13d896 | Will the Democrats win the Iowa governor race in 2026? |
| train | polymarket:0xd8b94a79241263ba30e9cd7f58e88bf2a9013ce2ccdce73606916b2f53033466 | Will James Fishback be the Republican nominee for Florida Governor? |
| train | polymarket:0xf43d99c0b796e0e5226dffa31c71c9fab943e3f79c0182c144eea93dc6b77ae2 | Will Catalina Lauf be the Republican nominee for FL-19? |
| train | polymarket:0xfa7a559ac626ee079bd1a58b78a9c32fc9c1d3129e72f7f28b7209b2368a54c1 | Will Mike Rogers win the Republican Primary for U.S. Senate in Michigan? |
| validation | polymarket:0x023a8c2fd2a78c29c9748a44205e2cbe624d86c11ee41b81d4067ddbbf2a135f | Will Flavio Bolsonaro qualify for Brazil's presidential runoff? |
| validation | polymarket:0x0d3ad3afe0e01075d00e6869a09f1982742fba950b4cae8fff452b282b5a80fc | Iran leadership change by July 31? |
| train | polymarket:0x27882ac2c84bac7ce950c4187caa74842575d3f915f4d8c9a7c4520934980a58 | Will Oliver Adams Larkin be the Democratic Nominee for FL-23? |
| validation | polymarket:0x30d4a64f70d80faee66508a797b347ef65e63913e4200bca954718fc824ea10e | Will Parti Québécois win the most seats in the 2026 Quebec general election? |
| test | polymarket:0x403a2992ce3adb0df0af7054074191b5dffe20fbd3bdcd4b993224529f6d4e4b | Romanian parliament dissolved by July 31? |
| validation | polymarket:0x574baadddd5ff73355480351a6b067f762d4ad18ffdd619aa99253820b691845 | Will Kareem Allam win the 2026 Vancouver mayoral election? |
| validation | polymarket:0x654ecf1f582c46cd3d1df3bf0e62b20cfe958244bdbc8446c46683f07df6040a | Will Marco Rubio sign a U.S. x Iran deal by July 31? |
| train | polymarket:0x68e1f9096971d3f0cf9f78a4258d47402dafc81eab256963a5a62cfb023495d8 | Will the Democratic Party win the IL-11 House seat? |
| train | polymarket:0x71c05b735300b6087ff5588bcc7e83fecf009293d794f613c63c92ea8a16fb2b | Will the Republicans win the Georgia governor race in 2026? |
| train | polymarket:0x76cface9f6df604ff32447bce58656b7a72b6659324d089c73a13a99f06c8aae | Will the Democrats win the Michigan governor race in 2026? |
| validation | polymarket:0x7b22caeed454d3c7dbd07b83d8255c74e1482c4f958b4ba4dd0c27b864cd47a2 | Will Luiz Inácio Lula da Silva qualify for Brazil's presidential runoff? |
| train | polymarket:0x8c48f3acf4177b5ceb012a8a2dc7a9c219eeae4a032d6ddcbc3c2ffab907439a | Will the Liberal Democratic Party of Russia (LDPR) gain the most seats in the next Russian parliamentary election? |
| train | polymarket:0x9ae9e84c0d3b66ee416c0caa915777397b9c656939a0621ecd8c2572073c8893 | Will the Democratic Party win the AL-02 House seat? |
| train | polymarket:0xac6a2448a21343261722348565ddfe6432a534ac76e2011d101346f1f26ce617 | Will the Democratic Party win the MD-01 House seat? |
| train | polymarket:0xaeb57cf07ae50c2846d59f46f210b6269b8192afdd875ee7902e65e1ae64c23f | Will John Rose win the 2026 Tennessee Governor Republican primary election? |
| train | polymarket:0xb3b24ff2b2a904eb0904d5d31518e127c1c5c1493d75f68cb276ecb4b108395f | Will the Democratic Party win the NV-02 House seat? |
| train | polymarket:0xb5c0abeecb5502e6e8d83155c27819174d8317af3c425c3afc5a8c45257a3793 | Will the Fed increase interest rates by 25 bps after the July 2026 meeting? |
| validation | polymarket:0xbb333a67a021476c97c9ac368e9d280ca43fe09782042d3ada92e48955c6a90c | Will CDU win the second most seats in the 2026 Sachsen-Anhalt parliamentary elections? |
| validation | polymarket:0xc11f41372087c4d934ae7adb869ff08272b2bcb3e242d4e628330353c130e480 | Iran agrees to surrender enriched uranium stockpile by July 31, 2026? |
| validation | polymarket:0xc7bc5d759ecbd05cfbf3b41ec98f1cd7ab306234bf76fd6c1768d3be1d6b9e76 | Will Coalition Avenir Québec win the most seats in the 2026 Quebec general election? |
| train | polymarket:0xc9615bb82d6535d630ff98e8094060bc767d8b9446516e98f84d2001a35e50e7 | Will New People (NL) gain the most seats in the next Russian parliamentary election? |
| validation | polymarket:0xcba20965509d04b5f3ae2c51a221747317aff9387c197ca6d5919e85e5a20ee9 | Will Renan Santos finish in third place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0xe70dc5791fd703624bdd33fbdd6c4374bf51723c4c5e2fb88ee87857dc72d762 | Will Edna DeVries advance from the 2026 Alaska Governor primary election? |
| train | polymarket:0xfcdd3c3c0b496d86b67f302333ca2bcf80fa5258c1b8d85922907815be7ea3b6 | Will Dan Bilzerian be the Republican nominee for FL-06? |
| validation | polymarket:0x010f3f24ab463669b4d3dee775864db64b2441f8fa7a34725765ff0d7c667ec8 | Will Ken Sim win the 2026 Vancouver mayoral election? |
| train | polymarket:0x086445ea07954a360aeeddc96c292160832662b0227bdc8f07bc353dd511966f | Will the Democrats win the Minnesota governor race in 2026? |
| train | polymarket:0x112fc8452dde2a783a2dc139bae65454a317532858336b61ad6744d63b1bb569 | Will the Liberal Democratic Party of Russia (LDPR) win the second-most seats in the next Russian parliamentary election? |
| train | polymarket:0x173c9a8c124777f2efb35508135163727a9ae551bfb3233d06492d789ab8dbde | Will Chris Coons be the Democratic nominee for Senate in Delaware? |
| train | polymarket:0x45c8cc04e83663319bca62cb39b4b45ec0afdc8400f9412097ac375f660cc43e | Will the number of Democratic House members who retire in 2026 be fewer than 20? |
| train | polymarket:0x4a8be083c607742c3ab1493d01075009865f5fc8cfbb0563370a8f0bea8cae74 | Will the 2026 United Left primary for the 2027 French presidential election be canceled? |
| train | polymarket:0x5b14589f33d6496a9e235856d2a4d1b82f50cd36006ebcdef44bcbf9915a643a | Will United Russia (ER) win the third-most seats in the next Russian parliamentary election? |
| train | polymarket:0x5e464d85eb49f22d876f3ed6168a7db5e2288e9ae1eb91effd2758e994676f86 | Will the Fed decrease interest rates by 50+ bps after the September 2026 meeting? |
| train | polymarket:0x6be3d6364e9a88a17f1fd993629de7a1a7f37ee23a9b15bf9af66834497bec0e | Will the U.S. test a nuclear weapon by September 30 2026? |
| validation | polymarket:0x71a21eab87c301a53f2f33fad4dca7a1e7da8911b847c82ca37ed49d859a17a0 | Will CDU win the most seats in the 2026 Berlin state elections? |
| train | polymarket:0xa74ddc3ce66416b679703e087afd5d2047a58a2974d7730cab76a0176eda6933 | Will the Democratic Party win the NC-03 House seat? |
| validation | polymarket:0xc4aaf626324e7fb7c855e5190336de1ecae44fcb77a3e13a962cff0420478827 | Will Mark Sutcliffe win the 2026 Ottawa mayoral election? |
| train | polymarket:0xcf74254eb635dae1db5d96da6582146510fcbbd7e2645b482756ae04ad566237 | Will the Republican Party win the PA-16 House seat? |
| train | polymarket:0xd64664c1c0a3f0b434efc5e931c7ca0ffb0037a0ac07ab4df2902cd423396be8 | Will the number of Republican Senate members who retire in 2026 be less than 5? |
| train | polymarket:0xd78b6917ee08627da7a527ed3b18700b5479da7b241ce1264cf1a8da806caf72 | Will United Russia (ER) win the second-most seats in the next Russian parliamentary election? |
| validation | polymarket:0xda4fbe6eec3d6cc6f6d14785f25f86823514b0b4b37c63227af5b2670f2627f4 | Will Linke win the most seats in the 2026 Berlin state elections? |
| train | polymarket:0xe5acfef8707df2e25a99a6e4d9568d033fa063b006022f68375ab3bbcf376818 | Will the Swedish Social Democratic Party (S) win the most seats in the 2026 Swedish parliamentary election? |
| train | polymarket:0xf78be595172a9db8c6323e1927aa44b2fa2d52805d97bf4a9664593b42326534 | Will Chris Pappas be the Democratic nominee for Senate in New Hampshire? |
| train | polymarket:0xfca8283b2e4ec0825818ca2b93860cd47c7c7d07d57fb581b9bc1f1593ddda7a | Will Christopher Beardsley be the Democratic nominee for Senate in Delaware? |
| validation | polymarket:0x003e6ffdf25f45a8d5679831551658e1b54094187f552fc6ef4b26bca404c971 | Will Michelle Bolsonaro qualify for Brazil's presidential runoff? |
| validation | polymarket:0x05297f854d3b757d5e51a1a29c7f225a80b14b2a161d6b7f9a61677da7a80ced | Will Renan Santos win the 2026 Brazilian presidential election? |
| train | polymarket:0x24bdb58c26296a162238610b89251b649b8590b7e0ea1fd1d27d652ebb41cded | Will Russia test a nuclear weapon by September 30 2026? |
| train | polymarket:0x294cb485e8649a22ce12387104065729533d1b79db63b41f89ce5072429e08bf | Will John Shulli be the Republican nominee for Senate in Delaware? |
| train | polymarket:0x2b8728abb1aa4ee097e4f3479c5e1f0d35fd32dcc1c4084bd635ddb1d260117a | Will the Republican Party win the MA-09 House seat? |
| train | polymarket:0x2e4b58fc18dbffd74d5275d89fb076943f21992763c45dcadd81391b83bde13c | Will the Fed increase interest rates by 50+ bps after the September 2026 meeting? |
| validation | polymarket:0x3dbbbe0f8e69b1aee0092e1eca397b24c954c00ecc54995035a8683201ad26aa | Will Ronaldo Caiado finish in third place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0x45d599b1d25f7c090ef0f40de0b728ec4cc91c9d6d6d17092d4c19e226100c24 | Will the Republican Party win the FL-25 House seat? |
| validation | polymarket:0x48ec3524f7a9cff57d242904dab60158a7df7c5d4e945d40b1335121c2a83e02 | Will Jaunā Vienotība (JV) win the most seats in the 2026 Latvian parliamentary election? |
| train | polymarket:0x5ca616aaa0e1e5df6c38439f8bee4b96bacfe32f8f39cb2f1604c0196548662f | Will China invade Taiwan by September 30, 2026? |
| validation | polymarket:0x6114306f724135bd1db2f5f3169386decf18f618653c196ef0a6c1afd27f4c73 | Will Flávio Bolsonaro finish in second place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0x6c3f1009a0c91ba9f7aae44aeadf86863b0d433b60f7a090fd00c945019aa32f | Russia x Ukraine ceasefire agreement by October 31, 2026? |
| train | polymarket:0x73d8a8208d23a74937d114a713d6a56cd4161a1068056c52ac74c8419c99da7c | Fed Rate Hike by September 2026 Meeting? |
| validation | polymarket:0x7452216a57a3bef85439820c7bb421fa38e5a5ecff8c43658de515c1df70151e | Will Romeu Zema finish in third place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0x7b91997c6c8ca00643ab322f63af50acf1a0e9b86be130b67e5a19005215e252 | Will the Communist Party of the Russian Federation (KPRF) gain the most seats in the next Russian parliamentary election? |
| train | polymarket:0x7dae18f53f698e29f24a8739aba96b9560034f6fabe31951fc1b4e6c9e624d59 | Will the Republican Party win the VA-05 House seat? |
| validation | polymarket:0x819cc40b88572690508717385d9397af991f8bc929f764fa73c99e5e10c1e55b | Will Renan Santos win the first round of the 2026 Brazilian presidential election? |
| validation | polymarket:0x83030b249525db4c0bcd83a915776442f4ea32d2fba10825fca4abeb51512d8f | Will Renan Santos finish in second place in the first round of the 2026 Brazilian presidential election? |
| validation | polymarket:0x8aaaca6ea5c037d3cdfe85272ab9029b7165694dcae8af0de5071f01a1a944f0 | Will AfD win the most seats in the 2026 Berlin state elections? |
| validation | polymarket:0x8ee27c276a1bee094293751285d8a6697674b023196cb21fdd14bf3ca12f6ec0 | Will Luiz Inácio Lula da Silva finish in second place in the first round of the 2026 Brazilian presidential election? |
| validation | polymarket:0x927d2b026c8cbd96e5a9cb7a3f2457bc06725d145f4913c1931d8cbf8464aee7 | Will Ciro Gomes win the 2026 Ceará gubernatorial election? |
| train | polymarket:0x93657cd9bb7f8f7d7721ace577bc44194716a3f1e2c9dff20e4e454ea51a8842 | Will New People (NL) win the most seats in the next Russian parliamentary election? |
| validation | polymarket:0x9b609d94cd0e303bf36f68a422a93f7dad9f58a2f8e4212eef51eed93480f323 | Will Parti libéral du Québec win the most seats in the 2026 Quebec general election? |
| validation | polymarket:0xbca3d70ec52a5a441ccc365a3b1b48b9cd0f08dfff4bc5871e2cd92d0d92caa1 | Will Ronaldo Caiado win the 2026 Brazilian presidential election? |
| train | polymarket:0xd50c016598c499fceea10a1a714e48d9b4953487fe215daeaf916068fae722f1 | Will the Democrats win the Iowa Senate race in 2026? |
| validation | polymarket:0xd7391798f941b8fe16773f96397ef3f91a2fc36939bdd50a78776dbf93ddd280 | Will Tarcisio de Frietas qualify for Brazil's presidential runoff? |
| train | polymarket:0xe51a27553dbbb2d411964180dbb904650fbed5533f29a3c6814c4070f29cefd3 | Will the Republican Party win the FL-21 House seat? |
| train | polymarket:0xf2e29caab03f80b2acc63c82aa4adc7077e53941b5feefd4397da4421731a2ba | Will the Republican Party win the TN-03 House seat? |
| validation | polymarket:0x0eac20f7ed673d0e99385158ea468f6540aa208abefb74613f8170c2f9909e53 | Will Apvienotais Saraksts (AS) win the most seats in the 2026 Latvian parliamentary election? |
| validation | polymarket:0x0fe474e15375c731a7daa6647f456a387bfd65bf8284cd29aaddfb5372557585 | Foreign intervention in Gaza by September 30? |
| train | polymarket:0x1ad95f1438bee633474739d466621d9c57dccb6ae971a39fa6d38313c915769b | Will A Just Russia win the next Leningrad Oblast Parliament elections? |
| validation | polymarket:0x1d4d4b7b17f1649e5a902a91992476263b1be640df547540cf2954bd00df4df8 | Will Pete Fry win the 2026 Vancouver mayoral election? |
| train | polymarket:0x2f112a1cd954debe3438caac411ca4395cc53be0e1580a5802ab42618b94aff7 | Russia Elections: United Russia Wins Every Region? |
| train | polymarket:0x34918035a590555ba1fb1d6a019d766ab6e557d63e7f3140b63b4550eee7f417 | Will the Democrats win the Texas Senate race in 2026? |
| validation | polymarket:0x485662cfac30967d8103557e16a77cfaca40096182d4cc470f07b5ef01f1ff0e | Will Katharina Pötter win the next Osnabrück mayoral election? |
| validation | polymarket:0x4ba91369e8319cd3a3d54681eb07ff19a9afd5ebcdb179867f560866e736fe67 | Will Douglas Ruas win the Governor of Rio de Janeiro election? |
| validation | polymarket:0x524ce344b80a160c237d91a33efdd8b82468b0dc0d33f60d500f8bf69b80b8bb | Israel x Iran ceasefire continues through September 30? |
| test | polymarket:0x5418339990df624d3dab616d24b999b1b2adc81d5188c3291c4abcba3edd3e52 | Will PI get the second-most number of seats in the next Moroccan legislative elections? |
| train | polymarket:0x5d52fd8e215a7ac609d4af5da9dcf752e9e6b4fc2b47482c246d51c8aa8e9280 | Will the Republican Party win the NY-02 House seat? |
| validation | polymarket:0x8cf6dcc31f5f65f4fb329fe4d24fcac0ae56e824253937fa4861c450a0c0f1e6 | Will Gabriel Azevedo win the 2026 Minas Gerais gubernatorial election? |
| validation | polymarket:0x93897d7b3c157488d634a23c538b6540a181a91e249c863df9b0b0a8fab65405 | Will Pablo Marçal finish in third place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0x987353ac24f5e3164099f2d24d52a8ceae44a7c308986f9d67d69c80f7657b31 | Will the Democratic Party win the VA-11 House seat? |
| train | polymarket:0xb120cb1c26ad4568844f8e7ee7a91487d5cf4d246fd40410c1f3d4061bfd3587 | Will Tom Begich win the 2026 Alaska governor election? |
| train | polymarket:0xc0986d59c913ffbf40a94966e77829ecffe3e0e5bb287713bce5715841409031 | Will the Left Party (V) win the fourth most seats in the 2026 Swedish parliamentary election? |
| train | polymarket:0xc2b70578ae7eb69410a2308fe40baa136b070f23ea5bbdcdf68ecf163f543706 | Will United Russia win the next Tyumen Oblast Parliament elections? |
| validation | polymarket:0xc3d5708780de5528998aeb53ca90e7ade64804f9f2386392a681435d5c42b44d | Israel x Iran ceasefire continues through October 31? |
| validation | polymarket:0xd63e1e2db811ba09972cbac9810edcca72ffdc1d195c03547ac0be2fb7a3c3d7 | Will Likud win 25-29 seats in the 2026 Israeli legislative election? |
| validation | polymarket:0xf2370dfdc94d70a4e503ac3e2cf2f4c0e8de1aeebf98e872a55200cdddfe8dfc | Will Federação União Progressista (UPB) hold the most seats in the Brazilian Chamber of Deputies after the 2026 election? |
| validation | polymarket:0xf5ecb2721c35e4f94fdeab3a4c79fce590a2275301c35843f83cfb14cbb57f14 | Will Partido Liberal (PL) hold the most seats in the Brazilian Chamber of Deputies after the 2026 election? |
| train | polymarket:0xf9c12aa09c5317d1cf8d26d0dc100a69ecf70e5132e81ef078d5336f63923b5e | US x China tariff agreement by December 31? |
| train | polymarket:0xffc0030fa887b259b313f7a695e34ce8776fdf1b674d1d7812f0e31782c3aca0 | Will the Democrats win the Alabama Senate race in 2026? |
| validation | polymarket:0x0fd58b8cc096471f4b61488308ac5532ed360971af2ed98b20edca6375beda59 | Will Progressistas (PP) hold the most seats as a result of the next Brazilian Senate election? |
| validation | polymarket:0x1572a7888f388ba02102e118f7829cf151f5e961d63e8ed9be8ce55d882512a4 | Will Gaguim win the second-most votes in the 2026 Tocantins Senate election? |
| validation | polymarket:0x1a01bf78f56a507fcb666d564d8c8b91b0750679163ed6e96746102c9b7d285d | Will Flávio Bolsonaro win the 2026 Brazilian presidential election? |
| train | polymarket:0x27530b14f2a2cf4e69103b658c6357d55e5068d433689d725ed8718cb61d5513 | Will the Democratic Party win the IL-09 House seat? |
| validation | polymarket:0x2df4a16c84f992f8406eff2e8485ba4ec066e1f28826eeb39854c7f9f2af773c | Will AfD win 32-35 seats in the 2026 Mecklenburg-Vorpommern parliamentary elections? |
| validation | polymarket:0x34e779bcb09867f7a5e1a90f69e469dd18bc8e8050a50bc71a174125eec569da | Will Daniel Vilela win the Governor of Goiás election? |
| validation | polymarket:0x5f6dd73dbfb47119fbbd86be3e5bade018e6f5b6b6212839c948e4febe2e6020 | Will André Moura win the most votes in the 2026 Sergipe Senate election? |
| validation | polymarket:0x7b2fbaa6995a068aae8fb08a44f406297f50ce738b34afb3d18fda96ae23643a | Will Augusto Cury finish in second place in the first round of the 2026 Brazilian presidential election? |
| train | polymarket:0x950e0c243880f9cbbaf1e73e50cf14fe11e851fbb778b9ef5d2be1e9c87a3abe | Will the Republican Party win the FL-18 House seat? |
| validation | polymarket:0x9609afdf2797a714eec0b2ce089f9460e4597fcb1377193f78df5c2316bb63c0 | Will Éder Mauro win the Governor of Pará election? |
| train | polymarket:0x968a1a79e001d49fa3ee1429e3b95eb01797587740f86d4e6becf3ab1b275bfb | Will the Democrats win the Ohio Senate race in 2026? |
| validation | polymarket:0x988e8c8f6e048dc5d1780da3945e7f0b7ea4e015f670b338e1a87b8ad1e85052 | Will Capitão Contar win the second-most votes in the 2026 Mato Grosso do Sul Senate election? |
| train | polymarket:0xa0fb701d8d9c8cc22e7c71039e8141c8138f27acb3d1bcf2ac18f90ffc4ab270 | Will the Republican Party win the MN-04 House seat? |
| validation | polymarket:0xb3891d3b59557cedde1dad5c365db1cff8dffb7aa189cf49ac87639af95a2468 | Will Roseana Sarney win the most votes in the 2026 Maranhão Senate election? |
| validation | polymarket:0xbdfde2fd2472d48a0b126c360eab593687d87208a0f54a89079680af25007e92 | Will Brad Bradford win the 2026 Toronto mayoral election? |
| validation | polymarket:0xcee04ba47d02f6c64642369b34193c355f64de1b9ae425c71ea4efef1989d271 | US announces end of Iranian blockade by October 31, 2026? |
| validation | polymarket:0xd05da9807740aa0f5bc9e9232daabe87a21e5012c19e283abf414f1c1651118b | Will Yashar win the most seats in the 2026 Israeli legislative election? |
| train | polymarket:0xdf9bf27ee5757c55b44b8b9826ddc9ec3a8809aa3278634c45edbb7fc8f1a3e3 | Will there be no change in Fed interest rates after the October 2026 meeting? |
| train | polymarket:0xe25b0be3d538078068d0bf2fd311bfbda4b07be31bee8ac4cdf1a0999d2bf328 | Will the Democratic Party win the FL-26 House seat? |
| validation | polymarket:0xe7a464eaf3aa5f378aeb08cef1d23ddb58f75b46aba414e8b66a2a451f168a7d | US x Iran diplomatic meeting by March 31, 2027? |
| validation | polymarket:0xfa9f31ee9de9bdd91bc6d4729487a7facbc13cb8ca346d8228e8baf231ba6aa5 | Will Mateus Simões win the 2026 Minas Gerais gubernatorial election? |
| train | polymarket:0x0eda21c8b5651dba9fd69aad361e9d01481965e94241ac438486a16dab181344 | Will the Democratic Party win the AZ-01 House seat? |
| validation | polymarket:0x161a3a8957e8806beca905232081e27318688c51fc8c83d1a230ce97b7645e3e | Will Hana Ghassan win the Governor of Pará election? |
| train | polymarket:0x263798ad059918aefd39d9d81ac1499de2614c3673758c1d3bc917dd76d3930d | Will the Republican Party win the IL-03 House seat? |
| train | polymarket:0x38a1025bfc56539ed1ff8fdd468283d55cf9002412decd61aa8d6c578c7d01a2 | Will the Republicans win the Iowa Senate race in 2026? |
| validation | polymarket:0x3cb06270073639b93774e844b0cb35ac24d51d2fb6ced666401c817618b5c4e2 | Will Flavio Bolsonaro win the most votes in the first round of the 2026 Brazil presidential election? |
| train | polymarket:0x44f4b07cccdb47f7f9a0a8213d72b4402167810e662ec25b34d6ccc4a84347bf | Will Sanderson win the second-most votes in the 2026 Rio Grande do Sul Senate election? |
| train | polymarket:0x5409d82d3c06c5fc6588b0ab6cbf28e6a0ba31d7e8f75f586b4b5e9b4fdb8f70 | Will the Republican Party win the VA-02 House seat? |
| validation | polymarket:0x5e460d226d35c34c2922af0b4993a8ddf881332fe06039e321eaee9ae85c21f1 | Will André do Prado win the second-most votes in the 2026 São Paulo Senate election? |
| validation | polymarket:0x61034413681fd41ffa301df1d1b9d530b0011ec756f526f9de7d21799b27c825 | Will Paul St-Pierre Plamondon be the next Premier of Quebec following the 2026 Quebec general election? |
| train | polymarket:0x707dd8bd283b72a13ec9cf79b18b6238744a9250a8e5e18d9cab9dbbe55db8b2 | Will the Republican Party win the GA-11 House seat? |
| validation | polymarket:0x76f5892d4357a7e75c893c98b6739185f1f1d209b699bc67c25fc0c33ee49578 | Will Neil Saravanamuttoo win the 2026 Ottawa mayoral election? |
| train | polymarket:0x8018fc7565ce46e53135d17adbbf84ec393088ebbffa3a324214202785cd98c6 | Will the Republican Party win the IN-09 House seat? |
| validation | polymarket:0x826627a9999b7cd394a6f87eda719c0cdc9ded29704cb63e3929c24b2f20240f | Will Eduardo Paes win the Governor of Rio de Janeiro election? |
| train | polymarket:0x9c23f0b0eaa01a8633b553e21dc7494f207a091c279cde33046c687dd03513c5 | Will the Democratic Party win the MA-04 House seat? |
| validation | polymarket:0xc3e3cdca0347d289129169eb6b030784dfce7dec02e08bf836e530c12a055141 | Will Delegado André David win the second-most votes in the 2026 Sergipe Senate election? |
| train | polymarket:0xcf18499f0f41d354b9eb2a7f2d7d900efdda2ac535c2341c2d44e3dab3d811a1 | Will the Republican Party win the FL-28 House seat? |
| train | polymarket:0xd15f77a921a1c8f807ce2c53a5c24a60876ed383c429445cd7f380a5ec8fe9ea | Will there be at least 5000 measles cases in the U.S. in 2026? |
| train | polymarket:0xda4a7d85a3c1abaf52bb4dd561d45c1cb33e7f76f76a21069a0d10d4668aefa6 | Will Aleksandar Vučić – United Serbia win the most seats in the 2026 Serbian parliamentary election? |
| train | polymarket:0xee84f81ac4694cf2fdbbdeb293438f97143a6b35b7178bcfbbb097c494aae1c4 | Will Republicans hold 47–49 Senate seats and 193–207 House seats after the 2026 midterms? |
| validation | polymarket:0xf19d6b617a3c6382448444824b42ba172be2d88b8a1491f7dfc7be6327e510a1 | Will Lula win the most votes in the first round of the 2026 Brazil presidential election? |
| train | polymarket:0xfba1944e3a766b128d79d1c344e6b87bbbcd422a9eebe8a2111d4cf97262f238 | Russia-Ukraine peace talks by November 30, 2026? |
| train | polymarket:0x13020efe51380a9c239edc3fff72de8403eca48d4a5e377d37ecaaf1768e1495 | Will Reps lose Senate Seat in any Trump+10 State and win in a Kamala State? |
| train | polymarket:0x1a8fadca151b214722192338aa6ea3ec4122902576fb4192d7f6da3dd3a8f9ec | Will the Republican Party win the PA-07 House seat? |
| train | polymarket:0x1fcd3ae1354548976caa4e7a6185ef2be6226c33388454c6f1467a07788e5546 | Will Chuck Schumer be the next US Senate Minority Leader? |
| train | polymarket:0x26204bf09dffb4ef6f231b4da167464f4bdc1fcd5d05251e5f97678bb852bab5 | Will the Republican Party win the KY-06 House seat? |
| train | polymarket:0x27125b38c94335d4f4fe770a94c285758cff76279a29b337f6e1f352d7eefee1 | Will Democrats win exactly 5 House seats in Arizona in the 2026 midterm elections? |
| train | polymarket:0x39c39e8299ee7dfd327025b564febd9a581692a93f0e07742898c6cd638a1ad7 | Will the Democratic Party win the MN-04 House seat? |
| train | polymarket:0x4fc8fa3232d953ba415ec7bfc2a494d8a01f7001b2e5c4e07fb4f4e4b931af32 | Will the Republican Party win the MI-04 House seat? |
| validation | polymarket:0x50f740162f52bcef8c8035e5b175c7ad6f5230b7ffbed4cbd5733ff93fc91168 | Will no one leave the Trump Cabinet before 2027? |
| validation | polymarket:0x7906968a07f6e8d52400965cda542cbf7eecad2a01491a70163ee5d8def0a2e0 | Will Otzma win 8-9 seats in the 2026 Knesset elections? |
| train | polymarket:0x7d8ec7081ebac5b628ea2875a02172359e89954e6390a94a306ea8721a4e9940 | Will the Democrats win Denton County in the Texas Senate race in 2026? |
| validation | polymarket:0x81945f2b085ed850d2270f889f0d22626542d8f3f4acf68d1930b86529a1b8c1 | Will Ra'am win exactly 6 seats in the 2026 Knesset elections? |
| validation | polymarket:0x9144a020549bc624bd925f7c6e4e0255b30f47f7f5727433287191fc4087b307 | Will Reservists and New Economic Party win a seat in the 2026 Knesset elections? |
| train | polymarket:0x9aba5bf074182d803c1b6a10814497875562ebb1c62483b36d2a305fc49e0792 | Will Bernadette Wilson win the 2026 Alaska governor election? |
| train | polymarket:0xa89bc5ec9129faa68708cf7cd24f50b6391ee2196547cc495f353915b4bd6680 | Will the Democratic Party win the CA-16 House seat? |
| train | polymarket:0xb00b60bd8636a38909fe71a19bf89b67a4352981690264091d2091393b8413df | Will the Republican Party win the CO-05 House seat? |
| train | polymarket:0xb743353be80ee4d0ddcddb7551288f1745a7907f96a2f169a9932d5d70b9c0b6 | Will Doris Matsui win the CA-07 House seat? |
| validation | polymarket:0xc83347e2b7a1d1341cba0fc6d03696c3be31c783b732355a04c8f8621ef4df09 | US x Iran ceasefire continues through November 15? |
| train | polymarket:0xcd945b413249f1b254e84014fad51e6db5d2b719891c6f116830c95e2e77d226 | Will the Democratic Party win the NY-24 House seat? |
| train | polymarket:0xd1f23e2bc9c61979e1c9f53bd0b76de8ef9cf5bcbc92ecfbccfbf67bfd3c8801 | Will the Democratic Party win the TX-15 House seat? |
| train | polymarket:0xdd5b568a1b1066258cd7fa7a7083de550a092157959dc850e49e6384847955ae | Will the Republican Party win the MN-08 House seat? |
| train | polymarket:0xe0fbb3e61e61b14f5fef15ffdd0e2a0c6cf4336bb5b15877fe3e3c9fdcc6bc7f | Will the Democratic Party win the MT-01 House seat? |
| train | polymarket:0xf9b68b99b3ca714f63e49c5a595ade99bf65585e00bfa0e2ebd112cdc090456c | Will the Republican Party hold exactly 51 Senate seats after the 2026 midterm elections? |
| validation | polymarket:0xfa1c2ce545ca2403426e16d6385c8ef19172a0f1bc7fc7806069bd785f2c7c62 | Will Keanin Loomis win the 2026 Hamilton, Ontario mayoral election? |
| train | polymarket:0xfbcc2861e7cdb24eeaca84847552566d4b43ff921c93c544ef88304be8c984b5 | Will voter turnout in the 2026 Serbian parliamentary election be 62-66%? |
| train | manifold:SyhgEZC68s | Will the Democrats win the 2026 Texas Senate Election? |
| validation | manifold:UynZghygcA | Will Switzerland pass the referendum 'No to a 10 Million Switzerland'? |
| train | manifold:ZQvUHx5d2tphDz1tJSMM | Will there be official peace talks involving both Putin and Zelenskyy before Aug 2026? |
| validation | manifold:ghI9lZO0CP | US x Iran permanent peace deal by May 31? [Polymarket] |
| train | manifold:hEZcA8l59I | Will Musk pay the salaries of TSA agents during shutdown? |
| train | manifold:nPUoIYsNtZKsF3qIzDlk | Will independence supporting parties maintain a majority in the next Scottish Parliament Election? |
| train | manifold:uISNlAqC2E | Republicans have a House majority after 2026 midterms? |
| validation | manifold:NNlsyzOsns | Will Iran officially announce a blockade/closure of the Strait of Hormuz for more than 48 consecutive hours by July 2026 |
| validation | manifold:cnlR6p5sZl | US - Iran nuclear deal by end of June? |
| validation | manifold:pLOp6I9sCg | US x Iran permanent peace deal by June 30? [Polymarket] |
| train | manifold:UIqUE80RhN | Will Andy Burnham win a majority of the vote in the Makerfield byelection? |
| train | manifold:cSl98uE2dt | Restore Britain ≥4% in Makerfield by-election? |
| validation | manifold:dUzApqSQdN | Will Hamas “disarm and relinquish power” in Gaza? |
| train | manifold:lUSdpt96lp | Will Ukraine gain more territory than it loses in any month of 2026? |
| train | manifold:2lZdlsyUPh | Will Democrats control both the House and the Senate after the 2026 midterms? |
| train | manifold:dSaVvMLpLbwaLLUGfGfK | Will China invade Taiwan before the 2026 midterms? |
| train | manifold:y8LztqQUPS | Will Russia gain more territory than it loses in June 2026? |
| train | manifold:BpoEJNtlQoDBpfjBmK0y | Will Republicans win the Senate in the 2026 elections? |
| train | manifold:NcuQEz998g | Will the Federal Reserve hike interest rates in 2026? |
| train | manifold:cyczlIsszn | Will Russia gain more territory than it loses in July 2026? |
| train | manifold:0N8CI06Shc | Will the US attack Cuba before the 2026 midterm elections? |
| train | manifold:0g05Ecq2Ug | Russia announces new wave of mobilization before November 2026 |
| train | manifold:ULun8EOAAn | Will Dan Sullivan win re-election to Alaska's Senate seat in 2026? |
| train | manifold:s6IEnP0Ig8 | Will the Democrats win a majority in the House of Representatives in the 2026 elections? |
