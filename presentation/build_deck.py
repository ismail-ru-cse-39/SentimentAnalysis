"""Build the Practical Machine Learning presentation."""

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

W = Emu(12192000)  # 13.333 in, the standard 16:9 slide
H = Emu(6858000)   # 7.5 in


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


SLIDES = 14


def footer(slide, number):
    add_text(slide, Inches(0.48), Inches(7.12), Inches(8), Inches(0.28),
             "Practical Machine Learning  ·  SETU", 12, False, MUTED)
    add_text(slide, Inches(11.2), Inches(7.12), Inches(1.6), Inches(0.28),
             f"{number}  /  {SLIDES}", 12, False, MUTED, PP_ALIGN.RIGHT)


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


def ensure_group_xfrm(slide):
    """Keynote rejects a slide whose root group has an empty grpSpPr."""
    group = slide.shapes._spTree.find(qn("p:grpSpPr"))
    if group is None or group.find(qn("a:xfrm")) is not None:
        return
    xfrm = group.makeelement(qn("a:xfrm"), {})
    for tag, attrs in (
        ("a:off", {"x": "0", "y": "0"}),
        ("a:ext", {"cx": "0", "cy": "0"}),
        ("a:chOff", {"x": "0", "y": "0"}),
        ("a:chExt", {"cx": "0", "cy": "0"}),
    ):
        xfrm.append(xfrm.makeelement(qn(tag), attrs))
    group.append(xfrm)


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    sld_sz = prs.element.find(qn("p:sldSz"))
    sld_sz.set("cx", "12192000")
    sld_sz.set("cy", "6858000")
    sld_sz.set("type", "screen16x9")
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

    # 4. Regularisation tuning
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Regularisation is tuned on validation")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "The representation stays TF–IDF. C is tried at 0.01, 0.1, 1, 4, and 10. The test set is not used to choose it.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.5), Inches(4.5), Inches(5.2), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(1.7), Inches(4.05), Inches(0.35), "WHAT C MEANS", 14, True, TEAL)
    add_text(s, Inches(0.7), Inches(2.2), Inches(4.05), Inches(4.1),
             "C is the inverse of the penalty.\n\n"
             "A smaller C punishes large weights more.\n\n"
             "A larger C lets the model fit the training tweets more tightly.\n\n"
             "On validation, both L1 and L2 are highest at C = 1.",
             16, False, INK)
    rect(s, Inches(5.2), Inches(1.5), Inches(3.85), Inches(5.2), WHITE, LINE)
    add_text(s, Inches(5.42), Inches(1.7), Inches(3.45), Inches(0.35), "L2  AT  C = 1", 14, True, TEAL)
    add_text(s, Inches(5.42), Inches(2.3), Inches(3.45), Inches(0.8), "0.801", 36, True, NAVY)
    add_text(s, Inches(5.42), Inches(3.3), Inches(3.45), Inches(2.8),
             "Test macro F1.\nValidation was 0.790.\nThis is the baseline for the next slide.",
             16, False, INK)
    rect(s, Inches(9.25), Inches(1.5), Inches(3.6), Inches(5.2), NAVY)
    add_text(s, Inches(9.45), Inches(1.7), Inches(3.2), Inches(0.35), "L1  AT  C = 1", 14, True, WHITE)
    add_text(s, Inches(9.45), Inches(2.2), Inches(3.2), Inches(0.75), "0.804", 36, True, WHITE)
    add_text(s, Inches(9.45), Inches(3.05), Inches(3.2), Inches(0.6), "+0.003", 28, True, WHITE)
    add_text(s, Inches(9.45), Inches(3.8), Inches(3.2), Inches(2.4),
             "Keeps 4,555 of 20,000 weights. Validation was 0.791.",
             16, False, WHITE)
    footer(s, 4)
    notes(s, (
        "The representation is now fixed as TF–IDF. This slide only tunes the regularisation. "
        "C is the inverse of the penalty. A smaller C punishes large weights more. A larger C lets the classifier fit the training tweets more tightly. "
        "We tried C at 0.01, 0.1, 1, 4, and 10, and the choice was made on the validation split. The test files were not used. "
        "Both penalties are highest on validation at C = 1. "
        "L2 reaches test macro F1 0.801. Its validation score was 0.790. "
        "L1 reaches 0.804, a gain of 0.003. Its validation score was 0.791. "
        "L1 drives most weights to zero, so only 4,555 of the 20,000 TF–IDF features survive."
    ))

    # 5. Four algorithms
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Same TF–IDF, four classifiers")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "Naive Bayes, L2, L1, and the ReLU network all read the same matrix. Each setting was already chosen on validation.",
             16, False, MUTED)
    add_table(
        s, Inches(0.48), Inches(1.55), Inches(12.35), Inches(3.6),
        ["Classifier", "Test macro F1", "Against L2"],
        [
            ["Naive Bayes, alpha 0.5", "0.774", "−0.027"],
            ["L2 logistic regression, C = 1", "0.801", "baseline"],
            ["L1 logistic regression, C = 1", "0.804", "+0.003"],
            ["ReLU network, dropout 0.5", "0.801", "+0.000"],
        ],
        [Inches(6.35), Inches(3.0), Inches(3.0)],
        highlight=2,
    )
    add_text(s, Inches(0.48), Inches(5.4), Inches(12.3), Inches(1.4),
             "Alpha was tried at 0.1, 0.5, and 1.0. Validation chose 0.5.\n"
             "L1 is the only gain on this slide, and the gain is 0.003. Naive Bayes is the loss.",
             16, False, INK)
    footer(s, 5)
    notes(s, (
        "Point at the highlighted L1 row. These four classifiers read the same TF–IDF matrix, so the difference is the algorithm. "
        "Naive Bayes was tuned on alpha. We tried 0.1, 0.5, and 1.0, and validation chose 0.5. "
        "Alpha is the smoothing. It stops a word that never appeared with one class from getting a probability of zero. "
        "The test macro F1 is 0.774, which is 0.027 below L2. "
        "L2 at C = 1 is 0.801. That is the baseline of this table. "
        "L1 at the same C is 0.804, a gain of 0.003, and it keeps 4,555 of 20,000 weights. "
        "The ReLU network, which the next slide tunes, scores 0.801. The change against L2 is zero."
    ))

    # 6. ANN tuning
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "The ReLU network is tuned, then ties L2")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "One hidden layer. Hidden size is 64 or 128. Dropout is 0.0, 0.2, or 0.5. The choice is made on validation.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.55), Inches(4.0), Inches(3.7), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(1.75), Inches(3.6), Inches(0.35), "VALIDATION RANGE", 14, True, TEAL)
    add_text(s, Inches(0.7), Inches(2.3), Inches(3.6), Inches(0.7), "0.790 → 0.793", 26, True, NAVY)
    add_text(s, Inches(0.7), Inches(3.15), Inches(3.6), Inches(0.6), "+0.003", 28, True, GAIN)
    add_text(s, Inches(0.7), Inches(3.9), Inches(3.6), Inches(1.0),
             "The whole grid sits in this range.",
             16, False, INK)
    rect(s, Inches(4.68), Inches(1.55), Inches(4.0), Inches(3.7), WHITE, LINE)
    add_text(s, Inches(4.9), Inches(1.75), Inches(3.6), Inches(0.35), "CHOSEN", 14, True, TEAL)
    add_text(s, Inches(4.9), Inches(2.3), Inches(3.6), Inches(1.5), "128 units\ndropout 0.5", 28, True, NAVY)
    add_text(s, Inches(4.9), Inches(4.0), Inches(3.6), Inches(0.9),
             "ReLU, then one output.",
             16, False, INK)
    rect(s, Inches(8.88), Inches(1.55), Inches(3.95), Inches(3.7), NAVY)
    add_text(s, Inches(9.08), Inches(1.75), Inches(3.55), Inches(0.35), "TEST", 14, True, WHITE)
    add_text(s, Inches(9.08), Inches(2.25), Inches(3.55), Inches(0.75), "0.801", 36, True, WHITE)
    add_text(s, Inches(9.08), Inches(3.15), Inches(3.55), Inches(0.55), "+0.000", 28, True, WHITE)
    add_text(s, Inches(9.08), Inches(3.85), Inches(3.55), Inches(1.1),
             "Tied with L2 at C = 1.",
             16, False, WHITE)
    add_text(s, Inches(0.48), Inches(5.5), Inches(12.3), Inches(1.3),
             "A non-linear hidden layer does not beat logistic regression on this TF–IDF matrix.\n"
             "The next slides leave TF–IDF and change the model to a text CNN.",
             16, False, INK)
    footer(s, 6)
    notes(s, (
        "This is the same ReLU network from the previous row, with the tuning shown. "
        "It has one hidden layer. The hidden size is tried at 64 and at 128. Dropout is tried at 0.0, 0.2, and 0.5. "
        "Across that grid, validation macro F1 only moves from 0.790 to 0.793. The change is 0.003. "
        "The setting we keep is 128 hidden units and dropout 0.5. The activation in the hidden layer is ReLU, and the network then has one output for the sentiment decision. "
        "On the test set the macro F1 is 0.801. That ties L2 logistic regression at C = 1. The change is zero. "
        "A non-linear hidden layer does not beat logistic regression on this TF–IDF matrix. "
        "The next slides leave this matrix and change the model to a text convolutional network."
    ))

    # 7. Scratch text CNN
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Text CNN: the starting network")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "Embeddings are learned from the tweets. Dropout is chosen on validation, then the test set is scored once.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.5), Inches(4.3), Inches(3.7), NAVY)
    add_text(s, Inches(0.72), Inches(1.7), Inches(3.85), Inches(0.35), "SCRATCH CNN", 15, True, WHITE)
    add_text(s, Inches(0.72), Inches(2.2), Inches(3.85), Inches(0.85), "0.766", 44, True, WHITE)
    add_text(s, Inches(0.72), Inches(3.2), Inches(3.85), Inches(1.6),
             "Test macro F1.\nThis is the baseline.\nEvery later change is compared with it.",
             16, False, WHITE)
    rect(s, Inches(5.0), Inches(1.5), Inches(7.85), Inches(3.7), WHITE, LINE)
    add_text(s, Inches(5.25), Inches(1.7), Inches(7.4), Inches(0.35), "WHAT IS HELD FIXED", 13, True, TEAL)
    add_text(s, Inches(5.25), Inches(2.15), Inches(7.4), Inches(2.8),
             "Filter widths 3, 4, and 5. A local phrase can match a filter.\n"
             "Dropout on validation: 0.749 at 0.0 and at 0.2. 0.739 at 0.5.\n"
             "Dropout 0.2 is kept. That is +0.010 over 0.5, on validation.\n"
             "No GloVe yet. No batch normalisation yet.",
             16, False, INK)
    add_text(s, Inches(0.48), Inches(5.4), Inches(12.3), Inches(1.4),
             "The next slide adds batch normalisation and nothing else.\n"
             "The slide after that replaces the learned embeddings with GloVe.",
             16, False, INK)
    footer(s, 7)
    notes(s, (
        "This slide is the text convolutional network before any of the later changes. "
        "On the left, the score is 0.766. That is test macro F1. Macro F1 averages the positive class and the negative class, so a strong score on one class cannot hide a weak score on the other. "
        "This 0.766 is the baseline. Every change on the next two slides is compared with this number. "
        "The embeddings are learned from the tweets. An embedding here is the vector the network uses for each word, and on this slide those vectors are learned from our own training tweets. There is no pretrained table yet. "
        "Dropout was chosen on the validation split, and only then was the test set scored. Dropout turns units off at random during training, so the network cannot rely on one unit. "
        "On validation, macro F1 is 0.749 at dropout 0.0, and it is also 0.749 at dropout 0.2. At dropout 0.5 it falls to 0.739. We keep 0.2. That is a gain of 0.010 over 0.5, and that gain is on validation, not on the test set. "
        "The filters have widths 3, 4, and 5. A filter of width 3 looks at three neighbouring words, a filter of width 4 looks at four, and a filter of width 5 looks at five. A short phrase can therefore match one filter, instead of being split into single words. "
        "There is no GloVe on this network yet, and there is no batch normalisation yet. "
        "The next slide adds batch normalisation and nothing else. The slide after that replaces these learned embeddings with GloVe."
    ))

    # 5. Batch norm
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Batch normalisation does not move the CNN")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "Same filters, widths 3, 4, and 5. Same dropout, 0.2. Only batch normalisation is added.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.55), Inches(6.05), Inches(3.35), WHITE, LINE)
    add_text(s, Inches(0.72), Inches(1.75), Inches(5.6), Inches(0.35), "WITHOUT BATCH NORM", 15, True, TEAL)
    add_text(s, Inches(0.72), Inches(2.25), Inches(5.6), Inches(0.8), "0.766", 40, True, NAVY)
    add_text(s, Inches(0.72), Inches(3.2), Inches(5.6), Inches(1.3),
             "Scratch CNN. Test macro F1.\nThe baseline from the previous slide.",
             16, False, INK)
    rect(s, Inches(6.75), Inches(1.55), Inches(6.05), Inches(3.35), WHITE, LINE)
    add_text(s, Inches(6.99), Inches(1.75), Inches(5.6), Inches(0.35), "WITH BATCH NORM", 15, True, AMBER)
    add_text(s, Inches(6.99), Inches(2.2), Inches(5.6), Inches(0.75), "0.766  →  0.766", 26, True, NAVY)
    add_text(s, Inches(6.99), Inches(3.05), Inches(5.6), Inches(0.65), "+0.000", 32, True, AMBER)
    add_text(s, Inches(6.99), Inches(3.8), Inches(5.6), Inches(0.8), "No improvement.", 16, False, INK)
    add_text(s, Inches(0.48), Inches(5.15), Inches(12.3), Inches(1.6),
             "Tweets average 13.0 tokens. Batch norm does not recover a phrase the filters missed.\n"
             "The baseline for transfer learning stays 0.766.",
             16, False, INK)
    footer(s, 8)
    notes(s, (
        "The network is the same one we just scored. The filters are still widths 3, 4, and 5. Dropout is still 0.2. The test files are the same. The only change is that batch normalisation is added. "
        "Batch normalisation rescales the values inside each training batch, so the next layer sees them on a steadier range. "
        "On the left, without batch normalisation, test macro F1 is 0.766. That is the scratch CNN, the baseline from the previous slide. "
        "On the right, with batch normalisation, the score moves from 0.766 to 0.766. The change is plus 0.000. There is no improvement. "
        "The tweets average 13.0 tokens, so each one is short. Batch normalisation does not recover a phrase that the filters missed. The baseline we carry into transfer learning therefore stays 0.766."
    ))

    # 6. Transfer, then pruning
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Transfer learning, then pruning")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "Same CNN. Dropout stays at 0.2. Each card is compared with the scratch CNN at 0.766.",
             16, False, MUTED)
    transfer = [
        ("SCRATCH", "0.766", "baseline", "Learned embeddings", MUTED, False),
        ("FROZEN GLOVE", "0.766  →  0.793", "+0.027", "Vectors stay fixed", GAIN, False),
        ("FINE-TUNED GLOVE", "0.766  →  0.800", "+0.034", "Largest CNN gain", WHITE, True),
    ]
    for i, (head, scores, delta, note, delta_color, lead) in enumerate(transfer):
        x = Inches(0.48 + i * 4.25)
        rect(s, x, Inches(1.48), Inches(4.05), Inches(2.85), NAVY if lead else WHITE, None if lead else LINE)
        add_text(s, x + Inches(0.2), Inches(1.6), Inches(3.65), Inches(0.3),
                 head, 14, True, WHITE if lead else TEAL)
        add_text(s, x + Inches(0.2), Inches(1.98), Inches(3.65), Inches(0.45),
                 scores, 16, True, WHITE if lead else INK)
        add_text(s, x + Inches(0.2), Inches(2.5), Inches(3.65), Inches(0.6),
                 delta, 28, True, WHITE if lead else delta_color)
        add_text(s, x + Inches(0.2), Inches(3.25), Inches(3.65), Inches(0.8),
                 note, 15, False, WHITE if lead else MUTED)
    rect(s, Inches(0.48), Inches(4.5), Inches(12.35), Inches(2.35), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(4.66), Inches(12), Inches(0.3),
             "THEN PRUNE THE FINE-TUNED CNN. COMPARED WITH 0.800. NO RETRAINING.", 13, True, TEAL)
    add_text(s, Inches(0.7), Inches(5.08), Inches(12), Inches(1.5),
             "Remove 20%:  0.800 → 0.800,   +0.000.     Remove 50%:  0.800 → 0.802,   +0.002.\n"
             "Remove 80%:  0.800 → 0.780,   −0.020.\n"
             "Fine-tuning is the gain. It still finishes below IDF at 0.806.",
             16, False, INK)
    footer(s, 9)
    notes(s, (
        "The convolutional network is still the same, and dropout is still 0.2. Each card is compared with the scratch CNN at 0.766. "
        "The first card is that scratch network. The embeddings were learned from the tweets, and the test macro F1 is 0.766. That card is the baseline. "
        "The second card is frozen GloVe. GloVe is pronounced like the word glove. It is a table of word vectors that was already trained on Twitter text. Frozen means we start from those vectors and we do not update them while the rest of the network trains. "
        "The score moves from 0.766 to 0.793. That is a gain of 0.027. The vectors stay fixed. "
        "The third card fine-tunes the same GloVe vectors, so they can adapt to this sentiment sample. The score moves from 0.766 to 0.800. That is a gain of 0.034, and it is the largest gain on the text CNN. "
        "It still finishes below IDF with L2 logistic regression, which scored 0.806. Transfer makes the network competitive. It does not replace the sparse model. "
        "Along the bottom is pruning, done after that training, with no retraining. The smallest weights are removed and the network is scored again. Everything here is compared with 0.800, the fine-tuned score. "
        "Removing 20 percent leaves the score at 0.800, a change of plus 0.000. Removing 50 percent reaches 0.802, a gain of 0.002. Removing 80 percent falls from 0.800 to 0.780, a loss of 0.020. "
        "Half of the weights can be removed. An 80 percent cut cannot."
    ))

    # 7. Leaf sources
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Leaf classes, and where they come from")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.35),
             "The collection was indicated by Libor Zachoval. Four classes. The label is fixed before any model.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.45), Inches(6.15), Inches(4.0), WHITE, LINE)
    rect(s, Inches(0.48), Inches(1.45), Inches(0.1), Inches(4.0), TEAL)
    add_text(s, Inches(0.82), Inches(1.62), Inches(5.55), Inches(0.35), "WILTING", 16, True, NAVY)
    add_text(s, Inches(0.82), Inches(2.1), Inches(5.55), Inches(3.05),
             "Zenodo soybean field plots.\nExperts mark each plot from 0, least wilt, to 4, most wilt.\nWe keep levels 2, 3, and 4.\nThe label is in the annotation file, not the file name.\nLicence CC BY 4.0.",
             16, False, INK)
    rect(s, Inches(6.85), Inches(1.45), Inches(6.0), Inches(4.0), WHITE, LINE)
    add_text(s, Inches(7.1), Inches(1.62), Inches(5.55), Inches(0.35), "PLANTVILLAGE", 16, True, NAVY)
    add_text(s, Inches(7.1), Inches(2.1), Inches(5.55), Inches(3.05),
             "Healthy. The label contains healthy.\nYellowing. The label contains yellow.\nDamaged. Bacterial spot, early blight,\nlate blight, leaf mold, septoria, spider mites.\nLicence CC BY-SA 3.0.",
             16, False, INK)
    add_text(s, Inches(0.48), Inches(5.65), Inches(12.3), Inches(1.2),
             "ImageNet photographs are not downloaded. Only the published weight checkpoints are used.",
             16, False, INK)
    footer(s, 10)
    notes(s, (
        "The leaf collection was indicated by Libor Zachoval. There are four classes, and the label is fixed before training. "
        "Wilting is soybean plots from Zenodo. Experts score wilt from 0 to 4, and we keep levels 2, 3, and 4. "
        "The label is in the annotation file, not the file name. The licence is CC BY 4.0, so the authors are credited. "
        "Healthy, Yellowing, and Damaged come from PlantVillage, under CC BY-SA 3.0. "
        "Healthy means the label contains healthy, and Yellowing means it contains yellow. "
        "Damaged joins bacterial spot, early blight, late blight, leaf mold, septoria, and spider mites. "
        "ImageNet photographs are not downloaded. We use only the published weight checkpoints."
    ))

    # 8. Split and the network
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "The split is fixed, then the network")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.35),
             "Seed 42. The split is drawn before augmentation, so one photograph cannot enter two sets.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.45), Inches(6.15), Inches(3.85), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(1.6), Inches(5.75), Inches(0.3), "THE SPLIT", 13, True, TEAL)
    add_text(s, Inches(0.7), Inches(2.05), Inches(5.75), Inches(3.0),
             "Each class is capped at 700 images.\n70% train, 15% validation, 15% test.\nThat is 490, 105, and 105.\nThe held-out test set is 420 images.\n\n"
             "Training only: flips, rotation up to 20 degrees,\nmild colour jitter. Images are 224 by 224.",
             16, False, INK)
    rect(s, Inches(6.85), Inches(1.45), Inches(6.0), Inches(3.85), WHITE, LINE)
    add_text(s, Inches(7.05), Inches(1.6), Inches(5.6), Inches(0.3), "THE NETWORK THIS COMPARISON USES", 13, True, TEAL)
    add_text(s, Inches(7.05), Inches(2.05), Inches(5.6), Inches(3.0),
             "Convolution, batch norm, hidden activation, max-pooling.\nChannels 32, 64, 128, and 256.\n"
             "Then global average pooling, dropout 0.4,\na linear layer of 128, and four logits.\n\n"
             "Pretrained trunks stay frozen.",
             16, False, INK)
    add_text(s, Inches(0.48), Inches(5.5), Inches(12.3), Inches(1.35),
             "Validation and test images are not augmented. Full fine-tuning did not fit in memory.\n"
             "The next slide keeps 4 blocks, batch size 32, and 5 epochs, and changes only the hidden activation.",
             16, False, INK)
    footer(s, 11)
    notes(s, (
        "The split uses seed 42, and it is drawn before any augmentation. That is so the same photograph cannot land in two sets. If a training image were also in the test set, the score would no longer be a fair test. "
        "Each class is capped at 700 images. Of those, 70 percent go to training, 15 percent to validation, and 15 percent to test. "
        "In counts, that is 490 training images, 105 validation images, and 105 test images in each class. Across the four classes, the held-out test set is 420 images. "
        "Validation is where a setting is chosen. The test set is scored once, after that choice. "
        "Augmentation is applied to the training images only. Those images are flipped, rotated by up to 20 degrees, and given a mild colour change, so the network sees the same leaf under a small change of direction and light. "
        "Validation images and test images are not augmented. Every image is resized to 224 by 224, which is the input size these networks take. "
        "The network on the right is the one the next comparison holds fixed. Each block is a convolution, then batch normalisation, then the hidden activation, then max-pooling. "
        "The channel counts run 32, then 64, then 128, then 256, so each later block has more feature maps. "
        "After the blocks, global average pooling reduces each map to a single number. Dropout of 0.4 follows, then a linear layer of 128 units, then four logits. "
        "A logit is the score for one class, before it is turned into a probability. There is one logit for each of the four classes. "
        "The pretrained models on this same split keep the ImageNet trunk frozen. Full fine-tuning of that trunk did not fit in the memory we had, so only the new four-class layer is trained. "
        "The next slide keeps four blocks, a batch size of 32, and five epochs. The only thing it changes is the hidden activation."
    ))

    # 9. Hidden activation
    s = prs.slides.add_slide(blank)
    background(s)
    title(s, "Hidden activation: ReLU against sigmoid")
    add_text(s, Inches(0.48), Inches(0.95), Inches(12.3), Inches(0.4),
             "Same custom CNN. 4 convolution blocks. Batch size 32. 5 epochs. Only the hidden activation changes.",
             16, False, MUTED)
    rect(s, Inches(0.48), Inches(1.55), Inches(4.15), Inches(3.55), WHITE, LINE)
    add_text(s, Inches(0.7), Inches(1.75), Inches(3.75), Inches(0.35), "SIGMOID", 15, True, AMBER)
    add_text(s, Inches(0.7), Inches(2.25), Inches(3.75), Inches(0.8), "0.763", 40, True, NAVY)
    add_text(s, Inches(0.7), Inches(3.2), Inches(3.75), Inches(1.5),
             "Validation macro F1.\nSquashes every channel\ninto a small range.",
             16, False, INK)
    rect(s, Inches(4.85), Inches(1.55), Inches(4.15), Inches(3.55), NAVY)
    add_text(s, Inches(5.07), Inches(1.75), Inches(3.75), Inches(0.35), "RELU", 15, True, WHITE)
    add_text(s, Inches(5.07), Inches(2.2), Inches(3.75), Inches(0.75), "0.943", 40, True, WHITE)
    add_text(s, Inches(5.07), Inches(3.05), Inches(3.75), Inches(0.65), "+0.180", 32, True, WHITE)
    add_text(s, Inches(5.07), Inches(3.85), Inches(3.75), Inches(0.9),
             "Largest gain in the project.",
             16, False, WHITE)
    rect(s, Inches(9.2), Inches(1.55), Inches(3.65), Inches(3.55), WHITE, LINE)
    add_text(s, Inches(9.4), Inches(1.75), Inches(3.25), Inches(0.35), "NOT COMPARED", 13, True, TEAL)
    add_text(s, Inches(9.4), Inches(2.25), Inches(3.25), Inches(2.5),
             "Softmax is the 4-class output, not a hidden activation. Cross-entropy applies a log-softmax to the four logits.",
             16, False, INK)
    add_text(s, Inches(0.48), Inches(5.35), Inches(12.3), Inches(1.5),
             "ReLU does not squash a large positive signal. Sigmoid does.\n"
             "The chosen hidden activation is ReLU.",
             16, False, INK)
    footer(s, 12)
    notes(s, (
        "This comparison uses the same custom CNN. It has four convolution blocks, a batch size of 32, and five epochs. "
        "The depth, the batch size, and the number of epochs do not change. The only change is the hidden activation, the function applied inside each block. "
        "On the left, sigmoid reaches a validation macro F1 of 0.763. This number is from validation. It is not the public test score. "
        "Sigmoid squashes every channel into a small range, between 0 and 1, so a strong signal is compressed toward the same region as a weak one. "
        "On the right, ReLU reaches 0.943. The change, from 0.763 to 0.943, is plus 0.180. That is the largest gain in the project. "
        "ReLU leaves a large positive signal large, and it sets negative values to zero. The hidden activation we keep is ReLU. "
        "The card on the far right was not part of that comparison. Softmax is the four-class output, not a hidden activation. "
        "The training loss is cross-entropy, and cross-entropy applies a log-softmax to the four logits. That turns the four scores into probabilities, and the predicted class is the largest of them. "
        "Softmax is not placed between the convolution blocks, because that would squash the features the later layers still need."
    ))

    # 10. Errors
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
             "EfficientNet-B0: Damaged 0.872,\nHealthy 0.904, Yellowing 0.951.\nResNet50 recalls 0.695 of Damaged.\n\n"
             "On 13 Camera Module photographs\nevery model misses Wilting.\nThat one miss holds the average\ndown. The other photographs\nsit higher.",
             15, False, INK)
    footer(s, 13)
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
             "13 photographs: 9 Healthy, 3 Damaged, 1 Wilting. No retraining.",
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
             "More photographs of each class, under more than one light and background. The 13 already scored stay out.\n\n"
             "Fine-tune the head first, then the last blocks if memory allows. Score a held-out camera set once, per class.",
             14, False, INK)
    footer(s, 14)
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

    for slide in prs.slides:
        ensure_group_xfrm(slide)

    out = "/Users/ismailhossain/Desktop/SETU_Study/PracticalMachineLearning/projects/jointProject/SentimentAnalysis/presentation/PML_presentation.pptx"
    prs.save(out)
    make_keynote_safe(out)
    print(out)


TABLE_STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}">
  <a:tblStyle styleId="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}" styleName="Plain">
    <a:wholeTbl>
      <a:tcTxStyle/>
      <a:tcStyle>
        <a:tcBdr>
          <a:left/>
          <a:right/>
          <a:top/>
          <a:bottom/>
          <a:insideH/>
          <a:insideV/>
        </a:tcBdr>
      </a:tcStyle>
    </a:wholeTbl>
  </a:tblStyle>
</a:tblStyleLst>
"""


def make_keynote_safe(path):
    """Keynote rejects this package unless the table style exists and the zip is ordered."""
    import re
    import zipfile

    with zipfile.ZipFile(path) as source:
        parts = {name: source.read(name) for name in source.namelist()}

    rels_name = "ppt/_rels/presentation.xml.rels"
    rels = parts[rels_name].decode("utf-8")
    rels, removed = re.subn(
        r'<Relationship[^>]*printerSettings/printerSettings1\.bin[^>]*/>',
        "",
        rels,
    )
    if removed:
        parts[rels_name] = rels.encode("utf-8")
        parts.pop("ppt/printerSettings/printerSettings1.bin", None)
        ctypes = parts["[Content_Types].xml"].decode("utf-8")
        ctypes = ctypes.replace(
            '<Default Extension="bin" ContentType="application/vnd.openxmlformats-officedocument.presentationml.printerSettings"/>',
            "",
        )
        parts["[Content_Types].xml"] = ctypes.encode("utf-8")

    parts["ppt/tableStyles.xml"] = TABLE_STYLES.encode("utf-8")

    # Keynote rejects the notes master this file inherits. The spoken script
    # stays in the reading-note PDFs.
    drop = [name for name in parts if "notesSlide" in name or "notesMaster" in name or name == "ppt/theme/theme2.xml"]
    for name in drop:
        parts.pop(name, None)
    ctypes = parts["[Content_Types].xml"].decode("utf-8")
    ctypes = re.sub(r'<Override PartName="/ppt/notes[^"]+"[^/]*/>', "", ctypes)
    ctypes = re.sub(r'<Override PartName="/ppt/theme/theme2.xml"[^/]*/>', "", ctypes)
    parts["[Content_Types].xml"] = ctypes.encode("utf-8")
    rels = parts[rels_name].decode("utf-8")
    rels = re.sub(r'<Relationship[^>]*notesMaster[^>]*/>', "", rels)
    parts[rels_name] = rels.encode("utf-8")
    for name in list(parts):
        if name.startswith("ppt/slides/_rels/"):
            text = parts[name].decode("utf-8")
            text = re.sub(r'<Relationship[^>]*notesSlide[^>]*/>', "", text)
            parts[name] = text.encode("utf-8")

    order = ["[Content_Types].xml"] + [name for name in parts if name != "[Content_Types].xml"]
    with zipfile.ZipFile(path, "w") as target:
        for name in order:
            info = zipfile.ZipInfo(filename=name, date_time=(2026, 12, 2, 20, 0, 0))
            info.compress_type = zipfile.ZIP_STORED if name == "[Content_Types].xml" else zipfile.ZIP_DEFLATED
            target.writestr(info, parts[name])


if __name__ == "__main__":
    build()
