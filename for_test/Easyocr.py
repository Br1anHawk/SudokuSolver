import easyocr
import re

from PIL import Image

reader = easyocr.Reader(['en', 'ru'])

result = reader.readtext(Image.open('../images/cells/cell_0_4.png'), detail=0)

text = " ".join(result)

numbers = re.findall(r"\d+", text)

print(numbers)

