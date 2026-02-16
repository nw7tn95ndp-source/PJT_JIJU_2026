from abc import ABC, abstractmethod
import logging


class EmailProvider(ABC):
    @abstractmethod
    def send(self, to: list[str], subject: str, body: str):
        raise NotImplementedError


class DevLogEmailProvider(EmailProvider):
    def send(self, to: list[str], subject: str, body: str):
        logging.info("[DEV_EMAIL] to=%s subject=%s body=%s", to, subject, body)
