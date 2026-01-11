
# How I’d build a Spam Classification model (approach + reasoning)

## 1) Goal & constraints

* Binary classification: spam vs. not-spam (can extend to multi-label: phishing, promo, scam, etc.)
* Constraints to consider: latency (real-time vs. batch), privacy, throughput, ability to update models quickly, adversarial senders.

## 2) Data collection & labels

* Sources: historical emails/messages with user labels (spam/ham), spamtrap addresses, feedback loops (user “report spam”), email gateway logs.
* Clean labels: deduplicate, remove noise, track label source and confidence (user reports vs. manual review).
* Maintain timestamps to detect concept drift.

## 3) Feature engineering (hybrid: metadata + content + behavioral)

Important to combine text features with header/metadata and behavioral signals.

### Content/text features

* Token features: word n-grams (unigrams, bigrams), char n-grams (helps with obfuscation).
* TF-IDF or hashed TF features.
* Pretrained embeddings: BERT/DistilBERT/fastText sentence embeddings (fine-tune if possible).
* Presence/ratio of suspicious tokens (“free”, “urgent”, “click”, money symbols).
* URL features: number of URLs, suspicious domains, URL length, presence of IP address, domain age if available.
* HTML features: HTML/plain ratio, suspicious tags, hidden text, inline scripts.
* Attachment features: presence, file types, mime types, size.

### Header/metadata features

* From / Reply-To / Return-Path domain reputation, SPF/DKIM/DMARC pass/fail.
* Sender IP geolocation, ASN.
* Sender history: counts of messages from same sender, fraction previously marked as spam.
* Time-of-day, day-of-week.

### Behavioral & user features

* User engagement with sender (previous opens, replies).
* Recipient lists (mass-mail indicators): #recipients, presence of BCC.
* Rate features: messages per minute/hour from same sender.

### Derived & cross features

* Cross-features: sender × domain reputation, user × sender interaction features.
* Sequence features: repeated words or obfuscation patterns.

## 4) Model choices & architecture

* Baseline: logistic regression or linear SVM on TF-IDF (fast, interpretable).
* Stronger: Gradient Boosted Trees (XGBoost/LightGBM/CatBoost) on engineered features.
* Content-heavy: fine-tuned transformer (DistilBERT/RoBERTa) for text body + shallow network for metadata; combine via concatenation or two-tower architecture.
* Ensemble (common): a fast lightweight model in front (low latency filter) + heavier model for borderline cases.
* Consider adversarial training and periodic retraining to handle evasive tactics.

## 5) Training & validation

* Use time-aware split (train on older data, validate on newer) to detect drift.
* Stratified sampling so minority class represented; preserve realistic class imbalance in validation.
* Metrics: precision @ fixed recall (often want high precision at some recall), PR-AUC, ROC-AUC, F1, false positive rate (FPR) is critical because false spam = bad UX.
* Calibrate probabilities (Platt scaling / isotonic) for downstream thresholds.

## 6) Deployment & productionization

* Latency: export lightweight model (e.g., quantized tree model or distilled transformer) or use a fast two-stage pipeline.
* Monitoring: track spam/ham rates, false positives, model drift, per-sender changes.
* Feedback loop: incorporate user reports and adjust model frequently (online or scheduled updates).
* Safety/Explainability: keep decision signals for manual review and abuse handling.

## 7) Anti-abuse hardening

* Rate limits, blocking suspicious IPs, anomaly detection for sudden sender behavior changes.
* Canary / shadow testing for new models before full rollout.
* Use adversarial examples and fuzzed training data to make model robust.

---

# What features I’d use in a CTR system

Info: CTR prediction is often used in auction/ranking for ads, recommendations, or search results. Good CTR models combine user, item, and context signals plus learned embeddings.

## Core categories & examples

### User features

* User id embedding (or hashed id).
* Demographics (age, gender) when available and allowed.
* Long-term preferences: topic/category affinity, historical CTR per category.
* Short-term session features: clicks in current session, recent queries.
* Recency: time since last interaction with the item or category.

### Item features

* Item id embedding.
* Item category / taxonomy, price, popularity (global CTR), age (time since publish).
* Creative features (for ads): image embedding, headline embedding, length, sentiment.
* Publisher / domain features.

### Context features

* Position in page (position bias).
* Device type (mobile/desktop), OS, app version.
* Time of day, day of week, locale/language.
* Page context (search query, surrounding text).
* Traffic source (organic, paid, notification).

### Interaction / cross features

* User × item historical counts (has user clicked item before?).
* User × category recency counters.
* Query × item relevance (text similarity).
* Position × item interaction (to model position bias).

### Sequential & temporal features

* Session sequences (RNN/Transformer inputs): last N items clicked, timestamps.
* Time decay features (weights recent actions more).

### Derived / learned features

* Collaborative embeddings from matrix factorization or two-tower models.
* Graph features (user-item graph centrality, co-click networks).
* Propensity scores or inverse propensity weights (for debiasing).

## Modeling & bias handling suggestions

* Two-tower (user tower + item tower) for scalable retrieval + shallow CTR head for ranking.
* Deep & Cross / DeepFM / xDeepFM / DIN for capturing cross interactions.
* Use position bias correction: train with IPS (inverse propensity scoring) or use unbiased learning-to-rank techniques.
* Multi-task training (predict clicks + conversions + dwell time) to improve signal.

## Practical notes

* Always include a “global CTR” baseline feature (smoothed) — it’s often highly predictive.
* Use hashed categorical embeddings for high-cardinality features.
* Feature freshness is crucial — update counters frequently, store streaming aggregates.
* Monitor calibration: raw model scores are used in auctions; miscalibration causes revenue loss.

---

# How to handle class imbalance

## Problem statement

Class imbalance = minority positive class is rare (spam, fraud, click = sometimes rare in a slice). Naively optimizing accuracy often fails.

## Evaluation first

* Use metrics robust to imbalance: PR-AUC, precision@k, recall@k, F1, and business KPIs (e.g., revenue, false positive cost).
* Track confusion-matrix-style costs (FP vs FN cost asymmetry).

## Data-level approaches

1. **Undersampling majority**

   * Pros: faster, reduces class skew.
   * Cons: may lose useful majority-class information; not good if data scarce.

2. **Oversampling minority** (random replicate)

   * Pros: preserves all data.
   * Cons: risk of overfitting.

3. **SMOTE / synthetic sampling**

   * Create synthetic minority examples (interpolation). Works best for numeric features; for text use augmentation instead (back-translation, synonym replacement).
   * Watch out for creating unrealistic examples.

4. **Augmentation for text/images**

   * Back-translation, synonym swap, paraphrasing, small perturbations for embeddings.

5. **Stratified mini-batches**

   * In deep learning, sample batches to always contain some positives (helps gradient signal).

## Training / sampling strategies

* **Hybrid sampling**: undersample majority to a degree but keep stratified validation with original distribution.
* **Progressive sampling**: start with balanced batches for warmup, then train with realistic distribution.
* **Hard negative mining**: periodically mine hard negatives and upweight them.

## Post-processing & thresholding

* Calibrate probabilities and choose threshold based on business metric (maximize utility, not accuracy).
* Use different thresholds by cohort (e.g., stricter threshold for high-cost actions).

## Monitoring & robustness

* Monitor per-class precision/recall over time.
* Watch for drift: class ratio changes can degrade model.
* Evaluate with realistic offline distribution — match production distribution when measuring expected performance.
