from enum import Enum
from dataclasses import dataclass, field
from typing import Any
import time


class MessageType(Enum):
    INITIALIZATION = 'Инициализация'
    CREATE_ACTOR = 'Создание актора'

    # Пекарня
    ALLOCATOR_READY = 'Распределитель готов'
    ALLOCATION_REQUEST = 'Запрос распределения'
    ALLOCATION_RESPONSE = 'Ответ распределения'
    PRODUCTION_REPORT = 'Отчёт о выпуске'
    ROUND_FINISHED = 'Работа завершена'

    CFP = 'Call for Proposals'
    BID = 'Заявка пекаря'
    COUNTER = 'Контрпредложение'
    ACCEPT = 'Принятие'
    REJECT = 'Отклонение'
    DEAL = 'Сделка заключена'


@dataclass
class Message:
    msg_type: MessageType
    msg_body: Any
    msg_time: float = field(default_factory=time.time)