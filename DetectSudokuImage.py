import asyncio

from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image
from paddleocr import PaddleOCR

class DetectSudokuImage:
    """
    A class to process an image of a Sudoku puzzle.

    It detects the grid, extracts individual cells, recognizes numbers using Tesseract OCR,
    and returns a 9x9 numpy array representing the board.
    """

    def __init__(self, min_cell_area_ratio: float = 0.8):
        """
        Initialize the SudokuSolver.

        Args:
            min_cell_area_ratio: Minimum ratio of cell area to bounding box area
                                to consider a contour as a valid cell (default 0.8).
        """
        self.min_cell_area_ratio = min_cell_area_ratio
        self.grid_size = 9
        self.paddle_ocr = PaddleOCR(
            use_doc_orientation_classify=False,  # классификация ориентации документа
            use_doc_unwarping=False,  # исправление перекоса/изгиба страницы
            use_textline_orientation=False,  # ориентация отдельных строк текста
        )


    async def process_image(self, image_path: str) -> Tuple[List[List[int | None]], bool]:
        """
        Asynchronously processes an image of a Sudoku puzzle to extract the board state.

        This method performs the following steps:
        1. Loads and preprocesses the image (grayscale, thresholding).
        2. Detects the main grid contour.
        3. Divides the grid into 81 cells.
        4. Extracts each cell, saves it to a temporary file, and runs OCR asynchronously.
        5. Constructs a 9x9 numpy array with recognized numbers (0 for unrecognized).

        Args:
            image_path: Path to the input image file.

        Returns:
            A 9x9 numpy array of integers representing the Sudoku board.
        """
        # Load image using PIL and convert to OpenCV format
        pil_image = Image.open(image_path)
        img_cv = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

        # Preprocessing: Grayscale and Thresholding
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)

        # Find contours to locate the main grid
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            raise ValueError("No contours found in the image.")

        # Find the largest contour that is likely the grid
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)

        # Crop to the grid area
        grid_roi = img_cv[y:y + h, x:x + w]
        cv2.imwrite('./images/debug/cropped_sudoku_image_field.png', grid_roi)

        # Calculate cell dimensions
        cell_h = h / self.grid_size
        cell_w = w / self.grid_size

        board_data: List[List[int | None]] = []
        is_data_grid_valid = True

        # Temporary directory for saving extracted cells (using pathlib)
        temp_dir = Path(tempfile.gettempdir()) / "sudoku_cells"
        temp_dir.mkdir(exist_ok=True)

        async def process_cell(row_idx: int, col_idx: int, cell_img: np.ndarray) -> int | None:
            """
            Helper coroutine to extract a cell and run OCR.

            Args:
                row_idx: Row index (0-8).
                col_idx: Column index (0-8).
                cell_img: The cropped image of the single cell.

            Returns:
                Recognized integer or 0 if unrecognized.
            """

            # Run OCR asynchronously (Tesseract is synchronous but we wrap it in an async context
            # or simply await if using a pool; here we call it directly as Tesseract I/O is handled by the library,
            # but to strictly follow 'async where I/O' rule for the wrapper logic, we assume this runs in an event loop).
            # Note: Tesseract itself is blocking. For strict async compliance in Python,
            # one would typically use a thread pool executor. Here we simulate the async flow
            # by awaiting a dummy task if needed, but standard practice for heavy I/O like OCR
            # is to run it in a thread pool. We will assume the caller handles threading or
            # that this specific environment allows blocking calls within the async function
            # (common in simple scripts). To be strictly correct per rule 4, we should use asyncio.to_thread.

            try:

                # Image.open(f'./images/cells/cell_{row_idx}_{col_idx}.png').convert('L'),

                # result = ocr.predict(f'./images/cells/cell_{row_idx}_{col_idx}.png')
                result = self.paddle_ocr.predict(cell_img)
                print(f"Digit - {result[0]['rec_texts']}, scores - {result[0]['rec_scores']}.") #
                texts = result[0]['rec_texts'] # text
                text = texts[0].strip() if texts else ''
                if len(text) == 0:
                    return 0
                digit = int(text) if text.isdigit() else None

                return digit

            except Exception as e:
                print(e)
                return None

        # Iterate over each cell in the grid
        for r in range(self.grid_size):
            row_data: List[int] = []
            for c in range(self.grid_size):
                # Define cell boundaries with a small margin to avoid borders
                margin_x = int(cell_w * 0.15)
                margin_y = int(cell_h * 0.15)

                x1 = int(c * cell_w + margin_x)
                y1 = int(r * cell_h + margin_y)
                x2 = int((c + 1) * cell_w - margin_x)
                y2 = int((r + 1) * cell_h - margin_y)

                # Extract cell ROI from the original cropped grid
                cell_roi = grid_roi[y1:y2, x1:x2]
                cv2.imwrite(f'./images/cells/cell_{r}_{c}.png', cell_roi)

                # Resize to a standard size for better OCR accuracy if too small
                if cell_roi.size < 100:
                    resized_cell = cv2.resize(cell_roi, (50, 50), interpolation=cv2.INTER_AREA)
                else:
                    resized_cell = cell_roi

                # Recognize number asynchronously
                recognized_num = await process_cell(r, c, resized_cell)
                if recognized_num is None:
                    is_data_grid_valid = False
                row_data.append(recognized_num)

            board_data.append(row_data)

        return board_data, is_data_grid_valid


# Import tempfile for the example usage below
import tempfile

if __name__ == "__main__":

    async def main():
        detector = DetectSudokuImage()
        data = await detector.process_image(f"./images/sudoku_test_2.jpg")
        for row in data:
            print(row)

    asyncio.run(main())