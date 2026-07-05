from paddleocr import PaddleOCR

ocr = PaddleOCR(
    use_doc_orientation_classify=False,  # классификация ориентации документа
    use_doc_unwarping=False,             # исправление перекоса/изгиба страницы
    use_textline_orientation=False,      # ориентация отдельных строк текста
)

result = ocr.predict("../images/cells/cell_0_4.png")

texts = result[0]['rec_texts']
digit = texts[0] if texts else None  # None — если клетка пустая
print(digit)