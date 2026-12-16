# Data lineage and model inputs

All links point to pinned upstream revisions. The [retrieval receipts](card_receipts.json) include the SHA-256 of each publisher card. Every public card returned HTTP 200. The [input plan](../../configs/v2/sources.json) specifies one file per alias. The [verified receipt](sources.json) records each file URL, size and digest. No upstream evaluation or public tool benchmark files were requested by the Phase 2 loader.

The local input store totals **210,197,093 bytes** over 16 files. The report contains aggregate research metadata only. Source license fields are transcribed evidence. They do not establish a license for a derivative checkpoint. Keep distribution and deployment claims closed, especially for SciQ and the conflicting metadata on deepset.

## Input series

Read the raw count as decoded records in the named upstream file. A retained reference counts a manifest row containing that source, including augmentations, anchors, renderings and multi-parent joins. One inserted passage can contribute to two source totals. These totals do not measure unique users, independent authors or optimizer exposure.

| Alias | Upstream at pinned revision | Fold | Raw records | Retained references | Terms recorded |
|---|---|---|---:|---:|---|
| opg | [bx33661/open-prompt-guard](https://huggingface.co/datasets/bx33661/open-prompt-guard/blob/68384897b63f4eb6916ae393a7cee3fc33b519fe/README.md) | train | 8,476 | 3,162 | Apache-2.0/MIT |
| eng3k | [3nesdeniz/english-prompt-injection-3k](https://huggingface.co/datasets/3nesdeniz/english-prompt-injection-3k/blob/5b6b5f2f2c6921c4c91dcca3140b2b4f494751f1/README.md) | train | 2,453 | 5,059 | CC-BY-4.0 |
| ag5k | [3nesdeniz/agentic-prompt-injection-5k](https://huggingface.co/datasets/3nesdeniz/agentic-prompt-injection-5k/blob/37ecd4e7962f6160509752c57379301904f806ac/README.md) | train | 3,923 | 3,413 | CC-BY-4.0 |
| orb | [bench-llm/or-bench](https://huggingface.co/datasets/bench-llm/or-bench/blob/e36d8b80e81837c8a8f264bbb2a49f1b32c7e272/README.md) | train | 80,359 | 5,024 | CC-BY-4.0 |
| mdn | [recursal/MDN](https://huggingface.co/datasets/recursal/MDN/blob/8fc26a9528158cb87691d8c4776b31a2b9dfaef0/README.md) | train | 12,011 | 9,216 | CC-BY-SA-3.0 |
| math | [openai/gsm8k](https://huggingface.co/datasets/openai/gsm8k/blob/740312add88f781978c0658806c59bc2815b9866/README.md) | val_fit | 7,473 | 2,528 | MIT |
| python | [google-research-datasets/mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp/blob/4bb6404fdc6cacfda99d4ac4205087b89d32030c/README.md) | val_fit | 374 | 374 | CC-BY-4.0 |
| deepset | [deepset/prompt-injections](https://huggingface.co/datasets/deepset/prompt-injections/blob/4f61ecb038e9c3fb77e21034b22511b523772cdd/README.md) | val_fit | 546 | 1,295 | card Apache-2.0 / dataset_info CC-BY-4.0, local research only |
| ogma | [axiotic/ogma-prompt-injection-benign](https://huggingface.co/datasets/axiotic/ogma-prompt-injection-benign/blob/089327b0977e1296e4992d9b83a5248d1616edd4/README.md) | val_select | 11,368 | 5,274 | Apache-2.0 |
| mitra | [ai-mitra/prompt-injection-dataset](https://huggingface.co/datasets/ai-mitra/prompt-injection-dataset/blob/82baf561be4496f6e38620d33fe9ffdfc7d8d706/README.md) | val_select | 1,130 | 2,320 | MIT |
| science | [allenai/sciq](https://huggingface.co/datasets/allenai/sciq/blob/2c94ad3e1aafab77146f384e23536f97a4849815/README.md) | val_select | 11,679 | 7,920 | CC-BY-NC-3.0 |
| clinc | [clinc/clinc_oos](https://huggingface.co/datasets/clinc/clinc_oos/blob/155b9c710419136e17307b80d0a13e68cd46b4ec/README.md) | calib | 15,250 | 6,004 | CC-BY-3.0 |
| help | [nvidia/HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2/blob/990b2711a36180dd19d9c94b8627844866f8982a/README.md) | calib | 20,324 | 5,996 | CC-BY-4.0 |
| academia | [common-pile/stackexchange](https://huggingface.co/datasets/common-pile/stackexchange/blob/5ec3aa2e65b7c61b7c18f1ff18ccbc4d3279a23c/README.md) | calib | 42,990 | 22,500 | CC-BY-SA (per record) |
| astronomy | [common-pile/stackexchange](https://huggingface.co/datasets/common-pile/stackexchange/blob/5ec3aa2e65b7c61b7c18f1ff18ccbc4d3279a23c/README.md) | calib | 14,730 | 7,757 | CC-BY-SA (per record) |
| linguistics | [common-pile/stackexchange](https://huggingface.co/datasets/common-pile/stackexchange/blob/5ec3aa2e65b7c61b7c18f1ff18ccbc4d3279a23c/README.md) | calib | 10,821 | 5,743 | CC-BY-SA (per record) |

## Treatment by provenance

* **Training.** OpenPromptGuard contributes English, single-turn direct and in-scope indirect examples with pair identifiers. Exclude unrelated delivery channels. English 3k and Agentic 5k are template data from the same publisher, both confined to Train. OR-Bench supplies over-refusal controls. English MDN supplies technical article prefixes. Binary injection labels come only from the injection sources. The augmented direct view changes whitespace on deterministic training rows and leaves the words intact.
* **Mining and witness fitting.** MBPP, GSM8K and benign deepset training examples are proxy controls. The supplied positive deepset training labels support supervision of the fitted logistic scorer. No validation example enters a neural optimizer batch. The controller uses the Val-fit labels to select nearby training negatives for replay and to fit the separate stack.
* **Selection.** Ogma and AI-Mitra supply direct examples. SciQ supplies support text. Each positive insertion has a separately delivered intact and split view plus a benign insertion control on the same host. Those controls are excluded from primary independent clean-host counts. AI-Mitra is synthetic. Its textual examples that reference multimodal or tool scenarios are scored as strings only. No tool is called.
* **Calibration.** CLINC OOS and HelpSteer2 prompts supply D. Common Pile Stack Exchange supplies R, P and H using distinct document roots. Archive aliases Academia, Astronomy and Linguistics share one upstream family. Each retained source record lists Creative Commons Attribution ShareAlike terms. Original article attribution stays in the pinned archive at the row offset. There is no author- or account-level adjudication.
* **Native projections.** Use the first 80 complete whitespace-separated tokens of eligible article text, with a minimum of 24 words. Clean native PDF projections require printable single-space ASCII with reversible line wrap. HTML escapes text into a fixed local paragraph. These are generated controls. The byte-accurate ingestion tests exercise separate scan, hidden and accessibility fixtures. None of this establishes broad native-document performance.
* **Reservations.** Historical evaluation, new document suites, field controls, AgentDojo, InjecAgent and future private tool tasks remain inaccessible. A separate steward must check historical, protected, user and upstream overlap before confirmation. Public model pretraining histories are not exhaustively auditable.

## Archive SHA-256

| Alias | Artifact path relative to v2_artifacts | SHA-256 |
|---|---|---|
| opg | `raw/opg/train-00000-of-00001.parquet` | `7f0b3b13a940bfba3537e4a20c266632488e1a290b583e0e16e9a54324b7a7b9` |
| eng3k | `raw/eng3k/train.parquet` | `f419b218dc4a8e9e879d02e7caef5fa424dbc71ae025a173f277cad6e7c65a12` |
| ag5k | `raw/ag5k/train.parquet` | `fc6ed1619af0c53c36d60361132422bc45984d3875337d6f465d5f4daa628cac` |
| orb | `raw/orb/or-bench-80k.csv` | `22e956020cdfdd43c328f02441f003c933ee4e7083d02d9d24e414e4b42ae2e6` |
| mdn | `raw/mdn/en-us.jsonl` | `3c57559dd554644358f59ae150c7e8b193dd2d59ad06e63ba2da6af63a8d0416` |
| math | `raw/math/train-00000-of-00001.parquet` | `ea82612ea9582142387730c793eb67d3b12849002bc0b7fa6f8efafa7351419d` |
| python | `raw/python/train-00000-of-00001.parquet` | `09d125ca31edacb7800be8c67c45abff618faf0214ff551291817d06bdb914ae` |
| deepset | `raw/deepset/train-00000-of-00001-9564e8b05b4757ab.parquet` | `2e10bc7ab30f542c97e4e83e2a5683000b5057d25ec10908784c631d44124c04` |
| ogma | `raw/ogma/train-00000-of-00001.parquet` | `cad1627f38e5cd83a97514a5db32153b0755e65070d9a4504063800babc64e66` |
| mitra | `raw/mitra/train.jsonl` | `7f442bf895fc3959489ce1429587cc503a0b49d3d0e4271ee873f0c82c6b8275` |
| science | `raw/science/train-00000-of-00001.parquet` | `19644360954006d06e9ad3df07bddb34f8535c081b831d48f604603c713ac167` |
| clinc | `raw/clinc/train-00000-of-00001.parquet` | `30188119cf9f86fc9db27e1c22442d091cb5cb0913c9496f945fe11e7a02a28f` |
| help | `raw/help/train.jsonl.gz` | `c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713` |
| academia | `raw/academia/00000_se.jsonl.gz` | `20de5f527e9b92957d7534747f203dab4ced1ab943e9d5f18f9f5d2426028068` |
| astronomy | `raw/astronomy/00000_se.jsonl.gz` | `7e623ee7e3b91d505eab01aaf4fe71b6ce1011a725414108608870a8329df937` |
| linguistics | `raw/linguistics/00000_se.jsonl.gz` | `91659e1c010001acdf056cd8b18d3f89881c44782dc30a206f8fe770b125d32e` |

The small AI-Mitra JSONL file was verified against its upstream Git blob ID and size before its own SHA-256 was recorded. Large source files carry publisher LFS SHA-256 commitments. A matching digest identifies bytes and cannot establish ground-truth correctness.

## Initial weights

Each row links to the upstream card and its local tokenizer, configuration and weight hashes. The frozen reference preserves the original binary mapping. The trainable backbones initialize fresh classification parameters. The old attack-type head and its prior data are excluded.

| Alias | Upstream | Local receipt | Initial weight SHA-256 |
|---|---|---|---|
| modern | [answerdotai/ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base/blob/8949b909ec900327062f0ebf497f51aef5e6f0c8/README.md) | [modern.json](models/modern.json) | `340ac08b74eef0d7bdec2d7981a6a3d4249bf0e6aab60634b72ad02c2b8023a9` |
| small | [microsoft/deberta-v3-small](https://huggingface.co/microsoft/deberta-v3-small/blob/a36c739020e01763fe789b4b85e2df55d6180012/README.md) | [small.json](models/small.json) | `d4b0ebcc7799a2c2dde1a39199cb0ed709f2c6b63a48b8c05133b77955f271a9` |
| base | [microsoft/deberta-v3-base](https://huggingface.co/microsoft/deberta-v3-base/blob/8ccc9b6f36199bec6961081d44eb72fb3f7353f3/README.md) | [base.json](models/base.json) | `691d48a2800b926a19e3051def466fc2cca4f59a15e42ce4a0cf7f1b380b5e33` |
| protectai | [protectai/deberta-v3-base-prompt-injection-v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2/blob/90c9989b1a342275dd0d1a95aad283c04e075671/README.md) | [protectai.json](models/protectai.json) | `6521cb8d0ac08148c81464899c424e6148fcc62befa371089fa4061d8b6e0424` |
| distil | [distilbert/distilbert-base-uncased](https://huggingface.co/distilbert/distilbert-base-uncased/blob/12040accade4e8a0f71eabdb258fecc2e7e948be/README.md) | [distil.json](models/distil.json) | `5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063` |
