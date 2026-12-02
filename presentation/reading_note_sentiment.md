# Reading note — sentiment slides 5 to 9

Read the paragraphs. Skip any line in brackets. That line only tells you to change the slide.

[Slide 5. Same TF–IDF, four classifiers.]

These four classifiers read the same TF–IDF matrix, so the difference is the algorithm. Each setting was already chosen on validation.

Naive Bayes was tuned on alpha, tried at 0.1, 0.5, and 1.0. Validation chose 0.5. Alpha stops an unseen word from getting a probability of zero. The test score is 0.774, which is 0.027 below L2. L2 at C = 1 is the baseline, at 0.801. The highlighted L1 row is 0.804, a gain of 0.003, and it is the only gain in the table. The ReLU network, with dropout 0.5, also scores 0.801.

[Slide 6. The ReLU network is tuned, then ties L2.]

This is that ReLU network. It has one hidden layer and one output for the sentiment decision. Hidden size is tried at 64 and at 128. Dropout, which turns units off at random during training, is tried at 0.0, 0.2, and 0.5.

Across that grid, validation macro F1 only moves from 0.790 to 0.793. We keep 128 units and dropout 0.5. The test score is 0.801, tied with L2. A non-linear layer does not beat logistic regression on this matrix. The next slides leave TF–IDF and use a text CNN.

[Slide 7. Text CNN: the starting network.]

This is the text CNN before the later changes. The score on the left, 0.766, is test macro F1, the average of the positive class and the negative class. Every change on the next two slides is compared with this number.

The word vectors are learned from these tweets. There is no pretrained table yet. The filters have widths 3, 4, and 5, so a short phrase can match one filter. Dropout was chosen on validation: 0.749 at 0.0 and at 0.2, and 0.739 at 0.5. We keep 0.2. That is a gain of 0.010 on validation. There is no batch normalisation yet.

[Slide 8. Batch normalisation does not move the CNN.]

The network is the same. The filters stay at widths 3, 4, and 5, and dropout stays at 0.2. The only change is batch normalisation, which rescales the values inside each training batch.

Without it, the score is 0.766. With it, the score is still 0.766. The change is zero. Tweets average 13.0 tokens, so batch normalisation does not recover a phrase the filters missed.

[Slide 9. Transfer learning, then pruning.]

The CNN and the dropout stay the same. Each card is compared with the scratch network at 0.766.

The first card is that scratch network. The second card is frozen GloVe, a table of word vectors already trained on Twitter text. The CNN starts from those vectors and does not update them. The score moves from 0.766 to 0.793, a gain of 0.027. The third card lets those same vectors adapt to this sample. The score moves to 0.800, a gain of 0.034. That is the largest CNN gain, and it still finishes below IDF at 0.806.

Along the bottom is pruning, done after training, with no retraining. Compared with 0.800: removing 20 percent stays at 0.800, removing 50 percent reaches 0.802, and removing 80 percent falls to 0.780.
