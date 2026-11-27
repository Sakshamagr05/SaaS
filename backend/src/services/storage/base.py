
from abc import ABC, abstractmethod


class BaseStorage(ABC):

    @abstractmethod
    def generate_upload_url(
        self,
        storage_key: str,
        content_type: str,
        expires_in: int = 900
    ) -> str:
        pass

    @abstractmethod
    def generate_download_url(
        self,
        storage_key: str,
        expires_in: int = 900
    ) -> str:
        pass

    @abstractmethod
    def delete_file(
        self,
        storage_key: str
    ) -> None:
        pass

    @abstractmethod
    def file_exists(
        self,
        storage_key: str
    ) -> bool:
        pass
