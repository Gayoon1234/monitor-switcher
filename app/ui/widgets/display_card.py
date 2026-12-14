from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QFrame,
    QSlider,
    QVBoxLayout,
)
from app.services.theme_service import get_stable_card_color
from app.ui.widgets.action_icons import set_connected_status_icon


class DisplayCard(QFrame):

    def __init__(self, display, display_service):
        super().__init__()

        self.display = display
        self.display_service = display_service
        self.setProperty(
            "cardColor",
            get_stable_card_color(display.id),
        )

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        self.setObjectName("displayCard")

        self.name = QLabel(self.display.name)
        self.name.setObjectName("cardTitle")
        self.name.setWordWrap(True)

        self.status = QLabel()
        self.status.setObjectName("deviceStatus")
        self.status.setProperty("connectionState", "connected")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        set_connected_status_icon(self.status)

        header = QHBoxLayout()
        header.addWidget(self.name, 1)
        header.addWidget(self.status)

        self.current_input = QLabel(
            f"Current input: {self.display.current_input or 'Unknown'}"
        )
        self.current_input.setObjectName("mutedText")

        self.input_selector = QComboBox()

        for display_input in self.display.inputs:
            self.input_selector.addItem(display_input.input_id)

        if self.display.current_input:
            index = self.input_selector.findText(
                self.display.current_input
            )

            if index >= 0:
                self.input_selector.setCurrentIndex(index)

        self.input_selector.setEnabled(bool(self.display.inputs))
        self.input_selector.setToolTip(
            "Select the display input to switch to."
        )
        self.input_selector.currentTextChanged.connect(
            self._switch_input
        )

        self.brightness_label = QLabel()
        self.brightness_label.setObjectName("mutedText")
        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setRange(0, 100)
        self.brightness_slider.setTracking(False)
        self.brightness_slider.setEnabled(
            self.display.brightness is not None
        )
        self.brightness_slider.setToolTip(
            "Adjust brightness using DDC/CI."
        )
        if self.display.brightness is not None:
            self.brightness_slider.setValue(self.display.brightness)
            self._update_brightness_label(self.display.brightness)
        else:
            self.brightness_label.setText("Brightness unavailable")
            self.brightness_slider.setToolTip(
                "Brightness control is unavailable for this display."
            )
        self.brightness_slider.sliderMoved.connect(
            self._update_brightness_label
        )
        self.brightness_slider.valueChanged.connect(
            self._set_brightness
        )

        layout.addLayout(header)
        layout.addWidget(self.current_input)
        layout.addWidget(QLabel("Switch input"))
        layout.addWidget(self.input_selector)
        layout.addWidget(self.brightness_label)
        layout.addWidget(self.brightness_slider)

    def _switch_input(self, input_id):
        if input_id == self.display.current_input:
            return

        self.display_service.switch_input(
            self.display.id,
            input_id,
        )

        self.display.current_input = input_id

        self.current_input.setText(
            f"Current input: {input_id}"
        )

    def _update_brightness_label(self, brightness):
        self.brightness_label.setText(f"Brightness: {brightness}%")

    def _set_brightness(self, brightness):
        if brightness == self.display.brightness:
            return

        self.display_service.set_brightness(
            self.display.id,
            brightness,
        )
        self.display.brightness = brightness
        self._update_brightness_label(brightness)