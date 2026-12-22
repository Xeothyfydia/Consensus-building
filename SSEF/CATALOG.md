# Source revisions

[Reader guide](README.md) · [Summary](../README.md)

Snapshot of the 97 source branches before consolidation. Each link opens the exact source tree at the recorded commit. Use the branch name to fetch history and the linked revision to reproduce that version. Earlier pilots and candidate collections are included for provenance.


## claude

| Source | Revision | Latest change |
|---|---|---|
| `claude/claim-count-labels` | [400705f4](https://github.com/Xeothyfydia/Consensus-building/tree/400705f422680a9c86509cb60afe732dd47da2b4) | Add outcome-blind claim-count-rule labels for the training archive |
| `claude/crowd-price-scripts` | [9be80b6f](https://github.com/Xeothyfydia/Consensus-building/tree/9be80b6f976b7b25cd5f04ec9ab7bb1097cf36ca) | Add the scripts that produced the batch 1 and news-training crowd prices |
| `claude/eager-goldberg-oymsz8` | [7c5d9755](https://github.com/Xeothyfydia/Consensus-building/tree/7c5d975519e7248d940b365ba91d57c63f4cf789) | Add the scripts that produced the batch 1 and news-training crowd prices |
| `claude/fresh-batch-2` | [42d6c102](https://github.com/Xeothyfydia/Consensus-building/tree/42d6c102e565f0a81978bd9f1a0c30b8e6fdda37) | Build fresh batch 2 and pin it for the frozen coverage test |
| `claude/fresh-batch-3` | [90f3a099](https://github.com/Xeothyfydia/Consensus-building/tree/90f3a0997766154dddc2604c1a05fc56d5bcb29d) | Build fresh batch 3 and pin it for the frozen coverage test |
| `claude/fresh-batch-packets-2026-12` | [6d339425](https://github.com/Xeothyfydia/Consensus-building/tree/6d33942525109a8ba64c492326580f3d4c5c4e08) | Build and pin the December 2026 fresh-family batch |
| `claude/lora-news-training` | [ed610d08](https://github.com/Xeothyfydia/Consensus-building/tree/ed610d084423739c5beeed2d727c7c67f45deb2d) | Add news_lora_test: train a 3B LoRA on news_training.zip and run the frozen coverage test with it |
| `claude/news-training-data` | [53c8982c](https://github.com/Xeothyfydia/Consensus-building/tree/53c8982cf74345e40af5e7d585cf79be3ec7730f) | Build news_training.zip: 70 priced, in-window labelled questions (23 raise / 24 lower / 23 hold) |
| `claude/project-thread-2bmjvz` | [276b74f0](https://github.com/Xeothyfydia/Consensus-building/tree/276b74f063b237117336f0ae27a69956890f3e46) | Score all six hard-number configurations and report paired bootstrap intervals |
| `claude/project-thread-2noj61` | [da1a7e6a](https://github.com/Xeothyfydia/Consensus-building/tree/da1a7e6a970f8ccf3e7382429abaa887329396ff) | Expand dated training evidence to 3,013 stored forecasting checkpoints |
| `claude/project-thread-3a8hci` | [d20e36e8](https://github.com/Xeothyfydia/Consensus-building/tree/d20e36e80d6da4e29176bc0356f6f1eecede6b28) | Add project handover document |
| `claude/project-thread-674b1r` | [10269e77](https://github.com/Xeothyfydia/Consensus-building/tree/10269e7735b681fabf20188349ae2e946a35fec3) | Teacher rationales: report the null result |
| `claude/project-thread-ai1ufp` | [22d17b56](https://github.com/Xeothyfydia/Consensus-building/tree/22d17b56a8c6792726c700507a37de5b8d8211ee) | Apply final teacher fact leak filter across all 600 questions |
| `claude/project-thread-nqf3uh` | [2fff2d01](https://github.com/Xeothyfydia/Consensus-building/tree/2fff2d01d0057c15c21a4e98e7ec988f2445739d) | Make evidence timing notebook run on Kaggle |

## codex

| Source | Revision | Latest change |
|---|---|---|
| `codex/27b-cpu-preflight` | [c21b4ac4](https://github.com/Xeothyfydia/Consensus-building/tree/c21b4ac4acc9b505f3a49e6dfbd724ed856db3c9) | Add resumable pinned 27B pilot runner and CPU replay path |
| `codex/27b-enriched-training` | [3f588f0a](https://github.com/Xeothyfydia/Consensus-building/tree/3f588f0a113e1ed2374b31ae87c4f8c7eb75bcb7) | Build enriched 27B training inputs and verify 148 exact prompt changes |
| `codex/2b-reproducibility-v1` | [c426dc2f](https://github.com/Xeothyfydia/Consensus-building/tree/c426dc2f1b2ef300f8caaddcdfc2255dce638725) | Archive Codex-distilled 2B adapter and validation sensitivity outputs |
| `codex/a40-contract-check` | [398b1412](https://github.com/Xeothyfydia/Consensus-building/tree/398b1412ad1d6ae82a644e673c646ac817c13639) | Prepare resumable E09C student comparison on prior evidence and repeated measurements |
| `codex/a40-e09e` | [5f3c2c50](https://github.com/Xeothyfydia/Consensus-building/tree/5f3c2c506bdaa2b5d4fed6a75eae44c6008c3ca9) | Separate prior numerical evidence and instructions in resumable A40 E09E |
| `codex/a40-e09f` | [54661b1c](https://github.com/Xeothyfydia/Consensus-building/tree/54661b1cd97edd28a27d74a6ac2de0bb544ffd70) | Prepare resumable A40 E09F history, repetition and formatting controls |
| `codex/a40-e09h` | [51d4692e](https://github.com/Xeothyfydia/Consensus-building/tree/51d4692eec3e821e485060388b50b5afb11ea396) | Add resumable E09H A40 matched numerical change experiment for the original 2B adapter |
| `codex/a40-e09i` | [b35249a3](https://github.com/Xeothyfydia/Consensus-building/tree/b35249a3dc199af263f279b62c26835500326556) | Set up E09I matched historical relevance controls on A40 |
| `codex/a40-e09m` | [831a1272](https://github.com/Xeothyfydia/Consensus-building/tree/831a12721fb3675140d970d3a534d82354317b1a) | Run matched E09M numerical removal on 324 archived validation cases |
| `codex/a40-e09t` | [81f43a1b](https://github.com/Xeothyfydia/Consensus-building/tree/81f43a1b68c3317ee12ad4133d53523fc08ad26c) | Test explicit evidence change labels against neutral labels on A40 validation |
| `codex/a40-e09u` | [1c245f28](https://github.com/Xeothyfydia/Consensus-building/tree/1c245f28cb063ffbc4606e0fb6f73f0e8704a3cb) | Compare explicit publication age with matched placeholders on A40 validation |
| `codex/a40-e17-base2b` | [31690cab](https://github.com/Xeothyfydia/Consensus-building/tree/31690caba66aa1212082e08a2f897a1ab4282961) | Pair A40 base and original 2B inference on E17 full and routed prompts |
| `codex/a40-e17b` | [b4763973](https://github.com/Xeothyfydia/Consensus-building/tree/b476397302bc32ffba1d6c1a4026eaf59e3dba24) | Fix E17B manifest JSON round trip and preserve failed startup manifest |
| `codex/a40-e17de` | [f66c620e](https://github.com/Xeothyfydia/Consensus-building/tree/f66c620e40c9c6dce274ca97335005a0c4a13f70) | Run paired full and removed evidence baselines after verified A40 E17B completion |
| `codex/a40-framing-results` | [68efa6fb](https://github.com/Xeothyfydia/Consensus-building/tree/68efa6fb90115ffcef5cdf95bc28aacb1def2101) | Archive A40 validation prompt comparison |
| `codex/a40-oakd-full` | [f6fb0d0f](https://github.com/Xeothyfydia/Consensus-building/tree/f6fb0d0f797051d57d8927c074d5ac84a4fadfce) | Evaluate verified outcome-aware 2B adapter with ungated A40 prompts on matched validation and test cohorts |
| `codex/a40-price-history` | [80cb06c7](https://github.com/Xeothyfydia/Consensus-building/tree/80cb06c755cbcacc9d210f9b6d82f2562c159a7a) | Compare previous crowd quote and measurements against frozen A40 E09R on validation |
| `codex/a40-price-history-results` | [c1d4463f](https://github.com/Xeothyfydia/Consensus-building/tree/c1d4463feb1182cebae52097dc81f36e7ea6ddae) | Archive A40 historical crowd probability and numerical evidence validation results |
| `codex/a40-validation-framing` | [a2286dac](https://github.com/Xeothyfydia/Consensus-building/tree/a2286dacb00e3d2c60f7523fd7464d9ff61adee6) | Prepare matched A40 validation of neutral, adjustment and signed-change prompts for both 2B students |
| `codex/checkpoint-distillation` | [fb2d7012](https://github.com/Xeothyfydia/Consensus-building/tree/fb2d701247f3456ce48dfb8cb5bf00123840f330) | Publish checkpoint teacher pilot outputs |
| `codex/checkpoint-transfer-additions` | [eea09781](https://github.com/Xeothyfydia/Consensus-building/tree/eea0978182392356c24ed7a4a1495e32550e1261) | Apply verified checkpoint additions to shared context |
| `codex/checkpoint-transfer-original` | [390fff96](https://github.com/Xeothyfydia/Consensus-building/tree/390fff969d99120c25b1a71c7107f9f4c97b3e32) | Restore historical checkpoint context |
| `codex/e09-raw-results` | [b6cc449a](https://github.com/Xeothyfydia/Consensus-building/tree/b6cc449a6048229836666a684e0f5247901b1738) | Archive E09 A40 numerical interpretation and freshness results |
| `codex/e09b-cpu` | [446c39c6](https://github.com/Xeothyfydia/Consensus-building/tree/446c39c69c53afb138627484d4088c082d0d49f9) | Replay E09B adaptive evidence selection with paired family uncertainty |
| `codex/e09c-raw-results` | [6a75bd94](https://github.com/Xeothyfydia/Consensus-building/tree/6a75bd94e98ff42380a9ad9e5c0a0fd3fde2a17d) | Archive E09C temporal evidence comparison results |
| `codex/e09d-cpu` | [811cb057](https://github.com/Xeothyfydia/Consensus-building/tree/811cb057708f12f770f0ca23a4c7a51731619cd3) | Verify E09C and assess family sensitivity and rationale examples in E09D |
| `codex/e09e-raw-results` | [5a9f2133](https://github.com/Xeothyfydia/Consensus-building/tree/5a9f21334c511009471aa5278063166207267111) | Archive E09E factorial historical evidence and instruction experiment |
| `codex/e09f-raw-results` | [ce42f49a](https://github.com/Xeothyfydia/Consensus-building/tree/ce42f49a774f7a20e7c8d5c6d9525a2904f99322) | Archive E09F temporal evidence and formatting controls |
| `codex/e09h-raw-results` | [221e82ee](https://github.com/Xeothyfydia/Consensus-building/tree/221e82eeae0f4a4e14d852e53fbf581b420864ae) | Archive E09H explicit numerical change experiment |
| `codex/e09i-raw-results` | [0513c174](https://github.com/Xeothyfydia/Consensus-building/tree/0513c174f3aac87e53558038ade347f81aa1f15a) | Archive E09I historical evidence relevance controls |
| `codex/e09m-raw-results` | [cedf48fd](https://github.com/Xeothyfydia/Consensus-building/tree/cedf48fd15aa74ac36804094fe6858e4a38bed73) | Archive E09M matched numerical evidence ablation results |
| `codex/e09r` | [d1fd0b6e](https://github.com/Xeothyfydia/Consensus-building/tree/d1fd0b6e516d439fe994ec5d1490253ba2d9ca31) | Replay E09R selective removal and check family sensitivity |
| `codex/e09r-paired` | [6ac94d72](https://github.com/Xeothyfydia/Consensus-building/tree/6ac94d7281611883f97b67205f06d4f970eaa8ea) | Pair original and job 931 adapters on E09R validation through Slurm |
| `codex/e09s-adjustments` | [a6f19d47](https://github.com/Xeothyfydia/Consensus-building/tree/a6f19d475d20915e8de1c14e9692d136424d279d) | Verify archived E09I and analyze repeated evidence, gating and family effects |
| `codex/e09t-raw-results` | [879c3abc](https://github.com/Xeothyfydia/Consensus-building/tree/879c3abcf9752868eb3cc6d59c66cf529dff400a) | Archive E09T explicit evidence freshness experiment |
| `codex/e09u-raw-results` | [bcba4649](https://github.com/Xeothyfydia/Consensus-building/tree/bcba464947c757fbe541d25d34660d8207172c2d) | Archive E09U explicit evidence age experiment |
| `codex/e09v` | [20269a22](https://github.com/Xeothyfydia/Consensus-building/tree/20269a22332eb007e17110944f561c240f4d095e) | Replay E09U and audit paired adjustment size, reversals and novelty in E09V |
| `codex/e17b-raw-results` | [c666e119](https://github.com/Xeothyfydia/Consensus-building/tree/c666e11961bcd89c2ffc004f34c9a733c7f0d237) | Archive E17B factorial prompt compatibility results |
| `codex/e17de-raw-results` | [8a2dce95](https://github.com/Xeothyfydia/Consensus-building/tree/8a2dce95038dad3fa5f1de0cd45a891f6452be77) | Archive E17D and E17E full and removed evidence baselines |
| `codex/e18-4b-original` | [4c11a1f6](https://github.com/Xeothyfydia/Consensus-building/tree/4c11a1f689000fe6c9f32983af88d8c75f2da748) | Prepare resumable E18-4B LoRA with original Codex targets and paired scoring |
| `codex/e18-followup` | [2fc72739](https://github.com/Xeothyfydia/Consensus-building/tree/2fc72739dc28d0975976b51f097cb6175ccfda1b) | Queue verified 4B E09R and full-precision neutral inference after E18 array 995 |
| `codex/e22-raw-results` | [66add2e5](https://github.com/Xeothyfydia/Consensus-building/tree/66add2e5ff2a8d54df9b492d1efa8ba5ddd3794d) | Archive E22 A40 numerical evidence ablation results |
| `codex/e24-raw-results` | [6d374051](https://github.com/Xeothyfydia/Consensus-building/tree/6d374051a05197564f069a6ac68f6fb3e6129277) | Archive E24 A40 raw forecasts and rationales |
| `codex/experiment-3-results` | [aa2a6022](https://github.com/Xeothyfydia/Consensus-building/tree/aa2a6022649116b95c34e36f22bb2ea096da7ec0) | Save experiment 3 Qwen 27B failure audit |
| `codex/family-mix-9b` | [0ab67ead](https://github.com/Xeothyfydia/Consensus-building/tree/0ab67ead2fa766963bfd5cce3a36f18f5a1261c8) | Verify mixed T4/A40 political rerun and score 26 paired updates against frozen 9B and crowd |
| `codex/family-mix-9b-results` | [1d169f22](https://github.com/Xeothyfydia/Consensus-building/tree/1d169f22599b91703e194d10066446f44952a064) | Add complete 252-checkpoint Qwen 9B family-mix forecasts |
| `codex/feedback-e09r` | [4a726e4c](https://github.com/Xeothyfydia/Consensus-building/tree/4a726e4ce6156d49ce291deadb43289d3b279448) | Queue feedback 2B E09R replication after successful parent with paired archived controls |
| `codex/final-h100-results-v1` | [8aa41c22](https://github.com/Xeothyfydia/Consensus-building/tree/8aa41c22f8cb78b362d42221130bda8c0c491ccb) | Archive final H100 experiments and verified E17 held-out forecasts |
| `codex/final-h100-results-v2` | [f6709e04](https://github.com/Xeothyfydia/Consensus-building/tree/f6709e04aadea4b80c32e79a3ffbc9242b6fdce1) | Archive E17C and E18 training, adapters, validation, test and prompting results |
| `codex/h100-e17c` | [37d3d463](https://github.com/Xeothyfydia/Consensus-building/tree/37d3d46351b8f3490ad07673d2fe798c8342e336) | Prepare post-hoc E17C H100 retraining with matched fresh answers and original adjustment prompt |
| `codex/h100-e23` | [a93781dc](https://github.com/Xeothyfydia/Consensus-building/tree/a93781dc3a9ef12b58254b0f79c5a713a6bea134) | Complete E23 validation quote interaction with frozen job replay and paired family bootstrap |
| `codex/h100-gemma-four` | [7dfd7501](https://github.com/Xeothyfydia/Consensus-building/tree/7dfd7501c54c5012bb2dc8bcde6b2aadc7943377) | Prepare matched Gemma 3 teacher and outcome-feedback training with E09R and capped evaluation |
| `codex/h100-neutral-four` | [7b7f8099](https://github.com/Xeothyfydia/Consensus-building/tree/7b7f80998465b476be0ae4e4f4fb3b83c201f885) | Match neutral 4B inference to frozen Gemma and Qwen weekend runs |
| `codex/h100-oakd-results` | [8ffb4c77](https://github.com/Xeothyfydia/Consensus-building/tree/8ffb4c77b10c11968f9d699fabd88ee0bf6e18a4) | Archive Qwen 0.8B original OAKD training and evaluation results |
| `codex/h100-qwen4-weekend` | [1c57c17f](https://github.com/Xeothyfydia/Consensus-building/tree/1c57c17fd201b7d3f147a1b9d58bbf5483e1ec2e) | Queue matched Qwen 4B teacher and feedback runs with automatic recovery and fix Gemma config preflight |
| `codex/h100-results-20261222-090523` | [1e6d18a0](https://github.com/Xeothyfydia/Consensus-building/tree/1e6d18a02fb225334016816fd86748c934f324bd) | Archive completed H100 neutral prompting, Qwen 0.8B and Llama 3B experiments |
| `codex/h100-small-pair` | [f3bc48d8](https://github.com/Xeothyfydia/Consensus-building/tree/f3bc48d8d43fa2782f6ad75b26723c5a85c59f61) | Queue matched Llama 3.2 3B and Qwen3.5 0.8B comparisons after neutral-four |
| `codex/h100-teacher-feedback` | [cabe7bc0](https://github.com/Xeothyfydia/Consensus-building/tree/cabe7bc0a13e169b709339fafacc7fdd77f52e92) | Add train-only teacher revision feedback to matched 2B distillation on H100 |
| `codex/holdout-gap-bias-features` | [bafbaa18](https://github.com/Xeothyfydia/Consensus-building/tree/bafbaa186656bde9bca0814bb8d5f9ab486ccf13) | Record holdout gap research and reproducible diplomatic context features |
| `codex/numeric-checkpoint-baseline` | [0218222c](https://github.com/Xeothyfydia/Consensus-building/tree/0218222cd5f6447eade10667696629f86f76a453) | Record CPU numeric baseline results and coverage |
| `codex/oakd-2b-weights-v1` | [52ab48c7](https://github.com/Xeothyfydia/Consensus-building/tree/52ab48c799756a72820dd8c1a491411672c3a6da) | Transfer verified 2B OAKD adapter for A40 |
| `codex/overnight-2b` | [65fcc3e6](https://github.com/Xeothyfydia/Consensus-building/tree/65fcc3e6f0735b80c5019ae8469dd1d6b42c58c3) | Queue E39 signed adjustments and a second matched E12 training seed |
| `codex/paired-2b-148` | [f14825b5](https://github.com/Xeothyfydia/Consensus-building/tree/f14825b5abfb8efc8241e29b1796b6fa7db5d096) | Freeze four-arm explicit Yes wording diagnostic on fresh validation markets |
| `codex/political-9b-26-results` | [a0862899](https://github.com/Xeothyfydia/Consensus-building/tree/a0862899d64fdf471249ee430c1a4621c2d58ac2) | Save completed 26-checkpoint political 9B rerun |
| `codex/political-train-173-evidence` | [a22fe5a0](https://github.com/Xeothyfydia/Consensus-building/tree/a22fe5a039b5a056016fe4d060f4a782cb8edea7) | Finish source coverage for 173 political checkpoints |
| `codex/report-weekend` | [e326b9ba](https://github.com/Xeothyfydia/Consensus-building/tree/e326b9bacbdeafa58379fd61b7e20741b61cb040) | Lock weekend E17 paired freeze and scoring, record compact E09X and E09Z validation checks |
| `codex/teacher-pilot-recovery` | [5e73ba3a](https://github.com/Xeothyfydia/Consensus-building/tree/5e73ba3a558d1f0192291c5c0a4ded128e0eef7f) | Recover valid evidence holds and retry format failures |
| `codex/teacher-prompt-research` | [f149df5e](https://github.com/Xeothyfydia/Consensus-building/tree/f149df5e6a12e108b45233ed723a109c1de8f4ed) | Report matched prompt pilot and control variability |
| `codex/timeline-election-remainder` | [13e5e6b5](https://github.com/Xeothyfydia/Consensus-building/tree/13e5e6b5db7f27083a8ee9202911018c9a200d92) | Reuse time-safe election filing and return evidence |
| `codex/timeline-only-house-facts` | [b948a544](https://github.com/Xeothyfydia/Consensus-building/tree/b948a544942c0fdb9bf9d5ff1944864ed821f5e8) | Add dated House results for timeline-only checkpoints |
| `codex/train-nonpolitical-evidence` | [69446521](https://github.com/Xeothyfydia/Consensus-building/tree/69446521b34a5dc86020e860543e3be3fcb863f2) | Review 78 nonpolitical entertainment timeline-only training gaps |
| `codex/training-data-quality` | [99c317ff](https://github.com/Xeothyfydia/Consensus-building/tree/99c317ff61e953696753096869f12d3c1a32a0af) | Launch verified fresh Codex 2B SFT and paired history validation on one H100 |
| `codex/training-hardnumbers-remainder` | [655ef1bf](https://github.com/Xeothyfydia/Consensus-building/tree/655ef1bff2cf671996fdc29e7ed63e64cd530952) | Verify 119 historical context candidates and document relevance limits |
| `codex/validation-evidence-audit` | [e09bc9e0](https://github.com/Xeothyfydia/Consensus-building/tree/e09bc9e0783bf5c9d28abf48e90739450c18a699) | Review eight validation gaps and add three independent diplomatic figures |
| `codex/weekend-results-v1` | [b7f374ae](https://github.com/Xeothyfydia/Consensus-building/tree/b7f374ae8480a48d641b5e127fda7d47cdd87548) | Archive Gemma 4B, Qwen 4B and outcome-aware Qwen 2B weekend evaluation results |

## main

| Source | Revision | Latest change |
|---|---|---|
| `main` | [91fd74cc](https://github.com/Xeothyfydia/Consensus-building/tree/91fd74cc9c0e870b8f8019ccfa76a0c2a98f6bb0) | Merge pull request #15 from Xeothyfydia/codex/teacher-pilot-recovery |

## research

| Source | Revision | Latest change |
|---|---|---|
| `research/extension-numbers` | [5d7daede](https://github.com/Xeothyfydia/Consensus-building/tree/5d7daedef61a766708cd6288c2d38b7a57be4dd4) | Replay 27 extension facts and isolate supplementary dated numeric evidence |
| `research/political-timeline-dec10` | [e486c3b8](https://github.com/Xeothyfydia/Consensus-building/tree/e486c3b84fce00fbfb461b31a39d2b96c494965a) | Complete political evidence search and record unresolved boundary decisions |
| `research/prior-verification` | [ca0134af](https://github.com/Xeothyfydia/Consensus-building/tree/ca0134affc66fab595009fe052fab509444a93fd) | Audit 350 prior training checkpoints against source excerpts, cutoffs and prompts |
| `research/test-enrichment-v1` | [a6a9b232](https://github.com/Xeothyfydia/Consensus-building/tree/a6a9b2320c84f154f1021d68d43c197c71b9c9d2) | Extend blind evidence to 73 events and lock E09R evaluation by prior family exposure |
| `research/test-evidence-dec10` | [d701229f](https://github.com/Xeothyfydia/Consensus-building/tree/d701229f44b37130faca9626af015f555af9a3be) | Complete blind test quantitative coverage with a prior Montana justice election |
| `research/test-extension-dec14` | [18a3491f](https://github.com/Xeothyfydia/Consensus-building/tree/18a3491f9bc69af77463d72442996ab1a131487f) | Document held-out screened pool reconstruction and exhaustion |
| `research/test-verification-v2` | [6e64d74d](https://github.com/Xeothyfydia/Consensus-building/tree/6e64d74d7a3248b76901a88d426630ccc12f7ae1) | Screen five non-economic targets and freeze supplemental family-balanced validation comparisons |
