"""Build the 8-slide Practical Machine Learning presentation."""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

NAVY = RGBColor(0x0E, 0x2A, 0x47)
TEAL = RGBColor(0x1A, 0x6B, 0x7A)
INK = RGBColor(0x1A, 0x23, 0x32)
MUTED = RGBColor(0x5C, 0x6B, 0x7A)
PAPER = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDE, 0xE8)
GAIN = RGBColor(0x1E, 0x6B, 0x4F)
LOSS = RGBColor(0xA3, 0x3B, 0x3B)
SOFT = RGBColor(0xE7, 0xF0, 0xF2)
AMBER = RGBColor(0x8A, 0x5A, 0x12)

W = Inches(13.333)
H = Inches(7.5)


def set_run(run, size, bold, color, font="Calibri"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_text(slide, left, top, width, height, text, size=18, bold=False,
             color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    try:
        frame._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor])
    except Exception:
        pass
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        p.space_after = Pt(0)
        p.space_before = Pt(0)
        run = p.add_run()
        run.text = line
        set_run(run, size, bold, color)
    return box


def rect(slide, left, top, width, height, fill, line_color=None):
    shape = slide.shapes.add_shape(1, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    return shape


def background(slide):
    rect(slide, 0, 0, W, H, PAPER)
    rect(slide, 0, 0, Inches(0.12), H, NAVY)


def footer(slide, number):
    add_text(slide, Inches(0.48), Inches(7.12), Inches(8), Inches(0.28),
             "Practical Machine Learning  ·  SETU", 12, False, MUTED)
    add_text(slide, Inches(11.4), Inches(7.12), Inches(1.4), Inches(0.28),
             f"{number}  /  8", 12, False, MUTED, PP_ALIGN.RIGHT)


def title(slide, text):
    add_text(slide, Inches(0.48), Inches(0.28), Inches(12.3), Inches(0.55),
             text, 28, True, NAVY)


def notes(slide, text):
    frame = slide.notes_slide.notes_text_frame
    frame.text = text


def shade_cell(cell, color):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    solid = tc_pr.makeelement(qn("a:solidFill"), {})
    srgb = solid.makeelement(qn("a:srgbClr"), {"val": f"{color[0]:02X}{color[1]:02X}{color[2]:02X}"})
    solid.append(srgb)
    tc_pr.append(solid)


def write_cell(cell, text, size=14, bold=False, color=INK, fill=None, align=PP_ALIGN.LEFT):
    cell.text = ""
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.1)
    cell.margin_right = Inches(0.08)
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size, bold, color)
    if fill is not None:
        shade_cell(cell, fill)


def add_table(slide, left, top, width, height, headers, rows, col_widths, highlight=None):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height)
    table = table_shape.table
    for i, w in enumerate(col_widths):
        table.columns[i].width = w
    for j, header in enumerate(headers):
        write_cell(table.cell(0, j), header, 13, True, WHITE, (0x0E, 0x2A, 0x47), PP_ALIGN.LEFT)
    for r, row in enumerate(rows):
        bg = (0xE7, 0xF0, 0xF2) if highlight == r else ((0xFF, 0xFF, 0xFF) if r % 2 == 0 else (0xF4, 0xF7, 0xFB))
        weight = highlight == r
        for c, value in enumerate(row):
            write_cell(table.cell(r + 1, c), value, 14, weight or c == 0, INK if not weight else TEAL, bg)
    return table


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    prs.core_properties.title = "Text Sentiment and Leaf-Condition Classification"
    prs.core_properties.subject = "Practical Machine Learning continuous assessment"
    blank = prs.slide_layouts[6]

    # 1. Title
    s = prs.slides.add_slide(blank)
    background(s)
    rect(s, Inches(0.48), Inches(1.35), Inches(2.1), Inches(0.08), TEAL)
    add_text(s, Inches(0.48), Inches(1.6), Inches(12), Inches(1.5),
             "Text sentiment and\nleaf-condition classification", 40, True, NAVY)
    add_text(s, Inches(0.48), Inches(3.4), Inches(10), Inches(0.7),
             "Two controlled comparisons. One factor changes at a time.\nValidation chooses the setting. The test set is scored once.",
             20, False, INK)
    rect(s, Inches(0.48), Inches(4.55), Inches(5.7), Inches(1.35), WHITE, LINE)
    rect(s, Inches(6.4), Inches(4.55), Inches(6.3), Inches(1.35), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(4.7), Inches(5.2), Inches(0.35), "SENTIMENT  ·  1,998 TEST TWEETS", 12, True, TEAL)
    add_text(s, Inches(0.7), Inches(5.05), Inches(5.2), Inches(0.6), "IDF + L2 logistic regression\nmacro F1  0.806", 22, True, NAVY)
    add_text(s, Inches(6.62), Inches(4.7), Inches(5.8), Inches(0.35), "LEAVES  ·  420 HELD-OUT IMAGES", 12, True, TEAL)
    add_text(s, Inches(6.62), Inches(5.05), Inches(5.8), Inches(0.6), "EfficientNet-B0, frozen trunk\nmacro F1  0.932", 22, True, NAVY)
    add_text(s, Inches(0.48), Inches(6.2), Inches(12), Inches(0.6),
             "Md Ismail Hossain  ·  C00328703\nA.S.S.M.Q-E-Elahy  ·  C00329379\nMSc Applied AI, South East Technological University", 16, False, MUTED)
    notes(s, (
        "Open by naming the two tasks and the rule, not the architecture list. "
        "Say: we compared sentiment on tweets and leaf condition on photographs. "
        "Every number in this talk was measured after the setting had already been chosen. "
        "The two headline scores are IDF with L2 logistic regression at macro F1 0.806 on 1,998 test tweets, "
        "and EfficientNet-B0 at 0.932 on 420 held-out leaf images. "
        "The names on the slide are Md Ismail Hossain and A.S.S.M.Q-E-Elahy. About 20 seconds. "
        "If asked why these two numbers: they are the test scores after validation had already chosen the setting. "
        "The sentiment improvement worth defending is fine-tuned GloVe, plus 0.034, and it still trails IDF. "
        "The leaf improvement worth defending is ReLU rather than sigmoid, plus 0.180 on validation."
    ))

    # 2. Rule
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "The comparison is the result")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12), Inches(0.4),
             "A later gap is only meaningful if one factor changed and the test data stayed unseen.",
             16, False, MUTED)
    cards = [
        ("1", "One factor", "Representation, classifier, activation, depth, or batch size. Never several at once."),
        ("2", "Validation first", "C, alpha, dropout, depth, and batch size are chosen on the validation split."),
        ("3", "Test once", "Sentiment: the full test files. Leaves: the held-out 15 percent. No retuning after that score."),
        ("4", "Seed 42", "The same split for every model. Training, validation, and test never mix."),
    ]
    for i, (n, head, body) in enumerate(cards):
        x = Inches(0.48 + (i % 4) * 3.15)
        y = Inches(1.6)
        rect(s, x, y, Inches(3.0), Inches(2.35), WHITE, LINE)
        add_text(s, x + Inches(0.18), y + Inches(0.18), Inches(2.6), Inches(0.4), n, 22, True, TEAL)
        add_text(s, x + Inches(0.18), y + Inches(0.65), Inches(2.6), Inches(0.4), head, 18, True, NAVY)
        add_text(s, x + Inches(0.18), y + Inches(1.15), Inches(2.6), Inches(0.95), body, 14, False, INK)
    rect(s, Inches(0.48), Inches(4.2), Inches(6.05), Inches(2.55), WHITE, LINE)
    rect(s, Inches(6.75), Inches(4.2), Inches(6.05), Inches(2.55), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(4.38), Inches(5.6), Inches(0.3), "TWEETS", 13, True, TEAL)
    add_text(s, Inches(0.7), Inches(4.75), Inches(5.6), Inches(1.75),
             "Module-supplied Twitter corpus.\n50,000 per class for training and tuning.\n10,000 tweets choose the settings.\nTest files: 1,000 positive and 998 negative.\nMean length 13.0 tokens in sample and test.",
             15, False, INK)
    add_text(s, Inches(6.97), Inches(4.38), Inches(5.6), Inches(0.3), "LEAVES", 13, True, TEAL)
    add_text(s, Inches(6.97), Inches(4.75), Inches(5.6), Inches(1.75),
             "Collection indicated by Libor Zachoval.\n700 images per class, then 70 / 15 / 15.\nTest: 105 images in each of 4 classes.\nAugmentation is training only.\nCamera Module photos scored separately.",
             15, False, INK)
    footer(s, 2)
    notes(s, (
        "This slide is the method. Do not rush it. Say that a tweet can turn on a phrase such as not bad, "
        "and a leaf has four different decisions: healthy, yellowing, wilting, or damaged. "
        "Then the rule: one factor, validation first, test once, seed 42. "
        "Give the sample sizes. Sentiment training pool is 399,000 per class; we drew 50,000 per class. "
        "Ten thousand tweets are validation only. The reported score uses every test tweet, 1,998. "
        "Leaves are capped at 700 per class and split before augmentation. "
        "Say explicitly that the 420 test images are downloaded images. "
        "The Raspberry Pi Camera Module photographs are a separate set: 13 photographs, scored with no retraining. "
        "They are not used to choose a setting. About 40 seconds. "
        "If asked why one factor at a time: a gap can then be attributed to that factor. "
        "The impact is a fair comparison. It is not, by itself, a higher score."
    ))

    # 3. Sentiment representations
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Sentiment: the representation family matters")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12), Inches(0.35),
             "Classifier fixed as L2 logistic regression. Sparse features are unigrams and bigrams, at most 20,000.",
             16, False, MUTED)
    add_table(
        s, Inches(0.48), Inches(1.5), Inches(7.3), Inches(3.7),
        ["Representation", "Accuracy", "Macro F1"],
        [
            ["Bag-of-words", "0.799", "0.799"],
            ["Term frequency", "0.800", "0.800"],
            ["IDF", "0.806", "0.806"],
            ["TF–IDF", "0.801", "0.801"],
            ["Word2Vec mean", "0.746", "0.746"],
            ["GloVe mean", "0.746", "0.746"],
        ],
        [Inches(3.1), Inches(2.1), Inches(2.1)],
        highlight=2,
    )
    rect(s, Inches(8.05), Inches(1.5), Inches(4.75), Inches(1.7), WHITE, LINE)
    add_text(s, Inches(8.25), Inches(1.65), Inches(4.4), Inches(0.3), "INSIDE NOISE", 12, True, TEAL)
    add_text(s, Inches(8.25), Inches(2.0), Inches(4.4), Inches(1.0),
             "The four sparse weightings differ by 0.007. On 1,998 tweets the standard error is about 0.009.",
             15, False, INK)
    rect(s, Inches(8.05), Inches(3.4), Inches(4.75), Inches(1.8), WHITE, LINE)
    add_text(s, Inches(8.25), Inches(3.55), Inches(4.4), Inches(0.3), "STOPWORDS KEPT", 12, True, AMBER)
    add_text(s, Inches(8.25), Inches(3.95), Inches(4.4), Inches(1.05),
             "Removing them drops macro F1 from 0.801 to 0.759. Negation is removed with them.",
             15, False, INK)
    add_text(s, Inches(0.48), Inches(5.45), Inches(12.3), Inches(1.3),
             "Mean embeddings score 0.746 because averaging not with bad deletes the phrase a bigram can store.\n"
             "Cleaning itself changes little. The decision that matters is to keep stopwords.",
             16, False, INK)
    footer(s, 3)
    notes(s, (
        "Point at the highlighted IDF row. Say the classifier is locked, so this table is only the representation. "
        "Bag-of-words, term frequency, IDF, and TF-IDF land between 0.799 and 0.806. "
        "Do not claim IDF is significantly better. Say the gap of 0.007 is inside a binomial standard error of about 0.009. "
        "Then contrast the family: mean Word2Vec and mean GloVe are both 0.746. "
        "Explain why in one sentence: a mean vector adds not and bad together, and a bigram can keep not bad as one feature. "
        "The stopword card is the preprocessing result. Full cleaning stays near 0.801. Deleting stopwords falls to 0.759, a loss of 0.043, because words such as not are removed. About 45 seconds. "
        "Why IDF: with the classifier locked, it is the highest measured weighting, 0.806. "
        "The gain over bag-of-words is 0.007 and is inside noise, so the family is the result, not the weighting. "
        "Why the embeddings lose: a mean vector adds not and bad together. The impact is 0.746, a loss of 0.060."
    ))

    # 4. Sentiment strategies
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Sentiment: what each strategy changed")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12), Inches(0.35),
             "Same TF–IDF matrix for the linear models and the ReLU network. The CNN then changes one component.",
             16, False, MUTED)
    add_table(
        s, Inches(0.48), Inches(1.45), Inches(8.15), Inches(4.55),
        ["Strategy", "Before", "After", "Change"],
        [
            ["L1 rather than L2, C = 1", "0.801", "0.804", "+0.003"],
            ["ReLU network rather than L2", "0.801", "0.801", "0.000"],
            ["Naive Bayes rather than L2", "0.801", "0.774", "−0.027"],
            ["Batch normalisation on the CNN", "0.766", "0.766", "0.000"],
            ["Frozen GloVe on the CNN", "0.766", "0.793", "+0.027"],
            ["Fine-tuned GloVe on the CNN", "0.766", "0.800", "+0.034"],
            ["Prune 80% of the ReLU network", "0.801", "0.803", "+0.002"],
            ["Prune 80% of the fine-tuned CNN", "0.800", "0.780", "−0.020"],
        ],
        [Inches(3.7), Inches(1.35), Inches(1.35), Inches(1.75)],
        highlight=5,
    )
    rect(s, Inches(8.85), Inches(1.45), Inches(3.95), Inches(4.55), NAVY)
    add_text(s, Inches(9.1), Inches(1.7), Inches(3.5), Inches(0.8), "The gain that\nmatters", 22, True, WHITE)
    add_text(s, Inches(9.1), Inches(2.8), Inches(3.5), Inches(2.8),
             "Fine-tuned GloVe lifts the text CNN from 0.766 to 0.800.\n\n"
             "It still does not pass IDF at 0.806.\n\n"
             "L1 keeps 4,555 of 20,000 weights and does not lose the score.",
             15, False, WHITE)
    footer(s, 4)
    notes(s, (
        "Read the table from the decision, not from the top. "
        "With TF-IDF fixed, L2 logistic regression is 0.801 at C equals 1. Both L1 and L2 peak on validation at C equals 1. "
        "L1 is 0.804 and keeps 4,555 of 20,000 weights, so most input features can be deleted. "
        "Naive Bayes at alpha 0.5 is 0.774. The ReLU network, 128 hidden units and dropout 0.5, is 0.801. "
        "Its validation score only moves from 0.790 to 0.793 across the dropout grid, so the extra non-linearity does not beat a linear model. "
        "The CNN selects dropout 0.2. Validation macro F1 is 0.749 at dropout 0 and 0.2, and 0.739 at 0.5. "
        "Test score is 0.766 from scratch and 0.766 with batch normalisation. Batch norm adds nothing on these short tweets. "
        "Frozen GloVe reaches 0.793. Fine-tuning reaches 0.800. That is the sentiment gain. "
        "Pruning is after training, with no retraining. The ReLU network stays at 0.803 after 80 percent of its weights are removed. "
        "The fine-tuned CNN stays at 0.800 through 20 percent, 0.802 at 50 percent, and falls to 0.780 at 80 percent. About 50 seconds. "
        "The improvement to defend on this slide is fine-tuned GloVe, plus 0.034, from 0.766 to 0.800. It still does not pass IDF. "
        "L1 gains 0.003 and keeps 4,555 of 20,000 weights. Pruning the ReLU network gains 0.002 at an 80 percent cut. "
        "Batch norm does not change 0.766. Naive Bayes loses 0.027. The ReLU network ties L2 at 0.801."
    ))

    # 5. Leaf setup
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Leaves: one split, two kinds of model")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.2), Inches(0.4),
             "Healthy, Yellowing, Wilting, Damaged. The collection was indicated by Libor Zachoval.",
             16, False, MUTED)
    blocks = [
        ("Wilting", "Zenodo soybean field plots.\nExpert levels 2, 3, and 4 only.\nLicence CC BY 4.0."),
        ("Other three classes", "PlantVillage: healthy, yellow,\nand six damage labels.\nLicence CC BY-SA 3.0."),
        ("Custom CNN", "Trained from scratch.\nConv, batch norm, ReLU, pool.\nDepth, batch, and epochs tuned."),
        ("Pretrained models", "VGG16, ResNet50, MobileNetV2,\nEfficientNet-B0. ImageNet trunk\nfrozen. Only the new head trains."),
    ]
    for i, (head, body) in enumerate(blocks):
        x = Inches(0.48 + (i % 2) * 6.4)
        y = Inches(1.55 + (i // 2) * 2.15)
        rect(s, x, y, Inches(6.15), Inches(2.0), WHITE, LINE)
        rect(s, x, y, Inches(0.1), Inches(2.0), TEAL)
        add_text(s, x + Inches(0.32), y + Inches(0.2), Inches(5.6), Inches(0.4), head, 18, True, NAVY)
        add_text(s, x + Inches(0.32), y + Inches(0.7), Inches(5.6), Inches(1.1), body, 15, False, INK)
    add_text(s, Inches(0.48), Inches(5.95), Inches(12.3), Inches(0.9),
             "Full fine-tuning did not fit in memory, so these pretrained scores are frozen-trunk scores.\n"
             "Softmax is the four-class output. It is not a hidden activation. ReLU won that comparison against sigmoid.",
             16, False, INK)
    footer(s, 5)
    notes(s, (
        "Name the source before the models. The leaf collection was indicated by Libor Zachoval. "
        "Wilting uses the Zenodo soybean record, Study of Leaf Wilt in Soybean Plants, CC BY 4.0. "
        "The annotation runs from 0 to 4. We keep levels 2, 3, and 4 only, so the class is actually wilting. "
        "Healthy, yellowing, and damaged come from PlantVillage under CC BY-SA 3.0. "
        "Hughes and Salathé state that an algorithm trained on those images falls under the same licence. "
        "ImageNet photographs are not downloaded. We use the published weight checkpoints. "
        "The required comparison is a custom CNN against a pretrained model such as ResNet. ResNet50 is that model. "
        "VGG16, MobileNetV2, and EfficientNet-B0 are extra models on the same split. "
        "Be precise: we did not fine-tune the trunks. Full fine-tuning did not fit in the available memory. "
        "The trunk stays frozen, in evaluation mode, and only the new four-class layer is trained for 6 epochs. "
        "Softmax is applied by the loss to the four logits. It is the output, not an alternative to ReLU in the hidden layers. About 45 seconds. "
        "Why the trunk is frozen: full fine-tuning did not fit in memory, so these scores are head-training scores. "
        "Why levels 2 to 4: the class is then leaves the experts marked as wilted, not a healthy plot."
    ))

    # 6. Leaf results
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Leaves: tuning gains, then one test score")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12), Inches(0.35),
             "Left: validation macro F1, used to choose the custom CNN. Right: the test set, scored once.",
             16, False, MUTED)
    add_table(
        s, Inches(0.48), Inches(1.5), Inches(6.15), Inches(3.55),
        ["Custom CNN choice", "Before", "After"],
        [
            ["ReLU rather than sigmoid", "0.763", "0.943"],
            ["4 blocks rather than 2", "0.876", "0.943"],
            ["Batch 32 rather than 16", "0.913", "0.943"],
            ["Keep epoch 10", "0.875", "0.952"],
        ],
        [Inches(3.15), Inches(1.5), Inches(1.5)],
        highlight=0,
    )
    add_table(
        s, Inches(6.9), Inches(1.5), Inches(5.9), Inches(4.15),
        ["Test model", "Macro F1"],
        [
            ["EfficientNet-B0, frozen", "0.932"],
            ["Custom CNN, from scratch", "0.930"],
            ["MobileNetV2, frozen", "0.911"],
            ["VGG16, frozen", "0.898"],
            ["ResNet50, frozen", "0.895"],
        ],
        [Inches(4.0), Inches(1.9)],
        highlight=0,
    )
    add_text(s, Inches(0.48), Inches(5.85), Inches(6.2), Inches(1.0),
             "Batch 64 scores 0.928, so 32 is the peak, not “larger is better.” Three blocks score 0.918.",
             15, False, INK)
    footer(s, 6)
    notes(s, (
        "Separate the two columns with your hand. The left column was not allowed to see the test images. "
        "Sigmoid reaches validation macro F1 0.763. ReLU reaches 0.943. That is the largest gain in the project, plus 0.180. "
        "Two blocks score 0.876, three score 0.918, four score 0.943. "
        "Batch 16 is 0.913, batch 32 is 0.943, batch 64 is 0.928. Say that 64 is worse than 32, so we did not just pick the largest batch. "
        "The chosen network is then trained for 10 epochs. Epoch 1 is 0.875. The best epoch is epoch 10, at 0.952. "
        "Only then do we score the 420 test images. EfficientNet-B0 is 0.932. The custom CNN is 0.930. "
        "MobileNetV2 is 0.911, VGG16 is 0.898, ResNet50 is 0.895. "
        "The sentence to land: a network trained from scratch on these leaves matches the best frozen ImageNet head. "
        "Do not call the pretrained numbers full fine-tuning. About 45 seconds. "
        "The validation improvements are ReLU plus 0.180, four blocks plus 0.067, batch 32 plus 0.030, and epoch 10 plus 0.077. "
        "The test impact is a near tie: EfficientNet-B0 0.932 and the custom CNN 0.930. Batch 64 is worse than batch 32, so larger was not better."
    ))

    # 7. Errors
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Where the score stops meaning success")
    rect(s, Inches(0.48), Inches(1.2), Inches(6.15), Inches(5.5), WHITE, LINE)
    rect(s, Inches(6.85), Inches(1.2), Inches(5.95), Inches(5.5), WHITE, LINE)
    add_text(s, Inches(0.72), Inches(1.4), Inches(5.7), Inches(0.35), "TWEETS", 13, True, TEAL)
    add_text(s, Inches(0.72), Inches(1.85), Inches(5.7), Inches(4.5),
             "Best model, IDF: 196 negative tweets\ncalled positive, 192 the other way.\n\n"
             "On 487 tweets with a negation word:\nTF 0.797, IDF 0.791.\nMean embeddings fall to 0.717.\nFine-tuned CNN reaches 0.780.\n\n"
             "Some gold labels disagree with the\nsentence. The best model is already\nat 0.806. A larger network does not\nremove that label noise.",
             16, False, INK)
    add_text(s, Inches(7.1), Inches(1.4), Inches(5.5), Inches(0.35), "LEAVES", 13, True, TEAL)
    add_text(s, Inches(7.1), Inches(1.85), Inches(5.5), Inches(4.5),
             "On the 420 downloaded images, every\nmodel scores class F1 1.000 on Wilting.\nThe field photographs do not look like\nthe PlantVillage leaves.\n\n"
             "EfficientNet-B0: Damaged 0.872,\nHealthy 0.904, Yellowing 0.951.\n\n"
             "On 13 Camera Module photographs\nevery model misses Wilting.\nThat one miss holds the average\ndown. The other photographs\nsit higher.",
             15, False, INK)
    footer(s, 7)
    notes(s, (
        "This is the slide that shows you understand the numbers. "
        "On sentiment, the best model is balanced, 196 one way and 192 the other. It is not ignoring one class. "
        "The negation slice has 487 test tweets. Sparse models stay near 0.79 accuracy. Mean Word2Vec and mean GloVe fall to 0.717. "
        "The scratch CNN scores 0.737 on that slice. The fine-tuned GloVe CNN scores 0.780. "
        "Word order helps only after the embedding already carries sentiment. "
        "Then say that several gold labels disagree with the visible sentence: a complaint that contains a positive phrase, or a positive tweet that opens with a negation. "
        "That label noise is a ceiling. "
        "On leaves, do not celebrate Wilting. Every model scores F1 1.000, including the weaker ones. "
        "The soybean plots are outdoor field photographs and PlantVillage leaves are on a plain background. "
        "A model can detect the kind of photograph. The remaining mistakes are inside PlantVillage, above all Damaged. "
        "EfficientNet Damaged F1 is 0.872, Healthy 0.904, Yellowing 0.951. ResNet50 recalls only 0.695 of Damaged. "
        "Then the camera photographs. On 13 Raspberry Pi Camera Module photographs, no retraining, every model misses the one Wilting photograph. "
        "That miss is what holds the average down. MobileNetV2 macro F1 is 0.619 and EfficientNet-B0 is 0.264. "
        "The same predictions on the other photographs sit higher, from 0.413 to 1.000. Say that as the reason for the low average, not as a second result. About 50 seconds. "
        "Why this matters: the public Wilting score of 1.000 was the photograph style, and the camera set is where that shows. "
        "EfficientNet-B0 led the 420 images and is weakest on the camera, at 0.264. MobileNetV2 leads the camera, at 0.619. There is no improvement from the public model on this sensor."
    ))

    # 8. Close
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "What we would defend")
    findings = [
        ("01", "Sparse tweets", "IDF with L2 logistic regression, macro F1 0.806. The embedding family is the loss, not the weighting inside it."),
        ("02", "Transfer, then a limit", "GloVe lifts the text CNN to 0.800. It still does not pass IDF. Most of the fitted neural weights can be removed."),
        ("03", "Public leaves, then the camera", "EfficientNet-B0 is 0.932 on 420 downloaded images and 0.264 on the 13 camera photographs. MobileNetV2 leads that set, at 0.619."),
    ]
    for i, (n, head, body) in enumerate(findings):
        y = Inches(1.05 + i * 1.05)
        rect(s, Inches(0.48), y, Inches(12.35), Inches(0.96), WHITE, LINE)
        add_text(s, Inches(0.68), y + Inches(0.16), Inches(0.7), Inches(0.6), n, 20, True, TEAL)
        add_text(s, Inches(1.5), y + Inches(0.08), Inches(11.0), Inches(0.32), head, 16, True, NAVY)
        add_text(s, Inches(1.5), y + Inches(0.42), Inches(11.0), Inches(0.46), body, 14, False, INK)
    add_text(s, Inches(0.48), Inches(4.22), Inches(6.4), Inches(0.32),
             "13 Camera Module photographs, no retraining.",
             14, False, MUTED)
    add_table(
        s, Inches(0.48), Inches(4.58), Inches(6.4), Inches(2.35),
        ["Model", "Accuracy", "Macro F1"],
        [
            ["Custom CNN", "0.462", "0.500"],
            ["VGG16, frozen", "0.385", "0.371"],
            ["ResNet50, frozen", "0.462", "0.452"],
            ["MobileNetV2, frozen", "0.923", "0.619"],
            ["EfficientNet-B0, frozen", "0.385", "0.264"],
        ],
        [Inches(3.1), Inches(1.65), Inches(1.65)],
        highlight=3,
    )
    rect(s, Inches(7.15), Inches(4.58), Inches(5.7), Inches(2.35), WHITE, LINE)
    add_text(s, Inches(7.35), Inches(4.72), Inches(5.3), Inches(0.3), "NEXT", 13, True, TEAL)
    add_text(s, Inches(7.35), Inches(5.08), Inches(5.3), Inches(1.7),
             "More Raspberry Pi photographs, several of each class, under more than one light and background.\n\n"
             "Fine-tune the saved checkpoints on the new training images only. Score a held-out camera set once, per class.",
             14, False, INK)
    footer(s, 8)
    notes(s, (
        "Close on three sentences you can say without the slides. "
        "First, for this Twitter sample the representation family matters and the weighting inside it does not. A linear model on n-grams is enough. "
        "Second, transfer learning is useful as an initialisation. It does not justify replacing the sparse classifier, and most of the fitted neural weights can be removed. "
        "Third, the downloaded leaf test is a near tie, but the camera set is not. "
        "On 13 Raspberry Pi Camera Module photographs, macro F1 runs from 0.264 for EfficientNet-B0 to 0.619 for MobileNetV2. "
        "Every model misses the one Wilting photograph, and that miss holds the average down. "
        "Close with the next measurement: a larger Raspberry Pi collection, several photographs of each class, fine-tuned from the saved checkpoints on new training images only, then scored once on a held-out camera set, per class. "
        "The 13 photographs already scored stay out of that update. "
        "Stop. Ask for questions. About 40 seconds. The whole talk stays inside five minutes. "
        "If asked what improved: on text, fine-tuned GloVe, plus 0.034, still below IDF. On leaves, ReLU, plus 0.180 on validation, then a test tie at 0.932 and 0.930. "
        "The camera set did not improve those models. The next collection is how that gap will be trained, on new images only."
    ))

    out = "/Users/ismailhossain/Desktop/SETU_Study/PracticalMachineLearning/projects/jointProject/SentimentAnalysis/presentation/PML_presentation.pptx"
    prs.save(out)
    print(out)


if __name__ == "__main__":
    build()
