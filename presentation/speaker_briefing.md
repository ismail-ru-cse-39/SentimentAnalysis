# Speaker briefing

Practical Machine Learning recording. Eight slides. Maximum 5 minutes.

Open `presentation/PML_presentation.pptx`. Use Presenter View so the spoken notes appear beside the slide. Slide 1 names Md Ismail Hossain (C00328703) and A.S.S.M.Q-E-Elahy (C00329379).

The spoken notes inside the file are the short version, about 4 minutes 30 seconds. This document is the longer preparation: what each number means, what to do if you are asked, and what you must not claim.

## The story in one minute

We ran two controlled comparisons.

On tweets, the useful change is the representation family. IDF with L2 logistic regression reaches macro F1 **0.806** on 1,998 held-out tweets. Bag-of-words, term frequency, IDF, and TF–IDF differ by only 0.007, which is inside sampling noise. Mean Word2Vec and mean GloVe fall to 0.746 because they average away phrases such as *not bad*. A convolutional network becomes competitive only when it starts from GloVe, at 0.800, and it still does not pass the sparse model.

On leaves, a custom CNN trained from scratch reaches macro F1 **0.930**. EfficientNet-B0 with a frozen ImageNet trunk reaches **0.932**. The setting that moved the custom network was ReLU rather than sigmoid. The perfect score on Wilting is not evidence that the model understands wilt: the soybean photographs do not look like the PlantVillage photographs.

The Raspberry Pi Camera Module photographs are a separate scored set, with no retraining. Thirteen photographs: 9 Healthy, 3 Damaged, and 1 Wilting. The final 12 remove only the Wilting photograph. On the 13, macro F1 runs from **0.264** to **0.619**. MobileNetV2 is highest. Every model misses the Wilting photograph. After it is removed, MobileNetV2 reaches **1.000**. That rise is the missed class leaving the average.

## How to share the five minutes

Speak at a calm pace. If you are running long, cut examples, not numbers.

| Slide | Time | Job of the slide |
| --- | ---: | --- |
| 1. Title | 0:20 | Name the two scores and the rule |
| 2. Comparison rule | 0:40 | Sample sizes, and say the camera set is scored separately |
| 3. Sentiment representations | 0:45 | IDF is highest; the gap is noise; stopwords stay |
| 4. Sentiment strategies | 0:50 | GloVe is the real gain; pruning and L1 show spare weights |
| 5. Leaf data and models | 0:45 | Source, licence, and frozen trunks |
| 6. Leaf gains and test rank | 0:45 | Validation chooses; test is scored once |
| 7. Errors | 0:50 | Negation, the Wilting warning, then the camera miss |
| 8. Close | 0:40 | Three findings, then the camera table |
| Buffer | 0:30 | A pause, or the first question |

If two people present, a clean split is slides 1–4 and slides 5–8. Hand over at the end of slide 4 with: “The same rule on the leaf images gives a different result.” The second speaker starts at slide 5.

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

### Slide 4 — Sentiment strategies

Say this:

> With TF–IDF held fixed, L2 logistic regression scores 0.801 at C equals 1. L1 scores 0.804 at the same C and keeps 4,555 of 20,000 weights. Both penalties peak on the validation split at C equals 1. Naive Bayes, with alpha 0.5, scores 0.774. The ReLU network also scores 0.801. Its validation score only moves from 0.790 to 0.793, so the extra non-linearity does not beat the linear model.
>
> The text CNN is 0.766 from scratch and 0.766 with batch normalisation. Frozen GloVe raises it to 0.793. Fine-tuning raises it to 0.800. That is the gain that matters, and it still does not pass IDF.
>
> Pruning is applied after training, with no retraining. Removing 80 percent of the ReLU network leaves the score at 0.803. The same cut on the fine-tuned CNN costs 0.020, down to 0.780.

The CNN dropout was selected on scratch embeddings: validation macro F1 is 0.749 at dropout 0.0 and 0.2, and 0.739 at 0.5, so 0.2 is kept. The fine-tuned CNN stays at 0.800 after 20 percent pruning and 0.802 after 50 percent, then falls at 80 percent.

If you are short of time, skip Naive Bayes and the dropout grid. Keep GloVe, L1, batch norm, and the two pruning results.

### Slide 5 — Leaf data and models

Say this:

> The leaf collection was indicated by Libor Zachoval. Wilting uses soybean field plots from Zenodo, under CC BY 4.0. The expert annotation runs from 0 to 4, and we keep levels 2, 3, and 4, so the class is actually wilting. Healthy, yellowing, and damaged come from PlantVillage, under CC BY-SA 3.0.
>
> The required comparison is a custom CNN against a pretrained model. ResNet50 is that model. VGG16, MobileNetV2, and EfficientNet-B0 are additional models on the same split.
>
> Full fine-tuning did not fit in memory. The ImageNet trunk stays frozen, and only the new four-class layer is trained. Softmax is the four-class output, not a hidden activation. ReLU won the hidden-activation comparison against sigmoid.

Say “frozen trunk” out loud. If you say “we fine-tuned ResNet,” the result is no longer the experiment you ran.

Licence sentence if asked: soybean reuse requires attribution to Banerjee, Ramos, Reberg-Horton, Mirsky, Locke, and Lobaton. Hughes and Salathé released PlantVillage under CC BY-SA 3.0 and state that an algorithm trained on the images falls under the same licence. ImageNet photographs were not downloaded. The Raspberry Pi Camera Module photographs were taken by the team.

Damaged is bacterial spot, early blight, late blight, leaf mold, septoria, and spider mites. Yellowing is any PlantVillage label containing “yellow.” Healthy is any label containing “healthy.”

### Slide 6 — Leaf gains and the test rank

Say this:

> The left column never saw the test images. ReLU reaches validation macro F1 0.943. Sigmoid reaches 0.763. That is the largest gain in the project. Four blocks beat two blocks, 0.943 against 0.876. Batch 32 beats batch 16, 0.943 against 0.913. Batch 64 is 0.928, so bigger is not automatically better. The chosen network, trained for 10 epochs, keeps epoch 10, at validation macro F1 0.952. Epoch 1 was 0.875.
>
> On the 420 test images, EfficientNet-B0 is 0.932. The custom CNN is 0.930. MobileNetV2 is 0.911. VGG16 is 0.898. ResNet50 is 0.895. A network trained from scratch on these leaves matches the best frozen ImageNet head.

Three blocks score 0.918. Mention that only if someone asks whether you tried the middle depth.

### Slide 7 — Errors

Say this:

> The best sentiment model is balanced: 196 negative tweets called positive, and 192 positive tweets called negative. On 487 test tweets that contain a negation word, TF reaches 0.797 and IDF reaches 0.791. Mean embeddings fall to 0.717. The fine-tuned CNN reaches 0.780 on that slice, so word order helps only after the embedding already carries sentiment. Some gold labels disagree with the sentence. That label noise is a ceiling. The best model is already at 0.806.
>
> On the downloaded leaves, every model scores class F1 1.000 on Wilting. We do not treat that as success. The soybean field photographs do not look like the PlantVillage leaves, so a model can separate Wilting by the kind of photograph. The remaining errors are inside PlantVillage. EfficientNet-B0 has Damaged F1 0.872, Healthy 0.904, and Yellowing 0.951. ResNet50 recalls only 0.695 of Damaged.
>
> The camera set is the check. On 13 Raspberry Pi Camera Module photographs, every model misses the Wilting photograph. MobileNetV2 macro F1 is 0.619. Without the Wilting photograph it is 1.000.

This is the slide that shows judgement. Do not apologise for the public Wilting score, and do not boast about it. Call it a limit of the mixed collection. The camera result is where that limit shows up.

### Slide 8 — Close

Say this:

> Three findings. For this Twitter sample, the representation family matters more than the weighting inside it, and a linear model on n-grams is enough. Transfer makes the convolutional network competitive, and pruning shows that most of the fitted neural weights are unused. On the downloaded leaf images, EfficientNet-B0 and the custom CNN are a near tie, at 0.932 and 0.930. On the camera photographs that ranking reverses.
>
> Point at the MobileNetV2 row. Thirteen photographs: 9 Healthy, 3 Damaged, 1 Wilting. Macro F1 is 0.619 for MobileNetV2, 0.500 for the custom CNN, 0.452 for ResNet50, 0.371 for VGG16, and 0.264 for EfficientNet-B0. The final column removes only the Wilting photograph. Those macro F1 scores become 1.000, 0.750, 0.679, 0.610, and 0.413. Accuracy rises because the missed photograph leaves the count. Macro F1 rises because a class scored 0 leaves the average.
>
> Thank you. We can take questions.

Then stop talking. Do not add a new model idea after the thank-you.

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

Raspberry Pi Camera Module, no retraining. Accuracy, then macro F1.

| Model | 13 photos | Final 12 |
| --- | ---: | ---: |
| MobileNetV2 | 0.923 / 0.619 | 1.000 / 1.000 |
| Custom CNN | 0.462 / 0.500 | 0.500 / 0.750 |
| ResNet50 | 0.462 / 0.452 | 0.500 / 0.679 |
| VGG16 | 0.385 / 0.371 | 0.417 / 0.610 |
| EfficientNet-B0 | 0.385 / 0.264 | 0.417 / 0.413 |

The 13-photo set is 9 Healthy, 3 Damaged, and 1 Wilting. The final set removes only the Wilting photograph.

## What you must not claim

- Do not say the pretrained leaf models were fine-tuned. The trunks were frozen because full fine-tuning did not fit in memory. Only the new four-class layer was trained.
- Do not call the camera photographs phone photographs. They are Raspberry Pi Camera Module photographs.
- Do not say removing the Wilting photograph made the model better. Every model missed it. The models were not retrained.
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
The unweighted mean of the per-class F1 scores. A model cannot look strong by being perfect on Wilting and ignoring Damaged. The per-class numbers on slide 7 are there for that reason.

**What did the Raspberry Pi photographs show?**
Thirteen photographs, scored with no retraining: 9 Healthy, 3 Damaged, and 1 Wilting. Every model called the three Damaged photographs Damaged. Every model missed the Wilting photograph, so its class score is 0. Macro F1 is 0.619 for MobileNetV2, 0.500 for the custom CNN, 0.452 for ResNet50, 0.371 for VGG16, and 0.264 for EfficientNet-B0. EfficientNet-B0, best on the 420 downloaded images, is the weakest on this set.

**Why does the score rise when the Wilting photograph is removed?**
The models do not change. That one missed photograph leaves the count, so accuracy rises. Macro F1 rises because a class that every model scored 0 on leaves the average. MobileNetV2 goes from 12 of 13 correct to 12 of 12.

## Recording practicalities

- The assignment recording is a maximum of 5 minutes. The script above fits in about 4 minutes 30 seconds.
- Record the slide show, not the editor. Presenter View on your own screen, the slides on the recording if your setup allows. If the recording can only see the slides, the audience still gets the talk from your voice.
- Sit the deck on slide 1 before you start the recording. The first sentence should already be in your head.
- If you stumble on a number, finish the sentence with the claim and move on. Do not go back and re-read a whole slide.
- One chart or one table per glance. On slides 3, 4, and 6, point at the highlighted row and then look back to the camera or the next sentence.
