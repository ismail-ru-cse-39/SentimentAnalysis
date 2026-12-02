# Reading note — leaf slides 10, 11, and 12

Read the paragraphs. Skip any line in brackets. That line only tells you to change the slide.

[Slide 10. Leaf classes, and where they come from.]

The collection was indicated by Libor Zachoval. There are four classes, and the label is fixed before any model is trained.

Wilting comes from soybean field plots on Zenodo. Experts mark each plot from 0, the least wilt, to 4, the most wilt. We keep levels 2, 3, and 4. The label is in the annotation file, not the file name. The licence is CC BY 4.0, so the authors are credited.

Healthy, Yellowing, and Damaged come from PlantVillage, under CC BY-SA 3.0. Healthy means the label contains healthy. Yellowing means it contains yellow. Damaged is bacterial spot, early blight, late blight, leaf mold, septoria, and spider mites.

ImageNet photographs are not downloaded. We use only the published weight checkpoints, the saved parameters of networks that were already trained.

[Slide 11. The split is fixed, then the network.]

The split uses seed 42 and is drawn before augmentation, so the same photograph cannot land in both training and test.

Each class is capped at 700, then split 70, 15, and 15: 490 training, 105 validation, and 105 test. The held-out test set is 420 images. Validation is where a setting is chosen. The test set is scored once.

Augmentation is training only: flips, rotation up to 20 degrees, and a mild colour change. Validation and test images are left unchanged. Every image is resized to 224 by 224.

The network on the right is held fixed for the next comparison. Each block is convolution, batch norm, the hidden activation, and max-pooling, with channels 32, 64, 128, and 256. Then global average pooling, dropout 0.4, a linear layer of 128, and four logits. A logit is the raw score for one class. The pretrained trunks stay frozen, because full fine-tuning did not fit in memory. The next slide changes only the hidden activation.

[Slide 12. Hidden activation: ReLU against sigmoid.]

The custom CNN stays the same: 4 blocks, batch size 32, and 5 epochs. Only the hidden activation changes.

Sigmoid reaches validation macro F1 0.763. This is the validation score, not the public test. Sigmoid squashes every channel into a small range, between 0 and 1. ReLU reaches 0.943. The change is plus 0.180, the largest gain in the project, because ReLU leaves a large positive signal large. We keep ReLU.

Softmax is not part of that comparison. It is the four-class output. Cross-entropy turns the four logits into probabilities, and the predicted class is the largest of them.
