import random

from app.db.models import CategoryEnum, Dictionary
from app.db.session import Session


class Game:
    """Состояние игры пользователя: категория, текущее слово, очки и пул слов."""

    __game_start: bool
    __category: str | None
    __current_word_eng: str | None
    __current_word_rus: str | None
    __words: dict[str, str]
    __counter_win: int

    def __init__(self, game_start: bool):
        """Создаёт новую игру с пустым пулом слов и нулевым результатом."""
        self.__game_start = game_start
        self.__category = None
        self.__current_word_eng = None
        self.__current_word_rus = None
        self.__words = {}
        self.__counter_win = 0

    @property
    def game_start(self) -> bool:
        """Флаг старта игры (на будущее/для расширения логики)."""
        return self.__game_start

    @game_start.setter
    def game_start(self, game_start: bool) -> None:
        self.__game_start = game_start

    @property
    def category(self) -> str | None:
        """Текущая категория (по-русски)."""
        return self.__category

    @category.setter
    def category(self, category: str) -> None:
        self.__category = category

    @property
    def current_word_rus(self) -> str | None:
        """Правильный перевод текущего слова."""
        return self.__current_word_rus

    @current_word_rus.setter
    def current_word_rus(self, current_word_rus: str | None) -> None:
        self.__current_word_rus = current_word_rus

    @property
    def current_word_eng(self) -> str | None:
        """Текущее слово на английском."""
        return self.__current_word_eng

    @current_word_eng.setter
    def current_word_eng(self, current_word_eng: str | None) -> None:
        self.__current_word_eng = current_word_eng

    @property
    def words(self) -> dict[str, str]:
        """Пул слов: eng -> rus."""
        return self.__words

    @words.setter
    def words(self, words: dict[str, str]) -> None:
        self.__words = words

    @property
    def counter_win(self) -> int:
        """Счёт: количество правильных ответов."""
        return self.__counter_win

    def mark_win(self) -> None:
        """Увеличивает счёт на 1 при правильном ответе."""
        self.__counter_win += 1

    def fill_in_list_by_category(self, category: str) -> None:
        """
        Загружает слова из БД по категории из callback_data.
        category ожидается вида: 'category_Существительные'.
        """
        category_ru = category.split("_", 1)[1]
        self.category = category_ru

        try:
            category_enum = CategoryEnum(category_ru)
        except ValueError:
            self.words = {}
            self.current_word_eng = None
            self.current_word_rus = None
            return

        with Session() as session:
            rows = (
                session.query(Dictionary)
                .filter(Dictionary.category == category_enum)
                .limit(100)
                .all()
            )

        self.words = {row.eng_word: row.rus_word for row in rows}
        self.current_word_eng = None
        self.current_word_rus = None

    def random_word(self) -> str | None:
        """
        Выбирает случайное слово из пула и удаляет его, чтобы не повторялось.
        Возвращает english word или None, если слов больше нет.
        """
        if not self.words:
            self.current_word_eng = None
            self.current_word_rus = None
            return None

        self.current_word_eng, self.current_word_rus = random.choice(list(self.words.items()))
        self.words.pop(self.current_word_eng, None)
        return self.current_word_eng