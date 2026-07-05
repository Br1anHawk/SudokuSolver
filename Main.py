import asyncio
import os
import time

from typing import List

from GoogleTextToSpeech import GoogleTextToSpeech
from UltraFastSudokuSolverV2 import UltraFastSudokuSolverV2
# from SudokuImageSolver import SudokuImageSolver
from DetectSudokuImage import DetectSudokuImage

if __name__ == "__main__":
    CONST_SOLVED_MARK = '-SOLVED'
    CONST_SOURCE_IMAGES_DIRECTORY = './images/'
    CONST_SOURCE_AUDIO_DIRECTORY = './audio/'
    CONST_AUDIO_FILE_NAME = 'output.mp3'


    # Input: 0 represents an empty cell
    # puzzle = [
    #     [5, 3, 0, 0, 7, 0, 0, 0, 0],
    #     [6, 0, 0, 1, 9, 5, 0, 0, 0],
    #     [0, 9, 8, 0, 0, 0, 0, 6, 0],
    #     [8, 0, 0, 0, 6, 0, 0, 0, 3],
    #     [4, 0, 0, 8, 0, 3, 0, 0, 1],
    #     [7, 0, 0, 0, 2, 0, 0, 0, 6],
    #     [0, 6, 0, 0, 0, 0, 2, 8, 0],
    #     [0, 0, 0, 4, 1, 9, 0, 0, 5],
    #     [0, 0, 0, 0, 8, 0, 0, 7, 9]
    # ]
    puzzle = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0]
    ]
    # puzzle = [
    #     [0, 0, 0, 6, 0, 0, 8, 3, 0],
    #     [0, 0, 4, 3, 0, 0, 1, 0, 0],
    #     [0, 9, 0, 0, 0, 2, 0, 0, 5],
    #     [0, 7, 0, 0, 3, 5, 0, 0, 0],
    #     [0, 4, 0, 0, 0, 8, 6, 0, 0],
    #     [0, 0, 1, 0, 4, 0, 0, 0, 0],
    #     [0, 0, 0, 0, 0, 0, 0, 7, 8],
    #     [0, 0, 0, 0, 0, 0, 4, 2, 0],
    #     [9, 0, 0, 0, 0, 0, 0, 6, 0]
    # ]

    def get_last_modified_file(directory):
        """
        Возвращает путь к последнему измененному файлу в каталоге.

        Args:
            directory (str): Путь к каталогу

        Returns:
            str: Путь к последнему измененному файлу или None, если файлов нет
        """
        files_path = []

        # Получаем все файлы в каталоге
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            # Проверяем, что это файл (не директория)
            if os.path.isfile(filepath):
                # Получаем время последнего изменения
                mtime = os.path.getmtime(filepath)
                files_path.append((mtime, filepath))

        # Если файлов нет, возвращаем None
        if not files_path:
            return None

        # Сортируем по времени изменения (по убыванию) и берем первый
        files_path.sort(reverse=True)
        return files_path[0][1]

    def get_last_modified_file_with_auto_detect(directory):
        """
        Возвращает путь к последнему измененному файлу в каталоге.

        Args:
            directory (str): Путь к каталогу

        Returns:
            str: Путь к последнему измененному файлу или None, если файлов нет
        """
        files_path = []

        while True:
            time.sleep(1) # seconds
            # Получаем все файлы в каталоге
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                # Проверяем, что это файл (не директория)
                if os.path.isfile(filepath):
                    if CONST_SOLVED_MARK in filename:
                        continue
                    if os.path.getsize(filepath) < 1 * 10**5: # crutch
                        continue
                    # Получаем время последнего изменения
                    mtime = os.path.getmtime(filepath)
                    files_path.append((mtime, filepath))

            # Если файлов нет, возвращаем None
            if not files_path:
                continue

            # Сортируем по времени изменения (по убыванию) и берем первый
            files_path.sort(reverse=True)
            return files_path[0][1]

    async def main():

        # Initialize solver with the puzzle
        # solver = UltraFastSudokuSolverV2(puzzle)
        #
        # # Solve asynchronously
        # solution = await solver.solve()
        #
        # if solution:
        #     print("Solved Sudoku:")
        #     for row in solution:
        #         print(row)
        # else:
        #     print("No solution exists.")
        #----------------------------------------------------------

        # image_file = Path("./images/sudoku_test_1.jpg")
        #
        # if not image_file.exists():
        #     print(f"Image '{image_file}' not found. Please place a JPEG image named 'noisy_sudoku.jpg' in this folder.")
        #     return
        #
        # solver = SudokuImageSolver(image_file)
        #
        # # Run the reading process
        # grid_data = await solver.solve_from_image()
        #
        # if grid_data:
        #     print("Recognized Grid (Ready for UltraFastSudokuSolver):")
        #     for row in grid_data:
        #         print(row)
        #
        #     # Пример передачи в решатель (псевдокод, так как класс еще не создан)
        #     # solution = UltraFastSudokuSolver(grid_data).solve()
        # else:
        #     print("Failed to read the puzzle from the image.")
        #
        #----------------------------------------------------------------


        # sudoku_image_path = './images/Screenshot_sudoku_test_3.jpg'
        # sudoku_image_path = get_last_modified_file(CONST_SOURCE_IMAGES_DIRECTORY)
        sudoku_image_path = get_last_modified_file_with_auto_detect(CONST_SOURCE_IMAGES_DIRECTORY)
        print(sudoku_image_path)

        time_start = time.time()

        detector = DetectSudokuImage()
        grid_data = await detector.process_image(sudoku_image_path)

        if grid_data:
            print("Detected data grid of Sudoku:")
            for row in grid_data:
                print(row)
        else:
            print("No data grid detected exists.")

        solver = UltraFastSudokuSolverV2(grid_data)
        solution = await solver.solve()

        if solution:
            print("Solved Sudoku:")
            for row in solution:
                print(row)
        else:
            print("No solution exists.")

        gtts = GoogleTextToSpeech(CONST_SOURCE_AUDIO_DIRECTORY, CONST_AUDIO_FILE_NAME)
        solution_list_of_digits_for_speech:List[int] = []
        if solution:
            for i, row in enumerate(grid_data):
                for j, digit in enumerate(row):
                    if digit == 0:
                        solution_list_of_digits_for_speech.append(solution[i][j])
        print(solution_list_of_digits_for_speech)
        await gtts.tts(solution_list_of_digits_for_speech)

        os.startfile(os.path.abspath(f'{CONST_SOURCE_AUDIO_DIRECTORY}{CONST_AUDIO_FILE_NAME}'))

        file_name, ext = os.path.splitext(sudoku_image_path)
        # Формируем новое имя
        new_file_path = f"{file_name}{CONST_SOLVED_MARK}{ext}"
        # ПЕРЕИМЕНОВЫВАЕМ файл
        os.rename(sudoku_image_path, new_file_path)

        time_end = time.time()
        print(f'Program execution time: {(time_end - time_start) * 1.} sec')

    asyncio.run(main())