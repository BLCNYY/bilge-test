# An independent evaluation of three Bilge models on Turkish language tasks

**Ömer Balkan**

December 2026

## At a glance

*A short summary for readers who do not need the technical details. The evidence and caveats are in the sections below.*

TÜBİTAK, Türkiye’s national research council, released three open AI models named Bilge in December 2026. We tested them on a laptop against well-known open models of similar size or purpose.

- **Is it a chatbot?** No. The three released models complete text, translate, and search documents.
- **Language and common sense:** Bilge 9B did as well as or better than similar-sized models from Google and Alibaba on two common-sense tests.
- **Math:** This was its weak spot. Out of 1,319 word problems, Bilge solved 52%, Google’s Gemma 56% and Alibaba’s Qwen 75%.
- **Translation:** There was no clear winner. Four people rated the translations without knowing which model wrote them. All three models averaged above 4 out of 5, but the raters often disagreed.
- **Search:** This was its strongest result. Bilge put a relevant document first in 48 of 50 Turkish searches. The next best model managed 43. The test was small.
- **Can it run on a laptop?** Yes. Compressed versions ran on a MacBook Pro with 24 GB of memory. The 9B model used about 10 GB and the translation model about 15 GB.
- **Do our results match TÜBİTAK’s?** Only partly. Bilge has the highest average of these three models in TÜBİTAK’s table. In our tests, Qwen came first because of its lead in math. We do not know TÜBİTAK’s exact test settings, so we cannot explain the difference.

**In short:** Bilge is competitive with open models of its size. It stood out in Turkish search and fell behind in math.

## Abstract

We compared three models released by TÜBİTAK BİLGEM with open-weight alternatives on a MacBook Pro (Apple M5, 24 GB of unified memory). We scored 5,883 items per base model across four Turkish benchmarks. Giving each task equal weight, we obtained mean accuracies of 60.75% for Qwen3-8B-Base, 59.19% for Bilge-9B-base and 59.05% for gemma-2-9b. Bilge scored higher than Qwen on HellaSwag and PIQA under both scoring rules. On GSM8K-TR, Bilge trailed Qwen by 22.74 percentage points and Gemma by 4.32 points under the primary rule.

The order by mean accuracy differed between TÜBİTAK’s table (Bilge, Gemma, Qwen) and our evaluation (Qwen, Bilge, Gemma). Qwen’s GSM8K-TR result was a major contributor to this shift, at 66.34% in the published table and 74.68% in our run. Without TÜBİTAK’s full evaluation settings, we cannot determine why the scores differ.

In document retrieval, Bilge-embedding-1B ranked a relevant document first for 48 of 50 queries. Its top five results covered 97% of the relevant documents per query on average.

Three models translated 30 source sentences. Four non-expert raters assessed the 90 translations without seeing model names. For English to Turkish, overall means ranged from 4.45 to 4.49 out of 5. For Turkish to English, mean task adherence was 4.40 for Bilge and 4.72 for Gemma 3. The 95% bootstrap interval for this difference remained below zero after excluding the author’s ratings. Inter-rater agreement was low. In both directions, the intervals for Bilge’s overall differences from each comparator included zero.

## 1. Scope

We examined the accuracy of base models on Turkish questions, human ratings of translations between Turkish and English, the rank of relevant documents in search results, and the time and memory required to run the models locally. This study is independent of TÜBİTAK. TÜBİTAK has not endorsed it.

As of 13 December 2026, [BİLGEM’s official Hugging Face account](https://huggingface.co/BILGEM-AI) listed weights for three Bilge models. We excluded Bilge-1B-base and Bilge-gemma3-27B-it because we could not find their weights on that account. We included the instruction-tuned version of Gemma 3 only in the translation comparison.

| Task | Bilge model | Comparison models |
|---|---|---|
| Base language model | Bilge-9B-base | gemma-2-9b, Qwen3-8B-Base, Qwen3.5-9B-Base (earlier benchmarks and timing only) |
| Bidirectional translation | Bilge-gemma3-27b-translate | translategemma-27b-it, gemma-3-27b-it |
| Document retrieval | Bilge-embedding-1B | multilingual-e5-large, jina-embeddings-v3, F2LLM-v2-4B |

[Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base) uses the Qwen3 architecture and was trained from scratch on Turkish, English, mathematics and code. The [translation model](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate) was developed through continued pretraining and fine-tuning of Gemma 3 27B on bilingual data. [Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) is a bidirectional encoder adapted from a Bilge 1B checkpoint using contrastive learning. Its model card reports 1.3 billion parameters and 2,048 output dimensions. The base model and encoder carry the Bilge Community 1.0 license. The translation model carries the Gemma license.

## 2. Methods

### 2.1. BİLGEM’s Turkish benchmarks

We evaluated all three base models on the same items with identical prompts across BİLGEM’s four Turkish benchmarks. We compared SHA-256 hashes of the prompts and answer keys for each record. The links below identify the BILGEM-AI revisions used.

| Dataset | Local split | Available items | Scored items | Task |
|---|---|---:|---:|---|
| [ARC-Challenge-TR](https://huggingface.co/datasets/BILGEM-AI/ARC-Challenge-TR/tree/caec016d14e7f826a07803306a09f1ea58ceb43e) | test | 1,172 | 1,172 | Select an answer to a multiple-choice science question |
| [HellaSwag-TR](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR/tree/fded69e820b56bad5765d3dbc42cada5226a2a8a) | validation | 1,554 | 1,554 | Choose one of four endings for a Turkish passage |
| [PIQA-TR](https://huggingface.co/datasets/BILGEM-AI/PIQA-TR/tree/25db9688ee48e572de2331aab42912351fb0eb40) | validation | 1,838 | 1,838 | Choose between two ways to achieve an everyday physical goal |
| [GSM8K-TR](https://huggingface.co/datasets/BILGEM-AI/GSM8K-TR/tree/5d316a31833d36bbece7f4c44088230883835838) | test | 1,319 | 1,319 | Generate a numerical answer to a multistep arithmetic problem |

The split names for ARC and HellaSwag are those in the local task definitions. We used a single file for each dataset. The `tr-gsm8k-translated` address in the task file redirects to the same GSM8K-TR revision linked above.

We scored all 5,883 records in the specified splits. The numbers of distinct prompts were 1,171 for ARC, 1,545 for HellaSwag, 1,809 for PIQA and 1,319 for GSM8K. For repeated prompts we scored each record using its own options and answer key. According to the [HellaSwag-TR dataset card](https://huggingface.co/datasets/BILGEM-AI/Hellaswag-TR), its passages were drawn from Turkish sources. The full file contains 474 how-to passages and 1,080 question-and-answer passages. The underlying tasks were introduced by [Clark et al.](https://arxiv.org/abs/1803.05457), [Zellers et al.](https://aclanthology.org/P19-1472/), [Bisk et al.](https://arxiv.org/abs/1911.11641) and [Cobbe et al.](https://arxiv.org/abs/2110.14168).

**Multiple choice.** We supplied no demonstrations. For ARC and PIQA, the Turkish question appeared as `Soru: …` followed by `Cevap:` on the next line. For HellaSwag we used the context as provided. We summed the conditional log probabilities of the tokens in each candidate continuation. For our primary metric, `acc_norm`, we divided this sum by the number of characters in the option and selected the highest-scoring option. Raw accuracy (`acc`) used the sums directly. Ties go to the first option.

**GSM8K.** A zero-shot pilot revealed answer-format problems, so we included the first five Turkish questions and worked solutions from the training split in every prompt. None of these examples overlapped with the test questions. For the target item, the model saw only the Turkish question and was asked to give `####` and the numerical result on the final line. We selected the most probable token at each step, up to 384 new tokens. We truncated each response at the first stop sequence. To avoid unnecessary generation, we also checked for those sequences every eight tokens during decoding. In a four-item check per model, SHA-256 hashes and scores matched the standard method for all 12 returned texts.

The primary metric is an exact match between the last number in the response and the integer in `gold_answer`. The strict metric uses the last number marked with `####`. Failed extractions count as incorrect. The scorer preserves signs and normalizes thousands separators and decimal forms with a zero fractional part. Flexible extraction can accept a number from an intermediate step when the final answer is implicit.

### 2.2. Earlier Turkish benchmarks

The earlier comparison used the first 150 records from each of Malhajar’s v0.2 releases of [ARC-TR](https://huggingface.co/datasets/malhajar/arc-tr-v0.2), [HellaSwag-TR](https://huggingface.co/datasets/malhajar/hellaswag_tr-v0.2) and [GSM8K-TR](https://huggingface.co/datasets/malhajar/gsm8k_tr-v0.2). That run also included Qwen3.5-9B-Base. The first two tasks used zero demonstrations. GSM8K used five demonstrations sampled from the test split after excluding the target record. We report the two comparisons separately because the dataset versions, demonstration selection and numerical extraction rules differ.

### 2.3. Document retrieval

We used 178 Turkish documents and 50 queries for retrieval. All 179 SHA-256 hashes covering the documents and the file containing queries and relevance labels matched the manifest frozen on 5 December. There was more than one relevant document for 28 queries. We used each model’s recommended prompts for queries and documents. We ranked all documents by the inner product of unit-normalized vectors.

Recall@5 averages the fraction of relevant documents in the top five for each query. MRR averages the reciprocal rank of the first relevant document. Hit@1 is the proportion of queries with a relevant document at rank one. nDCG@10 assigns greater weight to relevant documents at higher ranks in the top ten and normalizes the score against an ideal ranking.

Before Bilge was released, we reviewed preliminary results from the other models and revised six queries (`q03`, `q04`, `q24`, `q33`, `q37`, `q45`). To assess sensitivity to this decision, we also computed scores from the same rankings for the 44 queries remaining after excluding these six.

### 2.4. Hardware and runtime

We ran all models on the same MacBook Pro (Apple M5, 24 GB of unified memory, macOS 27.3). The base models used 8-bit MLX weights and the translation models used 4-bit weights. We used MLX 0.32.5, mlx-lm 0.32.2 and lm-evaluation-harness 0.4.13. Each model ran in a separate process. The base models used plain text completion. The BİLGEM language benchmarks used seed 42, temperature 0 and a generation batch size of 4. For Gemma 2, we adjusted the dimensions of the batched attention mask to match the grouped query heads.

The quantized Bilge weights used in these runs are available on Hugging Face for [Bilge-9B-base (MLX, 8-bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-9B-base-MLX-8bit) and [Bilge-gemma3-27B-translate (MLX, 4-bit)](https://huggingface.co/BLCNYY/BLCNYY-Bilge-gemma3-27B-translate-MLX-4bit).

For timing, we used the same 30 Turkish prompts for all base models, each preceded by four demonstrations. The prompts covered grammar, idioms, culture, writing, mathematics and logic, among other topics. The translation set contained 15 sentences for [English to Turkish](../prompts/translation_en_tr.jsonl) and 15 different sentences for [Turkish to English](../prompts/translation_tr_en.jsonl). They included idioms, everyday expressions, cultural references and institutional names. We used model-specific translation templates for Bilge and TranslateGemma, and a translation instruction with the chat template for Gemma 3. Both timing tasks allowed up to 400 tokens per response.

Retrieval models ran in batches of eight on the Apple GPU (MPS, FP16) using Sentence Transformers 6.3.0 and PyTorch 2.15.0. We timed document and query encoding separately after a two-document warm-up.

### 2.5. Uncertainty

We computed the unweighted arithmetic mean of the four task percentages. We scored the same records under two rules. The primary analysis used length normalization for multiple choice and flexible extraction for GSM8K. The alternative used raw accuracy and strict matching. To estimate differences between models, we resampled groups of rows sharing a prompt within each task, keeping all three models’ scores paired. We drew 20,000 replicates with replacement (seed 20261212) and recomputed the mean across tasks in each replicate. The reported 95% intervals use the 0.025 and 0.975 quantiles of the differences. These intervals describe sensitivity to the composition of the observed items. They do not capture uncertainty from changes in prompts or model versions. We applied no adjustment for multiple comparisons. We calculated differences and means before rounding.

We checked whether each difference retained its direction under both scoring rules. We also identified comparisons for which both 95% intervals lay entirely on the same side of zero. An interval that includes zero does not establish equivalence.

### 2.6. Blind translation assessment

Four raters (P1–P4) with no specialist expertise in translation each saw the same 30 source sentences and three translations per sentence. P1 is the author of this article. We used the translations recorded during the timing runs. For each rater, we independently randomized the order of sentences and the order of the three responses within each sentence. The pages showed the source sentence and translation direction. Model names and reference translations were hidden. We matched response codes to a private model key and verified sentence identity and direction against the source text on each page and the original generation record.

Raters scored each response for accuracy, target-language fluency and task adherence on a scale from 1 (lowest) to 5 (highest). The form asked whether the translation sounded natural and was grammatically correct in the target language. We omitted “Cannot assess” (`NA`) only for the affected criterion. For each model and criterion, we took the arithmetic mean of valid ratings. For the pooled analysis, we combined valid ratings across all 30 sentences. The overall score is the equally weighted mean of the three criterion means.

We measured agreement for each criterion using [ordinal Krippendorff’s α](https://repository.upenn.edu/items/034a6030-c584-4d14-9d3d-7b7e8d16df20). The unit was one model’s translation of one sentence. In the main analysis, we pooled responses from all three models. The [detailed tables](../results/reference/translation-20261213.md) also report agreement separately for each model. Each of the 45 responses per direction, 90 in total, had at least three valid ratings per criterion. An α of 1 indicates perfect agreement. An α of 0 indicates the agreement expected by chance given the rating distribution. Negative values indicate more disagreement than expected.

For means, paired model differences and α, we resampled 15 source sentences with replacement within each direction for 20,000 replicates (seed 20261213). Each draw retained all three translations of a sentence and all their ratings. Each pooled replicate included 15 sentences from each direction. The 95% intervals use the 0.025 and 0.975 quantiles of the replicates. We made no adjustment for multiple comparisons. We repeated the analysis excluding P1. We also recomputed the overall means after excluding each rater in turn.

## 3. Results

### 3.1. Base models on BİLGEM datasets

**Table 1.** Local accuracy in percent. Counts in column headings give the number of records. Counts in parentheses within cells give the number of correct answers. The first three tasks use `acc_norm` and GSM8K uses flexible extraction. The mean gives equal weight to each task.

| Model | ARC-Challenge-TR (1,172) | HellaSwag-TR (1,554) | PIQA-TR (1,838) | GSM8K-TR (1,319) | Mean |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 45.39 (532) | 66.73 (1,037) | 72.69 (1,336) | 51.93 (685) | 59.19 |
| gemma-2-9b | 44.03 (516) | 66.60 (1,035) | 69.31 (1,274) | 56.25 (742) | 59.05 |
| Qwen3-8B-Base | 44.45 (521) | 59.65 (927) | 64.20 (1,180) | 74.68 (985) | 60.75 |

Under primary scoring, mean accuracy across the three multiple-choice tasks was 61.60% for Bilge, 59.98% for Gemma and 56.10% for Qwen. On GSM8K, Qwen answered 300 more questions correctly than Bilge. This gap of 22.74 percentage points exceeded the sum of Bilge’s margins on the other three tasks. Qwen’s mean was consequently 1.56 percentage points above Bilge’s and 1.70 points above Gemma’s.

**Table 2.** Accuracy of Bilge-9B-base minus the comparator’s accuracy, with paired 95% bootstrap intervals. Values are in percentage points. A positive value means that Bilge had higher observed accuracy.

| Task | Comparator | Primary gap | 95% interval | Alternative gap | 95% interval |
|---|---|---:|---:|---:|---:|
| ARC | Gemma | +1.37 | −1.37 … 4.18 | +3.67 | 0.85 … 6.48 |
| ARC | Qwen | +0.94 | −1.79 … 3.67 | +1.28 | −1.54 … 4.10 |
| HellaSwag | Gemma | +0.13 | −1.86 … 2.12 | −0.64 | −2.71 … 1.42 |
| HellaSwag | Qwen | +7.08 | 4.70 … 9.45 | +7.85 | 5.53 … 10.19 |
| PIQA | Gemma | +3.37 | 1.57 … 5.23 | +2.18 | 0.33 … 4.02 |
| PIQA | Qwen | +8.49 | 6.52 … 10.51 | +7.18 | 5.15 … 9.25 |
| GSM8K | Gemma | −4.32 | −7.28 … −1.29 | −4.25 | −7.28 … −1.21 |
| GSM8K | Qwen | −22.74 | −25.63 … −19.86 | −22.82 | −25.70 … −19.94 |
| Mean | Gemma | +0.14 | −1.08 … 1.37 | +0.24 | −0.99 … 1.48 |
| Mean | Qwen | −1.56 | −2.84 … −0.29 | −1.63 | −2.90 … −0.35 |

Under both scoring rules, Bilge scored higher than Qwen on HellaSwag and PIQA and higher than Gemma on PIQA. For each comparison, the lower bounds of both 95% intervals were above zero. On GSM8K, Bilge scored below both other models and all intervals lay below zero. Gemma also scored higher than Qwen on HellaSwag and PIQA and lower on GSM8K under both rules. The intervals for those three differences also excluded zero.

On ARC, observed accuracy was highest for Bilge, followed by Qwen and Gemma under both rules. All three intervals included zero under primary scoring. Under raw scoring, only the interval for the difference between Bilge and Gemma excluded zero. On HellaSwag, just 2 correct answers separated Bilge and Gemma under primary scoring. The gap changed from +0.13 to −0.64 percentage points with raw scoring. Both intervals included zero.

Qwen had a higher four-task mean than either of the other models under both rules. All four intervals for these differences excluded zero. The mean differences between Bilge and Gemma were +0.14 and +0.24 percentage points. Both intervals included zero. The experiment record reports results for all three model pairs.

**Table 3.** Accuracy in percent under alternative scoring rules. The multiple-choice tasks use raw accuracy and GSM8K uses strict matching.

| Model | ARC-Challenge-TR | HellaSwag-TR | PIQA-TR | GSM8K-TR | Mean |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 43.77 | 59.27 | 71.55 | 51.86 | 56.61 |
| gemma-2-9b | 40.10 | 59.91 | 69.37 | 56.10 | 56.37 |
| Qwen3-8B-Base | 42.49 | 51.42 | 64.36 | 74.68 | 58.24 |

Removing length normalization had the largest effect on HellaSwag for all three models. On GSM8K, switching to strict matching changed the scores of 3 responses for Bilge, 2 for Gemma and 2 for Qwen. For Qwen, one correct response became incorrect and one incorrect response became correct, leaving the total unchanged. The counts of responses containing a number marked with `####` were 1,280, 1,261 and 1,312 for Bilge, Gemma and Qwen, respectively.

### 3.2. From the first 960 items to the full splits

The [initial evaluation](../results/reference/bilgem-20261212-960.md) included the first 256 records of both ARC and PIQA, the first 64 of GSM8K and 384 records from the two HellaSwag sources. Selection depended on file order. We resumed with the same settings. For all three models, the scores on the original 960 items matched the [archived scores](../results/reference/bilgem-20261212-960-scores.csv) under both rules. The initial subset is part of the full evaluation, so the estimates are dependent.

**Table 4.** Full-split primary accuracy minus accuracy on the initial 960 items, in percentage points. A positive value indicates higher accuracy after including the additional items.

| Model | ARC | HellaSwag | PIQA | GSM8K | Mean |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | +3.99 | −4.62 | −7.00 | −10.57 | −4.55 |
| gemma-2-9b | −0.11 | −4.75 | −4.12 | 0.00 | −2.25 |
| Qwen3-8B-Base | +2.66 | −2.33 | +0.92 | +1.24 | +0.62 |

On the initial 960 items, mean accuracy was 63.74% for Bilge, 61.30% for Gemma and 60.12% for Qwen. The 95% intervals for the mean differences included zero for all three pairs. With the full splits, the primary mean difference between Bilge and Qwen changed from +3.61 to −1.56 percentage points. The difference between Bilge and Gemma narrowed from +2.44 to +0.14 percentage points. Bilge’s largest shift was on GSM8K. Accuracy fell from 62.50% on the first 64 questions to 51.93% on all 1,319. The primary difference between Bilge and Gemma on this task changed from +6.25 to −4.32 percentage points.

Bilge had already scored higher than Qwen on HellaSwag and PIQA under both rules in the initial evaluation. On the first 256 PIQA items, the difference between Bilge and Gemma was +6.25 percentage points with length normalization and −0.78 with raw scoring. The corresponding full-split differences were +3.37 and +2.18 percentage points. The reversal across scoring rules in the initial subset disappeared on the full split.

### 3.3. Malhajar v0.2 results

**Table 5.** Accuracy (%) over 150 records per task. The first two task columns use `acc_norm`. The two GSM8K columns apply different scoring rules to the same responses.

| Model | ARC-TR | HellaSwag-TR | GSM8K-TR | GSM8K-TR, strict |
|---|---:|---:|---:|---:|
| Bilge-9B-base | 42.00 | 61.33 | 65.33 | 62.67 |
| gemma-2-9b | 42.67 | 60.00 | 54.67 | 54.00 |
| Qwen3-8B-Base | 43.33 | 47.33 | 74.00 | 73.33 |
| Qwen3.5-9B-Base | 45.33 | 60.00 | 73.33 | 73.33 |

Bilge and Gemma differed by one correct answer on ARC (63 and 64) and two on HellaSwag (92 and 90). With flexible extraction on GSM8K, Bilge answered 98 items correctly, Gemma 82 and Qwen3-8B-Base 111. These samples provide limited evidence for an overall ranking.

### 3.4. Turkish document retrieval

**Table 6.** Results for all queries and for the subset excluding the six previously revised queries. Higher values indicate better retrieval.

| Queries | Model | Recall@5 | MRR | Hit@1 | nDCG@10 |
|---:|---|---:|---:|---:|---:|
| 50 | Bilge-embedding-1B | 0.9700 | 0.9740 | 0.9600 | 0.9472 |
| 50 | multilingual-e5-large | 0.9667 | 0.9267 | 0.8600 | 0.9260 |
| 50 | jina-embeddings-v3 | 0.9467 | 0.9100 | 0.8200 | 0.9122 |
| 50 | F2LLM-v2-4B | 0.9700 | 0.8923 | 0.8200 | 0.9020 |
| 44 | Bilge-embedding-1B | 0.9659 | 0.9705 | 0.9545 | 0.9430 |
| 44 | multilingual-e5-large | 0.9773 | 0.9280 | 0.8636 | 0.9315 |
| 44 | jina-embeddings-v3 | 0.9545 | 0.9318 | 0.8636 | 0.9296 |
| 44 | F2LLM-v2-4B | 0.9659 | 0.9117 | 0.8636 | 0.9109 |

Bilge ranked a relevant document first for 48 of 50 queries and 42 of the remaining 44. The corresponding counts for multilingual-e5-large were 43 and 38. Both models ranked a relevant document first for 43 queries. Only Bilge did so for five queries. For the remaining two queries, both models returned an irrelevant top result.

Differences in top-five coverage were smaller. Bilge and F2LLM had identical Recall@5 on the full set. Bilge, F2LLM and multilingual-e5-large each retrieved all relevant documents in the top five for 47 of 50 queries. After excluding six queries, multilingual-e5-large scored 0.9773 and both Bilge and F2LLM scored 0.9659. The choice of metric depends on whether a system displays a single document or uses the top five.

### 3.5. Local speed and memory

**Table 7.** Arithmetic means of time to first token and per-response generation speed across 30 prompts per model. Peak memory is the maximum recorded by MLX. Time to first token excludes model loading.

| Task | Model | First token (s) | Tokens/s | Peak (GB) | At limit |
|---|---|---:|---:|---:|---:|
| Generation | Bilge-9B-base | 0.416 | 14.17 | 9.86 | 3/30 |
| Generation | gemma-2-9b | 0.813 | 10.78 | 10.43 | 2/30 |
| Generation | Qwen3-8B-Base | 0.640 | 13.19 | 9.06 | 1/30 |
| Generation | Qwen3.5-9B-Base | 0.602 | 13.07 | 10.12 | 0/30 |
| Translation | Bilge-gemma3-27b-translate | 0.521 | 8.08 | 15.40 | 0/30 |
| Translation | translategemma-27b-it | 0.794 | 7.12 | 15.48 | 0/30 |
| Translation | gemma-3-27b-it | 0.750 | 7.08 | 16.21 | 0/30 |

Six of the 120 base-model responses reached the length limit. All 90 translations ended before the limit. Bilge’s translation speed averaged 8.53 tokens/s from English to Turkish and 7.62 tokens/s from Turkish to English. Neither group had empty outputs or execution errors. Token counts, text length and templates vary across models. Tokens per second alone cannot establish how quickly models process an equivalent amount of text.

**Table 8.** Vector dimensions and encoding speed for document retrieval. Time per query equals total batch encoding time for 50 queries divided by 50.

| Model | Dimensions | Docs/s | ms/query |
|---|---:|---:|---:|
| Bilge-embedding-1B | 2,048 | 81.9 | 10.2 |
| multilingual-e5-large | 1,024 | 182.4 | 3.2 |
| jina-embeddings-v3 | 1,024 | 27.4 | 31.8 |
| F2LLM-v2-4B | 2,560 | 11.7 | 51.7 |

Bilge-embedding-1B encoded 81.9 documents per second and multilingual-e5-large encoded 182.4. Bilge’s document vectors had twice as many dimensions as those produced by multilingual-e5-large. These measurements help assess first-rank accuracy alongside memory and runtime requirements.

### 3.6. Blind translation ratings

Each of the four raters submitted a record for each of the 90 responses. Of the 1,080 rating fields in 360 records, 1,074 contained numerical scores. All six `NA` entries were for Turkish to English. One rater selected “Cannot assess” for fluency across all three models on one sentence and for all three criteria for TranslateGemma on another. This left 540 valid ratings for English to Turkish and 534 for Turkish to English. Of the valid ratings, 956 (89.0%) were 4 or 5.

**Table 9.** Mean ratings on the 1–5 scale for all four raters, with 95% bootstrap intervals in brackets. EN→TR denotes English to Turkish and TR→EN Turkish to English. In this section, Bilge, Gemma 3 and TranslateGemma refer only to the 27B models used for translation in Table 7.

| Direction | Model | Accuracy | Fluency | Task adherence | Overall |
|---|---|---:|---:|---:|---:|
| EN→TR | Bilge | 4.53 [4.33 … 4.72] | 4.47 [4.27 … 4.65] | 4.48 [4.33 … 4.63] | 4.49 [4.34 … 4.63] |
| EN→TR | Gemma 3 | 4.60 [4.38 … 4.77] | 4.28 [4.05 … 4.50] | 4.55 [4.30 … 4.75] | 4.48 [4.27 … 4.65] |
| EN→TR | TranslateGemma | 4.48 [4.25 … 4.70] | 4.38 [4.08 … 4.62] | 4.48 [4.22 … 4.73] | 4.45 [4.22 … 4.64] |
| TR→EN | Bilge | 4.30 [4.03 … 4.55] | 4.56 [4.33 … 4.78] | 4.40 [4.20 … 4.58] | 4.42 [4.24 … 4.61] |
| TR→EN | Gemma 3 | 4.60 [4.43 … 4.75] | 4.44 [4.18 … 4.68] | 4.72 [4.53 … 4.85] | 4.59 [4.42 … 4.73] |
| TR→EN | TranslateGemma | 4.31 [4.07 … 4.52] | 4.22 [3.93 … 4.50] | 4.29 [4.04 … 4.53] | 4.27 [4.06 … 4.47] |
| Both | Bilge | 4.42 [4.25 … 4.58] | 4.51 [4.36 … 4.66] | 4.44 [4.32 … 4.56] | 4.46 [4.34 … 4.57] |
| Both | Gemma 3 | 4.60 [4.48 … 4.71] | 4.36 [4.19 … 4.52] | 4.63 [4.48 … 4.76] | 4.53 [4.40 … 4.65] |
| Both | TranslateGemma | 4.39 [4.23 … 4.55] | 4.31 [4.10 … 4.49] | 4.39 [4.21 … 4.57] | 4.36 [4.21 … 4.51] |

**English to Turkish.** The highest and lowest overall means differed by 0.044 points. Bilge’s mean accuracy and task adherence ratings were slightly below Gemma 3’s, while its mean fluency rating was higher than those of both comparators. For each of the three model pairs, the intervals for the overall difference and all individual criterion differences included zero.

**Turkish to English.** Bilge trailed Gemma 3 by 0.300 points on accuracy (95% interval −0.667 … 0.083). The task adherence difference was −0.317 points (−0.567 … −0.050). Bilge and TranslateGemma had similar mean accuracy ratings (difference −0.005, interval −0.373 … 0.344). Bilge had a higher mean fluency rating than either comparator. Both intervals for fluency differences included zero. In this direction, the overall difference between Gemma 3 and TranslateGemma was +0.313 points (0.028 … 0.570).

**Table 10.** Overall score of the first model minus that of the second, with paired 95% intervals. The P2–P4 column excludes the author’s ratings. We calculated differences before rounding.

| Direction | Difference | P1–P4 | P2–P4 |
|---|---|---:|---:|
| EN→TR | Bilge − Gemma 3 | +0.017 [−0.189 … 0.244] | +0.059 [−0.133 … 0.281] |
| EN→TR | Bilge − TranslateGemma | +0.044 [−0.200 … 0.283] | +0.104 [−0.170 … 0.370] |
| EN→TR | Gemma 3 − TranslateGemma | +0.028 [−0.300 … 0.328] | +0.044 [−0.296 … 0.370] |
| TR→EN | Bilge − Gemma 3 | −0.166 [−0.452 … 0.141] | −0.200 [−0.452 … 0.059] |
| TR→EN | Bilge − TranslateGemma | +0.147 [−0.169 … 0.485] | +0.207 [−0.148 … 0.578] |
| TR→EN | Gemma 3 − TranslateGemma | +0.313 [0.028 … 0.570] | +0.407 [0.170 … 0.644] |
| Both | Bilge − Gemma 3 | −0.075 [−0.253 … 0.112] | −0.070 [−0.233 … 0.100] |
| Both | Bilge − TranslateGemma | +0.095 [−0.107 … 0.299] | +0.156 [−0.070 … 0.378] |
| Both | Gemma 3 − TranslateGemma | +0.169 [−0.047 … 0.365] | +0.226 [0.019 … 0.426] |

**Sensitivity to the author’s ratings.** Excluding P1 left 810 valid ratings. The order of the overall means stayed the same in each direction and in the pooled analysis. Pooled means were 4.46 for Bilge, 4.53 for Gemma 3 and 4.31 for TranslateGemma. The intervals for Bilge’s overall differences from both comparators still included zero. The model with the highest pooled mean changed in one of the four analyses that excluded each rater in turn.

Excluding the author changed the sign or interval of some criterion differences. For Turkish to English, the difference in task adherence between Bilge and Gemma 3 remained negative without P1 (−0.333 points, 95% interval −0.644 … −0.044). For English to Turkish, the same difference changed from −0.067 to +0.044. Both intervals in this direction included zero. Across both directions, the task adherence difference was −0.192 (−0.350 … −0.025) with all four raters and −0.144 (−0.322 … 0.033) with the three other raters.

**Table 11.** Ordinal Krippendorff’s α and 95% bootstrap intervals. Each row measures agreement among raters scoring the same responses.

| Raters | Direction | Accuracy | Fluency | Task adherence |
|---|---|---:|---:|---:|
| P1–P4 | EN→TR | 0.057 [−0.064 … 0.178] | 0.085 [−0.024 … 0.169] | 0.046 [−0.065 … 0.138] |
| P1–P4 | TR→EN | 0.010 [−0.093 … 0.126] | 0.178 [0.009 … 0.340] | 0.008 [−0.112 … 0.149] |
| P1–P4 | Both | 0.032 [−0.047 … 0.115] | 0.130 [0.032 … 0.223] | 0.024 [−0.057 … 0.109] |
| P2–P4 | EN→TR | −0.052 [−0.183 … 0.081] | 0.006 [−0.133 … 0.139] | −0.080 [−0.177 … 0.005] |
| P2–P4 | TR→EN | −0.132 [−0.256 … 0.011] | 0.079 [−0.109 … 0.262] | −0.064 [−0.182 … 0.075] |
| P2–P4 | Both | −0.098 [−0.190 … −0.001] | 0.040 [−0.078 … 0.153] | −0.075 [−0.151 … 0.006] |

Ratings clustered near the top of the scale, yet agreement on individual responses was low. Across both directions, α was close to zero for accuracy and task adherence. Fluency had the highest pooled agreement (α = 0.130). All three coefficients decreased after excluding the author.

**Ratings of identical texts.** In a post hoc check, we found four sentences for which two models produced identical translations. For each pair of identical texts, we compared each rater’s scores on each criterion. Scores differed in 16 of the 48 comparisons. This check concerns within-rater consistency. We retained each model’s response and its original ratings in the main analysis.

## 4. Relation to TÜBİTAK’s reported results

**Table 12.** Percentages from [TÜBİTAK’s benchmark table](https://bilge.gov.tr/acik-modellerimiz/) and the [9B model card](https://huggingface.co/BILGEM-AI/Bilge-9B-base#benchmark-results). We show only the three base models evaluated here.

| Model | ARC-Challenge-TR | HellaSwag-TR | PIQA-TR | GSM8K-TR | Mean |
|---|---:|---:|---:|---:|---:|
| Bilge-9B-base | 54.35 | 58.40 | 72.91 | 51.48 | 59.29 |
| gemma-2-9b | 57.00 | 58.04 | 69.59 | 51.02 | 58.91 |
| Qwen3-8B-Base | 52.90 | 50.51 | 64.04 | 66.34 | 58.45 |

Among the three models we tested, the order by four-task mean was **Bilge, Gemma, Qwen** in TÜBİTAK’s table (59.29%, 58.91%, 58.45%) and **Qwen, Bilge, Gemma** under our primary scoring rule (60.75%, 59.19%, 59.05%). One of the largest contributions to the change in order came from Qwen’s GSM8K-TR result. Qwen scored 66.34% in Table 12 and 74.68% in Table 1. With equal weight for each task, this difference of 8.34 percentage points contributes about 2.1 percentage points to the difference in Qwen’s mean.

We compared the models on the same datasets released by BİLGEM using our own protocol. **Without TÜBİTAK’s full evaluation settings, we cannot compare the two sets of scores directly or establish why they differ.** For Bilge, ARC accuracy was 45.39% locally and 54.35% in the published table. The corresponding HellaSwag values were 66.73% and 58.40%. The similar four-task means (59.19% and 59.29%) conceal these task-level differences in opposite directions.

The exact prompts, number and selection of demonstrations, option scoring, numerical extraction and weight precision used for the institutional table are unknown. In particular, we could not establish which dataset revision underlies the GSM8K entry. With one equally weighted binary score for each of the 1,554 HellaSwag-TR items, 58.40% cannot be obtained by rounding to two decimal places. The closest possible value is 58.43% with 908 correct answers. This observation cannot identify which method the institution used.

The [translation model card](https://huggingface.co/BILGEM-AI/Bilge-gemma3-27b-translate#benchmark-results) reports a WMT18 COMET-DA score of 0.901840 and an M-ETA result of 43.93% (604/1,375) for English to Turkish. We did not compute these metrics on the local translation set. The blind assessment used different sentences and a 1–5 scale, which precludes a direct comparison with either score. The score of 70.44 in the [embedding model card](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B#evaluation) is an average over 47 TR-TEB datasets. Our retrieval experiment measures ranking on a single document collection.

## 5. Limitations

The BİLGEM comparison covers the selected splits of the four benchmarks in full. Generalization to other Turkish tasks or different prompts remains uncertain. Three HellaSwag records and one PIQA record contained duplicate option text. We retained these records. Changes in meaning during translation can reduce the ability of a question to distinguish between models. We used only 30 prompts to measure generation speed. A single researcher prepared the document collection and labels. Timing measurements were made on different dates in a single pass on one device. System load, quantization, prompt format and tokenization may affect the results.

The translation assessment involved 15 distinct sentences per direction and four non-expert raters. The two directions used different texts, so we cannot separate the effect of direction from that of content. The rating form gave no detailed criteria for accuracy or task adherence. Averaging ordinal ratings assumes equal spacing between adjacent scores. The concentration of high ratings and the low agreement limit the interpretation of small differences. The intervals describe sensitivity to sentence selection with the panel held fixed. They do not capture uncertainty about how another panel would rate the translations. Excluding the author’s ratings cannot remove potential bias in the study design. Given the number of comparisons, we treat individual findings as exploratory.

## 6. Conclusion

Bilge-9B-base’s higher accuracy relative to Qwen on HellaSwag and PIQA persisted under both scoring rules. Bilge trailed both competitors on GSM8K. With equal weight across tasks, the GSM8K gap gave Qwen the higher mean. Bilge and Gemma 2 had similar means. These measurements do not establish an overall ranking of Turkish language proficiency. For document retrieval, Bilge had the highest observed first-rank hit rate on both query sets. Top-five coverage was closer across models.

In translation, Bilge’s clearest shortfall relative to Gemma 3 was lower task adherence for Turkish to English. This difference persisted after excluding the author. Given the uncertainty in Bilge’s overall score differences and the low agreement, the ratings do not support a reliable ranking of translation quality in either direction.

## 7. Experimental records

[Per-item scores](../results/reference/bilgem-20261212-scores.csv), [aggregate results](../results/reference/bilgem-20261212-summary.json) and [record ranges](../results/reference/bilgem-20261212-selection.json) refer to the same evaluation. In the CSV, `index` is the zero-based record number in the source file. `prompt_group` is the first index among records sharing the same prompt within a task. For each model, `primary` and `alternative` use 1 for correct and 0 for incorrect. The file contains no questions, choices, answer keys or model outputs.

The [experiment record](../results/reference/bilgem-20261212.md) specifies versions and commands. The [task definitions](../eval_tasks/), [runner](../scripts/run_bilgem.py) and [score verification code](../scripts/bilgem_scores.py) are in the same repository. [Measurements from 5 and 11 December](../results/reference/bilge-20261205-11-metrics.json) cover earlier language tests, generation and translation timing, and retrieval results. The [freeze manifest](../embedding/FROZEN.sha256) covers only documents, queries and relevance labels. This study was not preregistered.

The [11 December responses](../results/reference/20261211-142509-release-9b1o9tiz/README.md) include the 30 Bilge translations in the blind review and 30 Bilge-9B-base responses from the separate timing experiment. The raters assessed only the translations. To match the translations to the ratings below, use `prompt_id` and `model` in the [11 December Bilge records](../results/reference/20261211-142509-release-9b1o9tiz/generation.jsonl) and the [5 December records for Gemma 3 and TranslateGemma](../results/reference/20261205-163452-release-d4ijujvm/generation.jsonl). The raters did not see the reference translations stored in `expected`.

The [translation ratings](../results/reference/translation-20261213-scores.csv), [detailed tables](../results/reference/translation-20261213.md) and [numerical summary](../results/reference/translation-20261213-summary.json) cover both directions and the analysis excluding the author. The [verification script](../scripts/translation_scores.py) recomputes the results from the ratings. The shared file uses codes P1–P4. Personal files, response codes and the model key remain private.

[Built with Bilge — https://bilge.gov.tr/license](https://bilge.gov.tr/license)
