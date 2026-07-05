from datetime import datetime

import aioftp
import asyncio


class FtpFileManager:
    def __init__(
            self,
            host,
            port = 21,
            user = "anonymous",
            password= ""):
        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.ftp = None

    async def connect(self):
        self.ftp = aioftp.Client()
        await self.ftp.connect(self.host, self.port)
        await self.ftp.login(self.user, self.password)
        print(f"Connected to {self.host}")

    async def disconnect(self):
        if self.ftp:
            await self.ftp.quit()

    async def upload(self, local, remote):
        async with self.ftp.upload_stream(remote) as stream:
            with open(local, 'rb') as f:
                while chunk := f.read(8192):
                    await stream.write(chunk)
        print(f"Uploaded: {local} -> {remote}")

    async def download(self, remote, local):
        async with self.ftp.download_stream(remote) as stream:
            with open(local, 'wb') as f:
                async for chunk in stream.iter_by_block():
                    f.write(chunk)
        print(f"Downloaded: {remote} -> {local}")

    async def list(self, path='.'):
        files_name_list = []
        async for path, info in self.ftp.list(path):
            print(f"{'📁' if info["type"] == "directory" else '📄'} {path.name} - {info["size"]} bytes - {datetime.strptime(info["modify"], "%Y%m%d%H%M%S")}")
            files_name_list.append({
                "file_name": path.name,
                "modify": datetime.strptime(info["modify"], "%Y%m%d%H%M%S")
            })

    async def get_name_of_last_modified_file(self, directory='.'):
        files_name_list = []
        async for path, info in self.ftp.list(directory):
            # print(f"{'📁' if info["type"] == "directory" else '📄'} {path.name} - {info["size"]} bytes - {datetime.strptime(info["modify"], "%Y%m%d%H%M%S")}")
            files_name_list.append({
                'file_name': path.name,
                'modify': datetime.strptime(info["modify"], "%Y%m%d%H%M%S")
            })
        # Сортировка от новых к старым (reverse=True)
        files_name_list.sort(key=lambda x: x['modify'], reverse=True)
        return files_name_list[0]['file_name']


# Использование
if __name__ == "__main__":
    async def main():
        ftp = FtpFileManager("192.168.1.2", 2121)
        await ftp.connect()
        directory_remote = '/DCIM/Screenshots/'
        directory_local = './images/'
        # await ftp.list(directory)
        name_of_last_modified_file = await ftp.get_name_of_last_modified_file(directory_remote)
        print(name_of_last_modified_file)
        await ftp.download(f'{directory_remote}{name_of_last_modified_file}', f'{directory_local}{name_of_last_modified_file}')
        # Создаем и загружаем файл
        # with open("test.txt", "w") as f:
        #     f.write("Hello Async FTP!")
        # await ftp.upload("test.txt", "test.txt")
        #
        # # Скачиваем
        # await ftp.download("test.txt", "downloaded.txt")

        await ftp.disconnect()


    asyncio.run(main())