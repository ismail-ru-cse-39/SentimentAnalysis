# MSc in Applied AI — Joint Project Execution Plan
**Modules:** Practical Machine Learning (40% of module grade) & AI at the Edge (30% of module grade)  
**Theme:** Multimodal Plant Health Monitoring & Environmental Context System  
**Team Structure:** Team of 2 (Equal contribution documented across every Edge AI requirement)

---

## 1. Strategic Overview & Deadlines

Because the **AI at the Edge** deadline has been extended by two weeks, our execution is split into two focused phases that reuse the same core plant-health computer vision pipeline while keeping all reports, evaluations, and code submissions strictly aligned with each module's rubric.

| Milestone | Module | Deadline | Core Deliverable Focus |
| :--- | :--- | :--- | :--- |
| **Phase 1 Submission** | **Practical Machine Learning** | **Tue, Dec 1, 2026 (23:59)** | Sentiment Analysis (lecturer `.en` corpus) + 4-Class Plant Vision (Custom CNN vs. Pre-trained ResNet18 on public + Pi Camera Module 3 images) + $\le 4$-page IEEE PDF + ZIP + $\le 5$-min video |
| **Phase 2 Submission** | **AI at the Edge** | **Wed, Dec 16, 2026 (23:59)** (+ Live Demo) | Dual-Raspberry Pi system, Sense HAT + DHT11 + soil/light sensors, offline TFLite quantized inference, TLS MQTT with QoS & outage buffering, Flask dashboard + Sense HAT overrides, 2,700–3,300-word journal report (incl. 500–700-word LESI), GitHub (`StartkaCZ`), $\le 2$-min captioned video |

---

## 2. What We Are Building (System Design)

### A. Practical Machine Learning Pipelines (Due Dec 1)
1. **Sentiment Analysis Pipeline (25% of PML Grade):**
   * **Dataset:** Lecturer-provided `.en` plain-text sentiment files (`trainPos.en`, `trainNeg.en`, `ttestPos.en`, `ttestNeg.en`), parsed line-by-line with labels inferred from filenames and strict train/validation/test separation.
   * **Text Representations Compared:**
     1. **Bag-of-Words (BoW):** `CountVectorizer` (unigrams vs. unigrams + bigrams).
     2. **Term Frequency (TF) & Inverse Document Frequency (IDF) / TF-IDF:** Separate ablation comparing L1-normalized TF-only (`use_idf=False`) against L2-normalized TF-IDF (`use_idf=True`), plus inspection of lowest- and highest-weighted IDF terms.
     3. **Dense Vectors / Embeddings:** Pre-trained `GloVe-6B-100d` mean document pooling (with Out-of-Vocabulary rate tracking) and a learned 128-dimensional PyTorch `EmbeddingBag` neural classifier.
2. **Plant Health Image Classification Pipeline (25% of PML Grade):**
   * **Target Classes (4):** `Healthy`, `Yellowing`, `Wilting`, `Damaged`.
   * **Public Training & Benchmark Data:** Balanced 4-class dataset (~600–700 images per class) combining **PlantVillage** (`Healthy`, `Yellowing` chlorosis classes, `Damaged` bacterial/blight/spot classes) and **Soybean Leaf Wilt** (Levels 2–4 for `Wilting`), split 70/15/15 into Train/Val/Test *before* applying training-only data augmentation. *(Pre-augmented datasets such as EarlyNSD are excluded from splitting to prevent data leakage.)*
   * **Local Sensor-Collected Test Data:** 40–60 leaf photographs (10–15 per class) captured locally on **Raspberry Pi Camera Module 3** using potted herbs/houseplants under varied indoor lighting and angles to evaluate real-world domain shift.
   * **Model Architectures Compared (30% Methodology Weight):**
     1. **Custom CNN from Scratch:** 4-block `Conv2d -> BatchNorm2d -> ReLU -> MaxPool2d` backbone ($32 \rightarrow 64 \rightarrow 128 \rightarrow 256$ channels) followed by `AdaptiveAvgPool2d`, `Dropout(0.4)`, and a two-layer dense classifier.
     2. **Pre-trained Vision Backbone:** Fine-tuned **ResNet18** (`ImageNet1K` weights) with a custom dropout classification head trained under identical splits and evaluation metrics.

### B. AI at the Edge Architecture (Due Dec 16)
* **Pi 1 — Plant Sensing & Offline Edge Inference Node:**
  * **Hardware:** Raspberry Pi + Sense HAT + Camera Module 3 + Soil Moisture Sensor + DHT11 + Photoresistor (wired via MCP3008/ADS1115 ADC if available, or digital comparator `DO` threshold pins if analog-to-digital conversion is unavailable).
  * **Functions:** Captures timestamped, quality-flagged environmental readings (comparing redundant temperature/humidity between the Sense HAT and DHT11 while flagging DHT11 read timeouts); runs **offline TFLite inference** with internet access disabled; publishes JSON telemetry/inference packets over **TLS-encrypted MQTT (QoS 1)**; buffers messages locally to SQLite/JSON disk storage if the broker or Wi-Fi drops and replays automatically upon reconnection.
* **Pi 2 — Secure Broker, Context Fusion & Control Node:**
  * **Hardware:** Raspberry Pi + Sense HAT (8$\times$8 LED matrix + 5-way joystick).
  * **Functions:** Runs Mosquitto MQTT broker secured with **TLS certificates** and username/password Access Control Lists (ACLs); validates message freshness (flagging stale sensor states); fuses visual classification with soil/light context (e.g., `Wilting` + dry soil $\rightarrow$ *Watering Alert*; `Damaged` + normal moisture $\rightarrow$ *Pest/Trauma Alert*); drives Sense HAT LED visual alerts; supports manual overrides via Sense HAT joystick and keyboard; serves a live **Flask web dashboard** with event logs.
* **Edge Model Progression (25% of AITE Grade):**
  * Offline comparison on Pi 1 across three tiers: (1) HSV color-ratio + soil threshold heuristic baseline, (2) trained FP32 CNN/ResNet18 model, and (3) **INT8 post-training quantized TFLite** model.

---

## 3. Phase 1 Action Plan: Practical Machine Learning Sprint (Nov 29 – Dec 1)

### Tonight — Sunday, Nov 29 (22:30 – 00:30)
* **Teammate A (NLP Lead):**
  * Upload all lecturer `.en` files into `PML_01_Sentiment_Analysis.ipynb` and run Cells 1–4.
  * Download `outputs_nlp.zip` containing `sentiment_metrics.csv`, `idf_weights.csv`, `sentiment_confusion_matrices.png`, and `sentiment_error_cases.csv`.
* **Teammate B (Vision Lead):**
  * Open `PML_02_Plant_Vision_CNN_vs_ResNet.ipynb` on a Colab **T4 GPU** runtime and execute Cells 1–3 to download Soybean Leaf Wilt + PlantVillage, generate the 70/15/15 splits, and train both `CustomCNN` and `ResNet18`.
  * Download `outputs_vision.zip` and back up `CustomCNN_best.pth` and `ResNet18_best.pth` to Google Drive.
* **Both:** Write **Working-Session Record #1** (~150–250 words per student) to keep a continuous log for Phase 2.

### Monday, Nov 30 (Full-Day Execution)
* **Morning / Early Afternoon — Raspberry Pi Camera Data Collection:**
  * Prepare potted herbs/plants representing the 4 classes: `Healthy` (baseline watered), `Wilting` (unwatered pot left in warm spot), `Yellowing` (chlorotic/yellowed leaves), and `Damaged` (mechanically punctured/torn leaves).
  * Capture 10–15 images per class (40–60 total) using **Raspberry Pi Camera Module 3** across varied angles and lighting.
  * Upload `pi_camera_test/{Healthy,Yellowing,Wilting,Damaged}` to Colab and run **Cell 4** of `PML_02_Plant_Vision_CNN_vs_ResNet.ipynb` to record real-sensor test accuracy, macro-F1, and misclassified filenames.
* **Afternoon — Draft IEEE Conference Report (Sections I–IV):**
  * Set up the **IEEE double-column template** (Overleaf LaTeX or Word).
  * **Teammate A:** Write **Section I (Introduction & Motivation)**, **Section II (Experimental Setups — NLP dataset table & hyperparameters)**, and the **Sentiment Analysis** halves of **Section III (Methodology)** and **Section IV (Results & Discussions)**.
  * **Teammate B:** Write the **Vision** halves of **Section II (Public + Pi Camera dataset statistics)**, **Section III (Custom CNN layer table vs. ResNet18 transfer learning)**, and **Section IV (Public Test vs. Pi Sensor Test tables & confusion matrices)**.
* **Evening — Error Analysis & Conclusions (Sections V–VI):**
  * Jointly write **Section V (Error Analysis & Key Findings)** examining concrete misclassified `.en` reviews (negation, rare vocabulary, domain phrasing) and Pi Camera failure cases (specular lighting glare causing false `Yellowing`, leaf-curl overlap between `Wilting` and `Damaged`).
  * Write **Section VI (Conclusions)** and format all **IEEE References** (placed on Page 5, excluded from the 4-page cap).
  * Log **Working-Session Record #2** (~150–250 words each).

### Tuesday, Dec 1 (Final Polish & Submission — Due 23:59)
* **Morning / Afternoon (10:00 – 16:00):**
  * Tighten layout so main text + figures + tables fit strictly within **$\le 4$ pages (excluding references)**.
  * Verify all numbers match the exported `.csv` files and check IEEE citation syntax (`[1]`, `[2]`, ...).
* **Evening (17:00 – 21:00 Target Submission):**
  * **Record PML Demo Video ($\le 5$ minutes):** Both teammates present clearly—covering problem framing, Sentiment Analysis representation comparison, Custom CNN vs. ResNet18 architecture, live/recorded inference on Pi Camera Module 3 images, and key failure cases.
  * **Package Source Code & Data ZIP:** Organize clean notebooks/scripts (`sentiment/`, `vision/`), `requirements.txt`, `README.md`, public split manifests, and the 40–60 Pi Camera test images.
  * **Submit on Blackboard before 23:59:** Upload (1) PDF Report, (2) Code/Data ZIP, and (3) $\le 5$-min Video. Log **Working-Session Record #3**.

---

## 4. Phase 2 Action Plan: AI at the Edge Sprint (Dec 2 – Dec 16)

### Week 1: Dec 2 – Dec 8 (Hardware, Offline Quantization & Secure MQTT)
* **Dec 2–3 (Repo & Hardware Wiring):**
  * Initialize private GitHub repository, add `StartkaCZ` as collaborator, and organize `pi1_edge/`, `pi2_hub/`, `models/`, `benchmarks/`, and `docs/`.
  * Wire DHT11, soil moisture sensor, and photoresistor to Pi 1 alongside Sense HAT and Camera Module 3; implement timestamped JSON logging with quality flags (`OK`, `TIMEOUT`, `OUT_OF_RANGE`) and Sense HAT vs. DHT11 temperature/humidity cross-checks.
* **Dec 4–6 (Offline Model Optimization):**
  * Export the trained `ResNet18` (or lightweight `MobileNetV2` / `CustomCNN` if latency requires) to **ONNX / TFLite (FP32 and INT8 quantized)**.
  * Implement the HSV color-threshold baseline heuristic and benchmark all three tiers offline on Pi 1 (with Wi-Fi/internet disabled) for accuracy, inference latency ($\text{ms}$), and peak RAM ($\text{MB}$).
* **Dec 7–8 (Secure MQTT & Outage Buffering):**
  * Generate local CA, server, and client TLS certificates; configure Mosquitto on Pi 2 with TLS encryption and username/password ACLs.
  * Implement QoS 1 publishing on Pi 1 backed by a local SQLite/JSON queue that buffers readings during broker/network outages and flushes automatically upon reconnection.

### Week 2: Dec 9 – Dec 16 (Context Fusion, Dashboard, Benchmarks & Journal Report)
* **Dec 9–10 (Context Awareness, Overrides & Flask Dashboard):**
  * Build the Pi 2 state engine combining visual predictions, environmental thresholds, and timestamp freshness checks.
  * Implement Sense HAT LED matrix status patterns, Sense HAT joystick + keyboard manual overrides, and the Flask live monitoring dashboard with audit logging.
* **Dec 11–12 (Stress Testing & Quantitative Benchmarks):**
  * Run structured tabletop experiments measuring end-to-end latency, CPU/memory load, and zero-message-loss recovery during simulated broker shutdowns and Wi-Fi disconnects.
  * Capture clean logs, screenshots, and plots for the journal paper.
* **Dec 13–14 (Journal Article Drafting — 2,700 to 3,300 Words):**
  * Draft completely original text (zero copy-paste from the Dec 1 IEEE report to pass Turnitin cleanly) covering: *Abstract & Keywords, Introduction & Related Work, Materials & Methods, Iterative Implementation, Results, Discussion, Conclusion, and References*.
  * Include **6–8 external references (at least 3 peer-reviewed)** in consistent Harvard or IEEE format.
  * Write a dedicated **500–700-word LESI (Legal, Ethical, Social, Individual) analysis** inside the Discussion covering: camera/household privacy boundaries, TLS/credential security against spoofing, false-positive/negative crop damage risks, human-in-the-loop manual override accountability, and hardware sustainability/e-waste.
* **Dec 15 (Captioned Demo Video & Sanitization):**
  * Film the **$\le 2$-minute tabletop demonstration video** showing live sensing, secure dual-Pi communication, offline inference, Flask dashboard + Sense HAT LEDs, manual override, and outage recovery; add burned-in captions or an `.srt`/transcript file.
  * Sanitize the repository and ZIP archive: remove all `.key`, `.pem`, passwords, tokens, and personal identifiers; write a detailed `README.md` (hardware/OS versions, dependencies, setup/test commands, known limitations, final commit hash); compile all individual **150–250-word working-session records**.
* **Dec 16 (Submission & Live Demo Prep — Due 23:59):**
  * Verify word count ($2,700\text{--}3,300$ words including abstract, tables, and captions; excluding references and appendices).
  * Upload `AITE_Project_StudentID1_StudentID2.pdf`, reproducible ZIP, and captioned video on Blackboard before **23:59**, and prepare the two Raspberry Pis for the live tabletop demonstration.

---

## 5. Master Compliance & Quality Checklist

- [ ] **PML Report ($\le 4$ pages):** IEEE double-column format, 6 required sections, references on Page 5+.
- [ ] **PML Deliverables:** PDF + Source Code/Dataset ZIP + $\le 5$-min Video uploaded by **Tue, Dec 1 (23:59)**.
- [ ] **Equal Edge AI Contribution:** Both students have verified commits and hands-on evidence across sensing, MQTT/TLS, offline inference, dashboard/overrides, and benchmarking.
- [ ] **Working-Session Records:** Separate ~150–250-word entry per student per work session documenting contribution and learning.
- [ ] **AITE Word Count & Citations:** 2,700–3,300 words (incl. abstract, tables, captions; excl. refs/appendices), 6–8 sources ($\ge 3$ peer-reviewed), 500–700 words on LESI.
- [ ] **Security & Academic Integrity:** Zero private keys/passwords/PII in GitHub (`StartkaCZ`) or ZIP; AI-tool usage, borrowed code, and dataset licenses explicitly declared.