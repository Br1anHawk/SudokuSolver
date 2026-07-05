import asyncio
import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional
import subprocess
import os
import concurrent.futures
from PIL import Image
import uuid
import datetime
import tempfile


class SudokuImageSolver:
    """
    Asynchronous solver for reading Sudoku grids from noisy JPEG images.
    Uses OpenCV for image preprocessing and layout detection,
    and Tesseract OCR for digit recognition within each cell.
    Returns a 9x9 list of lists with integers (0 for empty cells).
    """

    def __init__(self, image_path: Path):
        """
        Initializes the solver with a path to the input image.

        Args:
            image_path: Path to the JPEG image containing the Sudoku grid.
        """
        self.image_path = image_path
        self.original_image = None
        # Инициализируем путь к Tesseract при создании, если он еще не найден
        self.tesseract_cmd = self._find_tesseract()

    def _find_tesseract(self) -> Optional[str]:
        """
        Locates the Tesseract executable in standard locations or PATH.
        Returns the full path string if found, None otherwise.
        """
        # 1. Windows Program Files (Common install location)
        win_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]

        for p in win_paths:
            if Path(p).exists():
                return str(p)

        # 2. Linux/Mac standard locations or PATH
        env_path = os.environ.get("PATH", "")
        path_dirs = env_path.split(os.pathsep)

        for dir_path in path_dirs:
            candidate = Path(dir_path) / "tesseract"
            if candidate.exists():
                return str(candidate)

        return None

    async def solve_from_image(self) -> Optional[List[List[int]]]:
        """
        Asynchronously reads the Sudoku puzzle from an image file.
        Uses geometric division of the detected grid instead of contour finding for cells.
        """
        try:
            # 1. Load Image
            self.original_image = cv2.imread(str(self.image_path))
            if self.original_image is None:
                raise FileNotFoundError(f"Could not read image: {self.image_path}")

            # 2. Preprocess for grid detection
            # Convert to grayscale
            gray = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2GRAY)

            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)

            # Adaptive threshold for better grid detection
            binary = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                           cv2.THRESH_BINARY_INV, 11, 2)

            # Create debug copy on ORIGINAL image coordinates
            debug_image = self.original_image.copy()

            # 3. Find Contours to locate the MAIN GRID ONLY
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            grid_contour = None
            max_area = 0

            for cnt in contours:
                # Approximate the contour to a polygon
                epsilon = 0.02 * cv2.arcLength(cnt, True)
                approx = cv2.approxPolyDP(cnt, epsilon, True)

                x, y, w, h = cv2.boundingRect(cnt)
                area = w * h

                # Filter: looking for large rectangular contour with 4 corners
                if area > 50000 and len(approx) == 4 and area > max_area:
                    # Check aspect ratio (should be close to 1:1)
                    aspect_ratio = float(w) / h
                    if 0.8 <= aspect_ratio <= 1.2:
                        max_area = area
                        grid_contour = approx
                        cv2.drawContours(debug_image, [grid_contour], -1, (0, 255, 0), 3)

            if grid_contour is None:
                raise ValueError("Could not detect Sudoku grid in the image.")

            # Get bounding box of the main grid
            x_grid, y_grid, w_grid, h_grid = cv2.boundingRect(grid_contour)

            # 4. Crop to the detected grid
            grid_roi = self.original_image[y_grid:y_grid + h_grid, x_grid:x_grid + w_grid]

            # Convert to grayscale for digit processing
            gray_roi = cv2.cvtColor(grid_roi, cv2.COLOR_BGR2GRAY)

            # Apply preprocessing for better digit recognition
            # Gaussian blur to reduce noise
            gray_roi = cv2.GaussianBlur(gray_roi, (3, 3), 0)

            # Adaptive threshold to handle varying lighting conditions
            processed_grid = cv2.adaptiveThreshold(gray_roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                   cv2.THRESH_BINARY, 11, 2)

            # 5. Divide the grid into 9x9 cells (Geometric Division)
            cell_height = h_grid // 9
            cell_width = w_grid // 9

            board = [[0 for _ in range(9)] for _ in range(9)]

            # Create directory for debug cell images
            debug_dir = self.image_path.parent / "debug_cells"
            debug_dir.mkdir(exist_ok=True)

            for row_idx in range(9):
                for col_idx in range(9):
                    # Calculate coordinates relative to the CROPPED grid (grid_roi)
                    c_x = col_idx * cell_width
                    c_y = row_idx * cell_height

                    # Convert local coords back to global coords for drawing
                    abs_x = x_grid + c_x
                    abs_y = y_grid + c_y

                    cv2.rectangle(debug_image, (abs_x, abs_y),
                                  (abs_x + cell_width, abs_y + cell_height),
                                  (0, 0, 255), 1)

                    # Define margin to avoid borders (smaller margin for better capture)
                    margin_x = int(cell_width * 0.2)
                    margin_y = int(cell_height * 0.2)

                    # Extract cell ROI from the processed grid
                    cell_roi = processed_grid[
                        abs_y + margin_y: abs_y + cell_height - margin_y,
                        abs_x + margin_x: abs_x + cell_width - margin_x
                    ]

                    if cell_roi.size == 0:
                        continue

                    # Check if cell contains a digit (based on pixel density)
                    white_pixels = np.sum(cell_roi == 255)
                    total_pixels = cell_roi.size

                    # If too few white pixels, cell is likely empty
                    if white_pixels / total_pixels < 0.05 or white_pixels / total_pixels > 0.5:
                        continue

                    # Invert the image for Tesseract (black text on white background)
                    cell_roi = 255 - cell_roi

                    # Add border for better OCR
                    border_size = 10
                    cell_with_border = cv2.copyMakeBorder(
                        cell_roi,
                        border_size, border_size, border_size, border_size,
                        cv2.BORDER_CONSTANT,
                        value=255
                    )

                    # Resize to standard size for OCR
                    cell_resized = cv2.resize(cell_with_border, (45, 45), interpolation=cv2.INTER_CUBIC)

                    # Save debug cell image
                    debug_cell_path = debug_dir / f"cell_{row_idx}_{col_idx}.png"
                    cv2.imwrite(str(debug_cell_path), cell_resized)

                    # Convert to PIL Image
                    pil_image = Image.fromarray(cell_resized)

                    # Recognize text using Tesseract
                    digit = await self._recognize_digit(pil_image)

                    if digit and digit.isdigit():
                        digit_val = int(digit)
                        if 1 <= digit_val <= 9:
                            board[row_idx][col_idx] = digit_val
                            # Draw recognized digit on debug image
                            cv2.putText(debug_image, str(digit_val),
                                        (abs_x + cell_width // 2 - 10, abs_y + cell_height // 2 + 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        else:
                            board[row_idx][col_idx] = 0

            # Save debug images
            cv2.imwrite(str(self.image_path.with_name("sudoku_debug_cells.jpg")), debug_image)
            print(f"Debug image saved to: {self.image_path.with_name('sudoku_debug_cells.jpg')}")
            print(f"Individual cell images saved to: {debug_dir}")

            return board

        except Exception as e:
            print(f"Error reading image: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def _recognize_digit(self, image: Image.Image) -> Optional[str]:
        """
        Asynchronously recognizes a single digit using Tesseract OCR.

        Args:
            image: PIL Image object.

        Returns:
            The recognized character as a string, or None if recognition fails.
        """
        temp_dir = Path(tempfile.gettempdir())
        unique_id = f"{uuid.uuid4()}_{datetime.datetime.now().strftime('%H%M%S')}"
        temp_path = temp_dir / f"cell_{unique_id}.png"

        try:
            # Save PIL image to disk
            image.save(str(temp_path))

            # Check if Tesseract is available
            if not self.tesseract_cmd:
                raise RuntimeError("Tesseract executable not found. Please install it and ensure it is in PATH.")

            # Prepare command with optimized PSM mode for single digit
            cmd = [
                self.tesseract_cmd,
                str(temp_path),
                "stdout",
                "--psm", "10",  # Treat image as single character
                "-c", "tessedit_char_whitelist=1234567890"
            ]

            loop = asyncio.get_event_loop()

            def run_tesseract():
                try:
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        output = result.stdout.strip()
                        return output if output else None
                    else:
                        print(f"Tesseract error: {result.stderr}")
                        return None
                except subprocess.TimeoutExpired:
                    return None
                except Exception as e:
                    print(f"Tesseract execution error: {e}")
                    return None

            # Run the synchronous function in a thread pool
            result = await loop.run_in_executor(None, run_tesseract)

            return result

        except Exception as e:
            print(f"OCR Error for cell: {e}")
            return None
        finally:
            # Clean up temp file
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)


# Example Usage
if __name__ == "__main__":
    import asyncio


    async def main():
        # Replace this path with your actual noisy image file
        image_file = Path("images/bin/sudoku_test_1.jpg")

        if not image_file.exists():
            print(
                f"Image '{image_file}' not found. Please place a JPEG image named 'sudoku_test_1.jpg' in the 'images' folder.")
            return

        solver = SudokuImageSolver(image_file)

        # Run the reading process
        grid_data = await solver.solve_from_image()

        if grid_data:
            print("Recognized Grid (Ready for UltraFastSudokuSolver):")
            for row in grid_data:
                print(row)
        else:
            print("Failed to read the puzzle from the image.")


    asyncio.run(main())