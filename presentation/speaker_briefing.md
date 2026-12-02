# Speaker briefing

Practical Machine Learning recording. Fourteen slides. The assignment recording is still a maximum of 5 minutes, so the new slides are short.

Open `presentation/PML_presentation.pptx`. Use Presenter View so the spoken notes appear beside the slide. Slide 1 names Md Ismail Hossain (C00328703) and A.S.S.M.Q-E-Elahy (C00329379).

The spoken notes inside the file follow the fourteen slides. This document is the longer preparation: why each choice was made, what changed, and what you must not claim. Do not read the study tables aloud. Use them when you are asked why. The recording cap is still 5 minutes.

## The story in one minute

We ran two controlled comparisons.

On tweets, the useful change is the representation family. IDF with L2 logistic regression reaches macro F1 **0.806** on 1,998 held-out tweets. Bag-of-words, term frequency, IDF, and TF–IDF differ by only 0.007, which is inside sampling noise. Mean Word2Vec and mean GloVe fall to 0.746 because they average away phrases such as *not bad*. A convolutional network becomes competitive only when it starts from GloVe, at 0.800, and it still does not pass the sparse model.

On leaves, a custom CNN trained from scratch reaches macro F1 **0.930**. EfficientNet-B0 with a frozen ImageNet trunk reaches **0.932**. The setting that moved the custom network was ReLU rather than sigmoid. The perfect score on Wilting is not evidence that the model understands wilt: the soybean photographs do not look like the PlantVillage photographs.

The Raspberry Pi Camera Module photographs are a separate scored set, with no retraining. Thirteen photographs: 9 Healthy, 3 Damaged, and 1 Wilting. Macro F1 runs from **0.264** to **0.619**. MobileNetV2 is highest. Every model misses the Wilting photograph, and that one miss holds the average down. The same predictions on the other photographs sit higher, from 0.413 to 1.000. Say that only as the reason for the low score. The next step is a larger Raspberry Pi collection and fine-tuning on new training images, with a held-out camera set scored once.

## How to share the five minutes

Speak at a calm pace. If you are running long, cut examples, not numbers.

| Slide | Time | Job of the slide |
| --- | ---: | --- |
| 1. Title | 0:20 | Name the two scores and the rule |
| 2. Comparison rule | 0:40 | Sample sizes, and say the camera set is scored separately |
| 3. Sentiment representations | 0:45 | IDF is highest; the gap is noise; stopwords stay |
| 4. Regularisation | 0:35 | C on TF–IDF. L2 0.801, L1 0.804 at C = 1 |
| 5. Four classifiers | 0:35 | Naive Bayes, L2, L1, and the ReLU network |
| 6. ReLU network tuning | 0:30 | Hidden size and dropout, then a tie with L2 |
| 7. Scratch text CNN | 0:30 | Baseline 0.766, filters, and the dropout choice |
| 8. Batch normalisation | 0:25 | 0.766 stays 0.766 |
| 9. Transfer, then pruning | 0:40 | Frozen GloVe, fine-tuned GloVe, then the cuts |
| 10. Leaf classes | 0:30 | Zenodo Wilting and the three PlantVillage classes |
| 11. Split and network | 0:30 | 490 / 105 / 105, then the custom CNN |
| 12. Hidden activation | 0:30 | ReLU against sigmoid |
| 13. Errors | 0:35 | Negation, the Wilting warning, then the camera miss |
| 14. Close | 0:30 | Three findings, the camera score, then the next collection |
| Buffer | 0:30 | A pause, or the first question |

If two people present, a clean split is slides 1–9 and slides 10–14. Hand over at the end of slide 9 with: “The same rule on the leaf images gives a different result.” The second speaker starts at slide 10.

Write your own contribution in one sentence each before you record. The briefing cannot assign the work.

## Slide by slide

### Slide 1 — Title

Say this:

> We compared two prediction problems under the same rule. For tweets, which part of the pipeline changes the sentiment score. For leaves, whether a network trained from scratch can match a pretrained vision model. The two headline numbers are macro F1 0.806 for IDF with L2 logistic regression, and 0.932 for EfficientNet-B0. Every setting was chosen on validation data before those test scores.

Do not read the author block. Do not list every model.

If you blank: the only numbers you need on this slide are **0.806** and **0.932**.

### Slide 2 — The comparison is the result

Say this:

> A tweet can turn on a phrase such as *not bad*. A leaf can be healthy, yellowing, wilting, or damaged. We changed one factor at a time, chose it on a validation split, and scored the test data once. Both studies use seed 42.
>
> For sentiment we drew 50,000 tweets per class from the module-supplied corpus. Ten thousand tweets chose the settings. The reported score uses the full test files: 1,000 positive and 998 negative tweets.
>
> For leaves we capped each class at 700 images and split 70, 15, 15 before any augmentation. The 420 test images are downloaded images. The Raspberry Pi Camera Module photographs are scored afterwards, with no retraining. They did not choose any setting.

Why this slide matters: the marking looks for a fair experiment, not for the longest model list. “One factor, validation first, test once” is the sentence to leave in the room.

Details you can use if asked, but should not speak unless asked:

- The training pool is 399,000 positive and 399,000 negative tweets. The sample is stratified with seed 42.
- After cleaning, tweets average 13.0 tokens in both the sample and the test set, so a later gap is not caused by one class being longer.
- Cleaning lowercases the text, removes URLs and @mentions, expands contractions so that *n't* remains *not*, and deletes digits and punctuation.
- Leaf images are 224 by 224, normalised with the ImageNet mean and standard deviation. Training augmentation is horizontal and vertical flips, rotation up to 20 degrees, and mild colour jitter. Validation and test images are not augmented.

### Slide 3 — Sentiment representations

Say this:

> Here the classifier is locked as L2 logistic regression, so the table is only the representation. Bag-of-words, term frequency, IDF, and TF–IDF sit between 0.799 and 0.806. That gap of 0.007 is inside a standard error of about 0.009 on 1,998 tweets. IDF is numerically highest, at 0.806. We do not call it significantly better.
>
> Mean Word2Vec and mean GloVe both score 0.746. Averaging *not* with *bad* deletes the phrase that a bigram can store.
>
> Cleaning itself barely moves the score. Removing stopwords drops macro F1 from 0.801 to 0.759, because negation is removed with them. So the preprocessing decision is to keep stopwords.

Point at the highlighted IDF row, then at the stopword card.

The sparse vectoriser uses unigrams and bigrams, minimum document frequency 2, and at most 20,000 features. Word2Vec is a 100-dimensional skip-gram model trained on the training text. GloVe is the pretrained 100-dimensional Twitter table. A tweet vector is the mean of its in-vocabulary words.

### Slide 4 — Regularisation

> The representation stays TF–IDF. C is the inverse of the penalty. A smaller C punishes large weights more. A larger C lets the model fit the training tweets more tightly. We tried 0.01, 0.1, 1, 4, and 10 on the validation split. The test files were not used for that choice.
>
> Both L1 and L2 are highest on validation at C = 1. L2 reaches test macro F1 0.801. Its validation score was 0.790. L1 reaches 0.804, a gain of 0.003. Its validation score was 0.791, and it keeps 4,555 of the 20,000 weights.

### Slide 5 — Four classifiers

Point at the highlighted L1 row.

> These four classifiers read the same TF–IDF matrix. Naive Bayes was tuned on alpha, tried at 0.1, 0.5, and 1.0. Validation chose 0.5. Alpha is the smoothing that stops an unseen word from getting probability zero. The test score is 0.774, which is 0.027 below L2.
>
> L2 at C = 1 is 0.801. L1 at the same C is 0.804, a gain of 0.003. The ReLU network scores 0.801, so the change against L2 is zero.

### Slide 6 — ReLU network tuning

> The network has one hidden layer. Hidden size is tried at 64 and 128. Dropout is tried at 0.0, 0.2, and 0.5. Across that grid, validation macro F1 only moves from 0.790 to 0.793. We keep 128 units and dropout 0.5. The test macro F1 is 0.801, tied with L2. A non-linear layer does not beat logistic regression on this matrix.

### Slide 7 — Scratch text CNN

Point at 0.766 and say it is the baseline.

> The text CNN starts here. Filter widths are 3, 4, and 5. The embeddings are learned from the tweets. There is no GloVe yet, and no batch normalisation yet.
>
> Dropout was chosen on validation. The score is 0.749 at dropout 0.0 and at 0.2, and 0.739 at 0.5. We keep 0.2. That is a gain of 0.010 over 0.5, on validation.
>
> The test set is then scored once. Macro F1 is 0.766. Every later change is compared with this number.

### Slide 8 — Batch normalisation

Point at the two equal scores.

> The filters stay at widths 3, 4, and 5. Dropout stays at 0.2. The only change is batch normalisation.
>
> Without it, the score is 0.766. With it, the score is 0.766. The change is zero. Tweets average 13 tokens, and batch norm does not recover a phrase the filters missed. The baseline for transfer learning stays 0.766.

### Slide 9 — Transfer learning, then pruning

Walk the three cards, then the pruning line.

> Frozen GloVe starts from Twitter word vectors and does not update them. The score moves from 0.766 to 0.793, a gain of 0.027.
>
> Fine-tuning those vectors moves the score from 0.766 to 0.800, a gain of 0.034. That is the largest CNN gain, and it still finishes below IDF at 0.806.
>
> Pruning is after training, with no retraining. Removing 20 percent stays at 0.800. Removing 50 percent reaches 0.802. Removing 80 percent falls to 0.780.

### Slide 10 — Leaf classes

> The collection was indicated by Libor Zachoval. Wilting is soybean field plots from Zenodo. The expert scale runs from 0 to 4, and we keep levels 2, 3, and 4. The label is in the annotation file, not the file name. The licence is CC BY 4.0.
>
> Healthy, Yellowing, and Damaged come from PlantVillage, under CC BY-SA 3.0. Healthy means the label contains healthy. Yellowing means it contains yellow. Damaged is bacterial spot, early blight, late blight, leaf mold, septoria, and spider mites.
>
> ImageNet photographs are not downloaded. Only the published weight checkpoints are used.

If asked for the soybean authors, name Banerjee, Ramos, Reberg-Horton, Mirsky, Locke, and Lobaton.

### Slide 11 — The split and the network

> Each class is capped at 700 and split 70, 15, 15 before augmentation: 490 train, 105 validation, and 105 test. The held-out test set is 420 images. Training images are flipped, rotated up to 20 degrees, and mildly recoloured. Validation and test images are not. Every image is 224 by 224.
>
> The network this comparison uses is convolution, batch norm, a hidden activation, and max-pooling, with channels 32, 64, 128, and 256. Then global average pooling, dropout 0.4, a linear layer of 128 units, and four logits.
>
> The pretrained trunks stay frozen, because full fine-tuning did not fit in memory. The next slide keeps 4 blocks, batch size 32, and 5 epochs, and changes only the hidden activation.

### Slide 12 — Hidden activation

Point at the two scores, then at the softmax card.

> Sigmoid reaches validation macro F1 0.763. ReLU reaches 0.943. The improvement is 0.180, the largest gain in the project. Sigmoid squashes every channel. ReLU does not.
>
> Softmax is not in that comparison. It is the four-class output. Cross-entropy applies a log-softmax to the four logits. The chosen hidden activation is ReLU.

If asked what happened after this choice: 4 blocks beat 2 blocks by 0.067, batch 32 beats batch 16 by 0.030, and batch 64 is worse at 0.928. Epoch 10 reaches validation macro F1 0.952. On the 420 test images, EfficientNet-B0 is 0.932 and the custom CNN is 0.930.

### Slide 13 — Errors

Say this:

> The best sentiment model is balanced: 196 negative tweets called positive, and 192 positive tweets called negative. On 487 test tweets that contain a negation word, TF reaches 0.797 and IDF reaches 0.791. Mean embeddings fall to 0.717. The fine-tuned CNN reaches 0.780 on that slice, so word order helps only after the embedding already carries sentiment. Some gold labels disagree with the sentence. That label noise is a ceiling. The best model is already at 0.806.
>
> On the downloaded leaves, every model scores class F1 1.000 on Wilting. We do not treat that as success. The soybean field photographs do not look like the PlantVillage leaves, so a model can separate Wilting by the kind of photograph. The remaining errors are inside PlantVillage. EfficientNet-B0 has Damaged F1 0.872, Healthy 0.904, and Yellowing 0.951. ResNet50 recalls only 0.695 of Damaged.
>
> On 13 Raspberry Pi Camera Module photographs, every model misses the Wilting photograph. MobileNetV2 macro F1 is 0.619. EfficientNet-B0 is 0.264. That one miss holds the average down. The same predictions on the other photographs sit higher, from 0.413 to 1.000.

This is the slide that shows judgement. Do not apologise for the public Wilting score, and do not boast about it. Call it a limit of the mixed collection. Mention the higher score on the other photographs only as the reason the camera average is low. Do not present it as a second result.

### Slide 14 — Close

Say this:

> Three findings. For this Twitter sample, the representation family matters more than the weighting inside it, and a linear model on n-grams is enough. Transfer makes the convolutional network competitive, and pruning shows that most of the fitted neural weights are unused. On the downloaded leaf images, EfficientNet-B0 and the custom CNN are a near tie, at 0.932 and 0.930. On the camera photographs that ranking reverses.
>
> Point at the MobileNetV2 row. Thirteen photographs: 9 Healthy, 3 Damaged, 1 Wilting. Macro F1 is 0.619 for MobileNetV2, 0.500 for the custom CNN, 0.452 for ResNet50, 0.371 for VGG16, and 0.264 for EfficientNet-B0. Every model misses the Wilting photograph, and that miss holds the average down.
>
> The next measurement is a larger Raspberry Pi Camera Module collection, several photographs of each class, under more than one light and background. Fine-tuning starts from the saved checkpoints and uses only the new training images. A held-out camera set is scored once, per class. The 13 photographs already scored stay out of that update.
>
> Thank you. We can take questions.

Then stop talking. Do not add a new model idea after the thank-you.

## Why, impact, and improvement

Use this before the recording, and if a question asks why a setting was chosen. The spoken script above stays the five-minute version. Every change below was made with the other factors held fixed. Validation chose the setting. The test score came after that choice.

On tweets, the improvement that is worth defending is fine-tuned GloVe, from 0.766 to 0.800. It still does not pass IDF at 0.806. On leaves, the improvement that is worth defending is ReLU rather than sigmoid, from 0.763 to 0.943 on validation. The camera photographs show that those public gains do not transfer to a new sensor.

### Sentiment

| Choice | Why it was used | Impact | Improvement |
| --- | --- | --- | --- |
| Keep stopwords | Words such as *not* carry the label. Cleaning was tested on its own, with TF–IDF and L2 logistic regression fixed. | Removing stopwords drops macro F1 from 0.801 to 0.759. | None from removing them. The loss is 0.043, so they stay. |
| Bag-of-words, TF, IDF, TF–IDF | Ask whether the weighting matters when the classifier is locked as L2 logistic regression. Unigrams and bigrams can store a phrase such as *not bad*. | The four scores are 0.799, 0.800, 0.806, and 0.801. The spread is 0.007. On 1,998 tweets the standard error is about 0.009. | IDF is the highest measured score, 0.806. The gain over bag-of-words is inside sampling noise. Report IDF. Do not call it significantly better. |
| Mean Word2Vec and mean GloVe | Ask whether a dense word vector beats a bag of n-grams. Word2Vec was trained on the training text. GloVe is the pretrained Twitter table. A tweet is the mean of its word vectors. | Both score 0.746. | No improvement. The loss against IDF is 0.060, because averaging *not* with *bad* deletes the phrase. |
| L1 rather than L2, C = 1 | Ask whether most input features are unused. Both penalties were tuned on validation and both peak at C = 1. | L1 scores 0.804 and keeps 4,555 of 20,000 weights. L2 scores 0.801. | A gain of 0.003, with most features deleted. |
| Naive Bayes, alpha 0.5 | A simple baseline on the same TF–IDF matrix. Alpha was chosen from 0.1, 0.5, and 1.0. | Test macro F1 0.774. | No improvement. The loss against L2 is 0.027. |
| ReLU network, dropout 0.5 | Ask whether a non-linear classifier beats logistic regression on the same TF–IDF matrix. Hidden size was chosen from 64 and 128. | Test macro F1 0.801, tied with L2. Validation only moves from 0.790 to 0.793 across the dropout grid. | No improvement on the test set. |
| Text CNN, dropout 0.2 | A convolutional network can use word order. Dropout was chosen on scratch embeddings. | Validation macro F1 is 0.749 at dropout 0.0 and at 0.2, and 0.739 at 0.5. The scratch test score is 0.766. | Dropout 0.2 is 0.010 above dropout 0.5 on validation. The network still trails IDF. |
| Batch normalisation | Ask whether it stabilises the text CNN. | The test score stays 0.766. | No change. |
| Frozen GloVe on the CNN | Start from Twitter word vectors instead of random embeddings, and do not update them. | Test macro F1 moves from 0.766 to 0.793. | A gain of 0.027. |
| Fine-tuned GloVe on the CNN | Let those vectors adapt to this sentiment sample. | Test macro F1 moves from 0.766 to 0.800. | A gain of 0.034. This is the largest sentiment test gain. It still does not pass IDF at 0.806. |
| Prune 80% of the ReLU network | After training, remove the smallest weights and do not retrain. Ask whether the decision uses a small part of the weights. | The score moves from 0.801 to 0.803. | A gain of 0.002. The score holds after most weights are removed. |
| Prune the fine-tuned CNN | The same question on the network that gained from GloVe. | At 20% the score stays 0.800. At 50% it is 0.802. At 80% it falls from 0.800 to 0.780. | Half of the weights can go. An 80% cut costs 0.020. |

### Leaves

| Choice | Why it was used | Impact | Improvement |
| --- | --- | --- | --- |
| ReLU rather than sigmoid | The hidden activation was the required comparison. Softmax is only the four-class output. | Validation macro F1 moves from 0.763 to 0.943. | A gain of 0.180. This is the largest gain in the project. |
| 4 blocks rather than 2 | Ask whether a deeper custom network helps. Three blocks were also run. | Validation scores are 0.876, 0.918, and 0.943 for 2, 3, and 4 blocks. | A gain of 0.067 from 2 blocks to 4. |
| Batch 32 rather than 16 | Ask whether a larger batch is automatically better. Batch 64 was also run. | Validation scores are 0.913, 0.943, and 0.928 for batches 16, 32, and 64. | A gain of 0.030 at batch 32. Batch 64 is worse than 32, so the peak is 32. |
| Keep epoch 10 | The chosen network was trained for 10 epochs. The best validation epoch is kept. | Epoch 1 is 0.875. Epoch 10 is 0.952. | A gain of 0.077 on validation. |
| Frozen ImageNet trunk | Full fine-tuning of the trunk did not fit in the memory available. Only the new four-class layer is trained. | On 420 test images, EfficientNet-B0 is 0.932 and the custom CNN is 0.930. MobileNetV2 is 0.911, VGG16 is 0.898, and ResNet50 is 0.895. | The scratch network matches the best frozen head. These scores are not full fine-tuning. |
| Public Wilting score of 1.000 | The class is included because the collection marks wilt levels 2, 3, and 4. | Every model, including the weaker ones, scores class F1 1.000. | This is not an improvement in understanding wilt. The soybean field photographs do not look like the PlantVillage leaves, so the model can separate Wilting by the kind of photograph. |
| Camera Module photographs, no retraining | Ask whether the downloaded-image model survives a new sensor, light, and background. Thirteen photographs: 9 Healthy, 3 Damaged, 1 Wilting. | Macro F1 is 0.619 for MobileNetV2, 0.500 for the custom CNN, 0.452 for ResNet50, 0.371 for VGG16, and 0.264 for EfficientNet-B0. Every model misses the Wilting photograph. | No improvement. The public ranking reverses: EfficientNet-B0 led the 420 images and is weakest here. The same predictions on the other photographs sit higher, from 0.413 to 1.000, so the low average is that one miss. |
| Larger Raspberry Pi collection | The camera result is a domain gap. Training Wilting images are soybean field plots. | Not run. The 13 scored photographs stay out of the update. | The plan is several photographs of each class, under more than one light and background, split before training. Fine-tuning starts from the saved checkpoints: the four-class head first, then the last convolutional blocks if memory allows. A held-out camera subset is scored once and reported per class. |

## Numbers to have in your head

Sentiment, test macro F1:

| Model | Score |
| --- | ---: |
| IDF + L2 logistic regression | 0.806 |
| TF–IDF + L1 | 0.804 |
| TF–IDF + L2, and the ReLU network | 0.801 |
| TF | 0.800 |
| Bag-of-words | 0.799 |
| Fine-tuned GloVe CNN | 0.800 |
| Frozen GloVe CNN | 0.793 |
| Naive Bayes | 0.774 |
| Scratch CNN, and CNN with batch norm | 0.766 |
| Mean Word2Vec, and mean GloVe | 0.746 |
| ReLU network after 80% pruning | 0.803 |
| Fine-tuned CNN after 80% pruning | 0.780 |
| Stopwords removed | 0.759 |

Leaves:

| Comparison | Score |
| --- | ---: |
| Sigmoid, validation | 0.763 |
| ReLU, validation | 0.943 |
| 2 / 3 / 4 blocks, validation | 0.876 / 0.918 / 0.943 |
| Batch 16 / 32 / 64, validation | 0.913 / 0.943 / 0.928 |
| Epoch 1 / epoch 10, validation | 0.875 / 0.952 |
| EfficientNet-B0, test | 0.932 |
| Custom CNN, test | 0.930 |
| MobileNetV2, test | 0.911 |
| VGG16, test | 0.898 |
| ResNet50, test | 0.895 |

Raspberry Pi Camera Module, no retraining. Thirteen photographs: 9 Healthy, 3 Damaged, 1 Wilting. Accuracy, then macro F1.

| Model | Score |
| --- | ---: |
| MobileNetV2 | 0.923 / 0.619 |
| Custom CNN | 0.462 / 0.500 |
| ResNet50 | 0.462 / 0.452 |
| VGG16 | 0.385 / 0.371 |
| EfficientNet-B0 | 0.385 / 0.264 |

If asked why the average is low: the same predictions on the other photographs sit between macro F1 0.413 and 1.000. MobileNetV2 is 1.000 on those photographs, the custom CNN 0.750, ResNet50 0.679, VGG16 0.610, and EfficientNet-B0 0.413. Do not volunteer this as a second result.

## What you must not claim

- Do not say the pretrained leaf models were fine-tuned. The trunks were frozen because full fine-tuning did not fit in memory. Only the new four-class layer was trained.
- Do not call the camera photographs phone photographs. They are Raspberry Pi Camera Module photographs.
- Do not say removing the Wilting photograph made the model better, and do not present that check as a second experiment. Every model missed the photograph. The models were not retrained.
- Do not say the future fine-tuning has been run. It uses a new Raspberry Pi collection. The 13 scored photographs stay out of that update. Full-trunk fine-tuning did not fit in the memory used here.
- The camera set is 9 Healthy, 3 Damaged, and 1 Wilting.
- Do not say IDF is significantly better than TF–IDF. The gap is 0.007 and the standard error is about 0.009.
- Do not say Wilting is solved. Class F1 1.000 is consistent with the model separating field photographs from studio leaves.
- Do not put softmax in the hidden layers. Cross-entropy applies a log-softmax to the four logits. The hidden-layer comparison is ReLU against sigmoid.
- Do not say batch normalisation helped the text CNN. The score stayed at 0.766.
- Do not cite Sentiment140. Call the text data the module-supplied Twitter corpus.
- Do not invent a contribution split. Say what you each did, in your own words.

## Questions you should be ready for

**Why is IDF the best if the gap is noise?**
It is the highest measured score, and it is the model we report. The scientific claim is weaker and more important: the four sparse weightings are tied, and the embedding family is not.

**Why keep stopwords?**
Because the ablation says so. Macro F1 falls from 0.801 to 0.759 when they are removed. Words such as *not* are doing the work.

**Why does the CNN not win?**
Tweets average 13 tokens. A bag of unigrams and bigrams already stores the local phrase. Word order helps on the negation slice only after GloVe has supplied the sentiment. Even then, 0.800 does not pass 0.806.

**What did pruning show?**
The decision uses a small part of the weights. L1 keeps 4,555 of 20,000 logistic-regression weights. The ReLU network can lose 80 percent of its weights and stay at 0.803. The fine-tuned CNN can lose 50 percent and stay near 0.80, then loses 0.020 at 80 percent.

**Why these leaf images rather than Visual Wake Words, TrashNet, or HPDmobile?**
The collection we trained on was indicated by Libor Zachoval: the Zenodo soybean wilt record together with PlantVillage. Say that directly.

**Why freeze the ImageNet models?**
Full fine-tuning of VGG16 and ResNet50 did not fit in the memory we had. Freezing the trunk and training the head is the experiment that actually ran. The report states that limit.

**Why is the custom CNN so close to EfficientNet?**
On this split, yes. The custom network saw the leaf images from scratch, and the pretrained models could not adapt their trunks. Also, Wilting is easy to separate by photograph style, which lifts every model. The Damaged class is where they still differ.

**Are the classes balanced?**
Yes in the splits we built. Sentiment test is 1,000 and 998. Each leaf class has 105 test images. That is why accuracy and macro F1 are almost the same. We still report macro F1 because it treats each class equally.

**What is macro F1?**
The unweighted mean of the per-class F1 scores. A model cannot look strong by being perfect on Wilting and ignoring Damaged. The per-class numbers on slide 13 are there for that reason.

**What did the Raspberry Pi photographs show?**
Thirteen photographs, scored with no retraining: 9 Healthy, 3 Damaged, and 1 Wilting. Every model called the three Damaged photographs Damaged. Every model missed the Wilting photograph, so its class score is 0. Macro F1 is 0.619 for MobileNetV2, 0.500 for the custom CNN, 0.452 for ResNet50, 0.371 for VGG16, and 0.264 for EfficientNet-B0. EfficientNet-B0, best on the 420 downloaded images, is the weakest on this set.

**Why is the camera score low?**
Every model misses the one Wilting photograph, so that class score is 0 and it holds the macro F1 down. The same predictions on the other photographs sit higher, from 0.413 to 1.000. The models were not changed.

**What happens next?**
A larger Raspberry Pi Camera Module collection, with several photographs of Healthy, Yellowing, Wilting, and Damaged, under more than one light and background. It is split before training. Fine-tuning starts from the saved checkpoints and uses only the new training images: the four-class head first, then the last convolutional blocks if memory allows. The 13 photographs already scored stay out of that update. A held-out camera subset is scored once and reported per class.

## Recording practicalities

- The assignment recording is a maximum of 5 minutes. Fourteen slides means the new slides stay short. If you run long, cut examples on the error slide, not the scores.
- Record the slide show, not the editor. Presenter View on your own screen, the slides on the recording if your setup allows. If the recording can only see the slides, the audience still gets the talk from your voice.
- Sit the deck on slide 1 before you start the recording. The first sentence should already be in your head.
- If you stumble on a number, finish the sentence with the claim and move on. Do not go back and re-read a whole slide.
- One chart or one table per glance. On slides 5, 9, and 12, point at the highlighted score and then look back to the camera or the next sentence.
