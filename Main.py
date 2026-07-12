import asyncio
import os
import time

from typing import List

from BitMaskSudokuSolver import BitMaskSudokuSolver
from FtpFileManager import FtpFileManager
from GoogleTextToSpeech import GoogleTextToSpeech
from UltraFastSudokuSolverV2 import UltraFastSudokuSolverV2
# from SudokuImageSolver import SudokuImageSolver
from DetectSudokuImage import DetectSudokuImage

if __name__ == "__main__":
    CONST_SOLVED_MARK = '-SOLVED'
    CONST_UNDETECTED_SUDOKU_GRID_MARK = '-UNDETECTED'

    CONST_SOURCE_IMAGES_DIRECTORY = './images/'
    CONST_SOURCE_AUDIO_DIRECTORY = './audio/'

    CONST_AUDIO_FILE_NAME = 'output.mp3'

    CONST_SOURCE_REMOTE_DIRECTORY_OF_SCREENSHOTS = '/DCIM/Screenshots/'

    CONST_FTP_HOST = "192.168.1.3"
    CONST_FTP_PORT = 2121

    CONST_UNDEFINED = -1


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

    def get_last_modified_file_path_from_source_directory(directory):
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
            return ''

        # Сортируем по времени изменения (по убыванию) и берем первый
        files_path.sort(reverse=True)
        return files_path[0][1]

    async def get_last_modified_file_with_auto_detect(directory):
        """
        Возвращает путь к последнему измененному файлу в каталоге.

        Args:
            directory (str): Путь к каталогу

        Returns:
            str: Путь к последнему измененному файлу или None, если файлов нет
        """
        files_path = []

        while True:
            await asyncio.sleep(1)
            # time.sleep(2) # seconds
            # Получаем все файлы в каталоге
            for filename in os.listdir(directory):
                filepath = os.path.join(directory, filename)
                # print(filename)
                # Проверяем, что это файл (не директория)
                if os.path.isfile(filepath):
                    if CONST_SOLVED_MARK in filename or CONST_UNDETECTED_SUDOKU_GRID_MARK in filename:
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

    async def task_download_file_from_ftp(host:str, port:int):
        ftp = FtpFileManager(host, port)
        while True:
            await asyncio.sleep(5)
            # await ftp.list(directory)
            try:
                await ftp.connect()
                name_of_last_modified_file_from_ftp, size_of_last_modified_file_from_ftp = await ftp.get_name_of_last_modified_file(CONST_SOURCE_REMOTE_DIRECTORY_OF_SCREENSHOTS)
            except asyncio.exceptions.CancelledError as asyncioError:
                print(asyncioError)
                continue
            except Exception as e:
                print(e)
                continue
            print(name_of_last_modified_file_from_ftp)

            path_of_last_modified_file_from_source_directory = get_last_modified_file_path_from_source_directory(CONST_SOURCE_IMAGES_DIRECTORY)
            name_of_last_modified_file_from_source_directory = os.path.basename(path_of_last_modified_file_from_source_directory).replace(CONST_SOLVED_MARK, '').replace(CONST_UNDETECTED_SUDOKU_GRID_MARK, '')
            size_of_last_modified_file_from_source_directory = CONST_UNDEFINED
            try:
                size_of_last_modified_file_from_source_directory = os.path.getsize(path_of_last_modified_file_from_source_directory) if path_of_last_modified_file_from_source_directory != '' else CONST_UNDEFINED
            except FileNotFoundError as e:
                print(e)
            if (name_of_last_modified_file_from_ftp == name_of_last_modified_file_from_source_directory and
                size_of_last_modified_file_from_ftp == size_of_last_modified_file_from_source_directory):
                continue

            try:
                await ftp.download(f'{CONST_SOURCE_REMOTE_DIRECTORY_OF_SCREENSHOTS}{name_of_last_modified_file_from_ftp}',
                                   f'{CONST_SOURCE_IMAGES_DIRECTORY}{name_of_last_modified_file_from_ftp}')
            except asyncio.exceptions.CancelledError as asyncioError:
                print(asyncioError)
                continue
            except Exception as e:
                print(e)
                continue
            # Создаем и загружаем файл
            # with open("test.txt", "w") as f:
            #     f.write("Hello Async FTP!")
            # await ftp.upload("test.txt", "test.txt")
            #
            # # Скачиваем
            # await ftp.download("test.txt", "downloaded.txt")


        await ftp.disconnect()

    async def task_solve_sudoku():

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

        while True:
            await asyncio.sleep(2)
            # time.sleep(1) # seconds
            try:
                # sudoku_image_path = './images/Screenshot_sudoku_test_3.jpg'
                # sudoku_image_path = get_last_modified_file(CONST_SOURCE_IMAGES_DIRECTORY)
                sudoku_image_path = await get_last_modified_file_with_auto_detect(CONST_SOURCE_IMAGES_DIRECTORY)
                print(sudoku_image_path)
                sudoku_image_file_name, ext = os.path.splitext(sudoku_image_path)

                time_start = time.time()

                detector = DetectSudokuImage()
                grid_data, is_data_grid_valid = await detector.process_image(sudoku_image_path)


                if grid_data:
                    print("Detected data grid of Sudoku:")
                    for row in grid_data:
                        print(row)
                else:
                    print("No data grid detected exists.")

                if not is_data_grid_valid:
                    print(f"Undetected sudoku grid in file: {sudoku_image_path}.")
                    os.rename(sudoku_image_path, f"{sudoku_image_file_name}{CONST_UNDETECTED_SUDOKU_GRID_MARK}{ext}")
                    continue

                # solver = UltraFastSudokuSolverV2(grid_data)
                # solution = await solver.solve()

                solution, sudoku_solving_time = await BitMaskSudokuSolver.solve_async(grid_data)

                if solution:
                    print(f"Solved Sudoku in {sudoku_solving_time} seconds:")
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

                # ПЕРЕИМЕНОВЫВАЕМ файл
                os.rename(sudoku_image_path, f"{sudoku_image_file_name}{CONST_SOLVED_MARK}{ext}")

                time_end = time.time()
                print(f'Program execution time: {(time_end - time_start) * 1.} sec')
            except Exception as e:
                pass


    # asyncio.run(task_solve_sudoku())
    # asyncio.run(task_download_file_from_ftp(CONST_FTP_HOST, CONST_FTP_PORT))


    async def main():
        # Запускаем обе корутины одновременно
        # await asyncio.gather(task_download_file_from_ftp(CONST_FTP_HOST, CONST_FTP_PORT), task_solve_sudoku())

        asyncio.create_task(task_download_file_from_ftp(CONST_FTP_HOST, CONST_FTP_PORT))
        asyncio.create_task(task_solve_sudoku())

        print("Задачи запущены. Ожидаем их вечной работы...")

        # Вариант А: main тоже уходит в бесконечность (чтобы держать задачи живыми)
        while True:
            await asyncio.sleep(0.5)
            print("[Main] Я жив и контролирую процесс...")

    asyncio.run(main())