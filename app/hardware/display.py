from abc import ABC, abstractmethod

from app.models.display import Display


class DisplayController(ABC):

    @abstractmethod
    def set_displays(self, displays: list[Display]) -> None:
        pass

    @abstractmethod
    def switch_input(self, display_id: str, input_id: str) -> None:
        pass

    @abstractmethod
    def set_brightness(self, display_id: str, brightness: int) -> None:
        pass


class DisplayDiscovery(ABC):

    @abstractmethod
    def get_displays(self) -> list[Display]:
        pass