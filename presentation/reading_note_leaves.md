# Reading note — leaf slides 10, 11, and 12

Read the paragraphs. Do not read a line that starts with a bracket. That line only tells you when to change the slide.

Reading these three slides aloud takes about four minutes.

[Slide 10. Leaf classes, and where they come from.]

The leaf collection was indicated by Libor Zachoval. There are four classes, and the label is fixed before training.

Wilting is soybean plots from Zenodo. Experts score wilt from 0 to 4, and we keep levels 2, 3, and 4. The label is in the annotation file, not the file name. The licence is CC BY 4.0, so the authors are credited.

Healthy, Yellowing, and Damaged come from PlantVillage, under CC BY-SA 3.0. Healthy means the label contains “healthy,” and Yellowing means it contains “yellow.” Damaged joins bacterial spot, early blight, late blight, leaf mold, septoria, and spider mites.

ImageNet photographs are not downloaded. We use only the published weight checkpoints.

[Slide 11. The split is fixed, then the network.]

The split uses seed 42, and it is drawn before any augmentation. That is so the same photograph cannot land in two sets. If a training image were also in the test set, the score would no longer be a fair test.

Each class is capped at 700 images. Of those, 70 percent go to training, 15 percent to validation, and 15 percent to test. In counts, that is 490 training images, 105 validation images, and 105 test images in each class. Across the four classes, the held-out test set is 420 images. Validation is where a setting is chosen. The test set is scored once, after that choice.

Augmentation is applied to the training images only. Those images are flipped, rotated by up to 20 degrees, and given a mild colour change, so the network sees the same leaf under a small change of direction and light. Validation images and test images are not augmented. Every image is resized to 224 by 224, which is the input size these networks take.

The network on the right is the one the next comparison holds fixed. Each block is a convolution, then batch normalisation, then the hidden activation, then max-pooling. The channel counts run 32, then 64, then 128, then 256, so each later block has more feature maps. After the blocks, global average pooling reduces each map to a single number. Dropout of 0.4 follows, then a linear layer of 128 units, then four logits. A logit is the score for one class, before it is turned into a probability. There is one logit for each of the four classes.

The pretrained models on this same split keep the ImageNet trunk frozen. Full fine-tuning of that trunk did not fit in the memory we had, so only the new four-class layer is trained.

The next slide keeps four blocks, a batch size of 32, and five epochs. The only thing it changes is the hidden activation.

[Slide 12. Hidden activation: ReLU against sigmoid.]

This comparison uses the same custom CNN. It has four convolution blocks, a batch size of 32, and five epochs. The depth, the batch size, and the number of epochs do not change. The only change is the hidden activation, the function applied inside each block.

On the left, sigmoid reaches a validation macro F1 of 0.763. This number is from validation. It is not the public test score. Sigmoid squashes every channel into a small range, between 0 and 1, so a strong signal is compressed toward the same region as a weak one.

On the right, ReLU reaches 0.943. The change, from 0.763 to 0.943, is plus 0.180. That is the largest gain in the project. ReLU leaves a large positive signal large, and it sets negative values to zero. The hidden activation we keep is ReLU.

The card on the far right was not part of that comparison. Softmax is the four-class output, not a hidden activation. The training loss is cross-entropy, and cross-entropy applies a log-softmax to the four logits. That turns the four scores into probabilities, and the predicted class is the largest of them. Softmax is not placed between the convolution blocks, because that would squash the features the later layers still need.
