# Reading note — sentiment slides 4 to 9

Read the paragraphs. Do not read a line that starts with a bracket. That line only tells you when to change the slide.

This note starts at algorithm and regularisation tuning, then continues through the text CNN. Reading all six slides aloud takes about eight minutes.

[Slide 4. Regularisation is tuned on validation.]

The representation is now fixed as TF–IDF. This slide only tunes the regularisation. C is the inverse of the penalty. A smaller C punishes large weights more, so the classifier stays simpler. A larger C lets the model fit the training tweets more tightly. We tried C at 0.01, 0.1, 1, 4, and 10. That choice was made on the validation split. The test files were not used to pick C.

Both penalties are highest on validation at C = 1. On the left of the two score cards, L2 at C = 1 reaches test macro F1 0.801. Its validation score was 0.790. That 0.801 is the baseline for the next slide.

On the right, L1 at the same C = 1 reaches 0.804. The change is plus 0.003. Its validation score was 0.791. L1 drives most weights to zero, so only 4,555 of the 20,000 TF–IDF features survive. The gain is small, and it comes with a much smaller set of features.

[Slide 5. Same TF–IDF, four classifiers.]

These four classifiers read the same TF–IDF matrix, so the difference on this slide is the algorithm. Each setting was already chosen on validation.

Naive Bayes was tuned on alpha. We tried 0.1, 0.5, and 1.0, and validation chose 0.5. Alpha is the smoothing. It stops a word that never appeared with one class from being given a probability of zero. The test macro F1 is 0.774, which is 0.027 below L2. That is the loss on this slide.

L2 logistic regression at C = 1 scores 0.801. That row is the baseline.

L1 logistic regression, the highlighted row, scores 0.804 at the same C. The gain against L2 is 0.003, and it is the only gain in the table. It is also the row that keeps 4,555 of 20,000 weights.

The ReLU network, with dropout 0.5, scores 0.801. The change against L2 is zero. The next slide shows how that network was tuned.

[Slide 6. The ReLU network is tuned, then ties L2.]

This is the same ReLU network, with the tuning shown. It has one hidden layer. The activation in that layer is ReLU, and the network then has one output for the positive or negative decision. The hidden size is tried at 64 and at 128. Dropout is tried at 0.0, 0.2, and 0.5. Dropout turns units off at random during training.

Across that grid, validation macro F1 only moves from 0.790 to 0.793. The change is plus 0.003. The setting we keep is 128 hidden units and dropout 0.5.

On the test set the macro F1 is 0.801. That ties L2 logistic regression at C = 1, so the change is plus 0.000. A non-linear hidden layer does not beat logistic regression on this TF–IDF matrix.

The next slides leave this matrix and change the model to a text convolutional network.

[Slide 7. Text CNN: the starting network.]

This slide is the text convolutional network before any of the later changes. On the left, the score is 0.766. That is test macro F1. Macro F1 averages the positive class and the negative class, so a strong score on one class cannot hide a weak score on the other. This 0.766 is the baseline. Every change on the next two slides is compared with this number.

The embeddings are learned from the tweets. An embedding here is the vector the network uses for each word, and on this slide those vectors are learned from our own training tweets. There is no pretrained table yet.

Dropout was chosen on the validation split, and only then was the test set scored. On validation, macro F1 is 0.749 at dropout 0.0, and it is also 0.749 at dropout 0.2. At dropout 0.5 it falls to 0.739. We keep 0.2. That is a gain of 0.010 over 0.5, and that gain is on validation, not on the test set.

The filters have widths 3, 4, and 5. A filter of width 3 looks at three neighbouring words, a filter of width 4 looks at four, and a filter of width 5 looks at five. A short phrase can therefore match one filter, instead of being split into single words. There is no GloVe on this network yet, and there is no batch normalisation yet.

The next slide adds batch normalisation and nothing else. The slide after that replaces these learned embeddings with GloVe.

[Slide 8. Batch normalisation does not move the CNN.]

The network is the same one we just scored. The filters are still widths 3, 4, and 5. Dropout is still 0.2. The test files are the same. The only change is that batch normalisation is added.

Batch normalisation rescales the values inside each training batch, so the next layer sees them on a steadier range. On the left, without batch normalisation, test macro F1 is 0.766. That is the scratch CNN, the baseline from the previous slide. On the right, with batch normalisation, the score moves from 0.766 to 0.766. The change is plus 0.000. There is no improvement.

The tweets average 13.0 tokens, so each one is short. Batch normalisation does not recover a phrase that the filters missed. The baseline we carry into transfer learning therefore stays 0.766.

[Slide 9. Transfer learning, then pruning.]

The convolutional network is still the same, and dropout is still 0.2. Each card is compared with the scratch CNN at 0.766.

The first card is that scratch network. The embeddings were learned from the tweets, and the test macro F1 is 0.766. That card is the baseline.

The second card is frozen GloVe. GloVe is pronounced like the word glove. It is a table of word vectors that was already trained on Twitter text. Frozen means we start from those vectors and we do not update them while the rest of the network trains. The score moves from 0.766 to 0.793. That is a gain of 0.027. The vectors stay fixed.

The third card fine-tunes the same GloVe vectors, so they can adapt to this sentiment sample. The score moves from 0.766 to 0.800. That is a gain of 0.034, and it is the largest gain on the text CNN. It still finishes below IDF with L2 logistic regression, which scored 0.806. Transfer makes the network competitive. It does not replace the sparse model.

Along the bottom is pruning, done after that training, with no retraining. The smallest weights are removed and the network is scored again. Everything here is compared with 0.800, the fine-tuned score. Removing 20 percent leaves the score at 0.800, a change of plus 0.000. Removing 50 percent reaches 0.802, a gain of 0.002. Removing 80 percent falls from 0.800 to 0.780, a loss of 0.020. Half of the weights can be removed. An 80 percent cut cannot.
