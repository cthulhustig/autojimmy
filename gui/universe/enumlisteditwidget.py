import enum
import gui
import typing
from PyQt5 import QtCore, QtGui, QtWidgets

class _EnumListEditChip(QtWidgets.QFrame):
    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(self.palette().color(QtGui.QPalette.ColorRole.Highlight))
        rect = QtCore.QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        radius = rect.height() / 2
        painter.drawRoundedRect(rect, radius, radius)
        event.accept()

class EnumListEditWidget(QtWidgets.QWidget):
    # Triggered any time list of enums changes
    enumsChanged = QtCore.pyqtSignal()

    # Triggered when the list of enums is changed by the user
    enumsEdited = QtCore.pyqtSignal()

    def __init__(
            self,
            type: typing.Type[enum.Enum],
            enums: typing.Optional[typing.Iterable[enum.Enum]] = None,
            options: typing.Optional[typing.Iterable[enum.Enum]] = None,
            textMap: typing.Optional[typing.Mapping[enum.Enum, str]] = None,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._type = type
        self._options = list(dict.fromkeys(options if options is not None else type))
        if any(not isinstance(value, self._type) for value in self._options):
            raise TypeError('All options must be members of the enum type')
        self._textMap = textMap or {}
        self._enums: typing.List[enum.Enum] = []

        self._addMenu = QtWidgets.QMenu()
        self._addMenu.aboutToShow.connect(self._populateAddMenu)
        self._addMenu.triggered.connect(self._handleAddAction)

        self._addButton = gui.ToolButtonEx()
        self._addButton.setIcon(gui.loadIcon(gui.Icon.Plus))
        self._addButton.setMenu(self._addMenu)
        self._addButton.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        # Hide the dropdown arrow a QToolButton usually has when in InstantPopup
        # mode as it's redundant
        self._addButton.setStyleSheet('QToolButton::menu-indicator { image: none; width: 0px; }')

        self._flowLayout = gui.FlowLayout()
        self._flowLayout.addWidget(self._addButton)

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(self._flowLayout)
        self.setLayout(layout)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Preferred)

        self.setCurrentEnums(enums if enums is not None else [])

    def currentEnums(self) -> typing.List[enum.Enum]:
        return list(self._enums)

    def setCurrentEnums(self, enums: typing.Iterable[enum.Enum]) -> None:
        updatedEnums = []
        for value in enums:
            if not isinstance(value, self._type) or value not in self._options:
                raise ValueError(f'Unsupported enum value: {value!r}')
            if value not in updatedEnums:
                updatedEnums.append(value)

        if updatedEnums == self._enums:
            return

        self._enums = updatedEnums
        self._rebuildChips()
        self._addButton.setEnabled(len(self._enums) < len(self._options))
        self.enumsChanged.emit()

    def _populateAddMenu(self) -> None:
        self._addMenu.clear()
        availableEnums = [value for value in self._options if value not in self._enums]
        for value in availableEnums:
            action = self._addMenu.addAction(self._displayText(value))
            action.setData(value)

    def _addEnum(self, value: enum.Enum) -> None:
        self.setCurrentEnums([*self._enums, value])
        self.enumsEdited.emit()

    def _removeEnum(self, value: enum.Enum) -> None:
        self.setCurrentEnums([item for item in self._enums if item != value])
        self.enumsEdited.emit()

    def _rebuildChips(self) -> None:
        while self._flowLayout.count():
            item = self._flowLayout.takeAt(0)
            if item and item.widget() is not self._addButton:
                item.widget().deleteLater()

        for value in self._enums:
            chip = _EnumListEditChip(self)
            chip.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
            chip.setStyleSheet(
                'QLabel {'
                ' color: palette(highlighted-text);'
                ' background-color: transparent;'
                '}'
                'QToolButton {'
                ' border: none;'
                ' padding: 0px;'
                ' background-color: transparent;'
                '}')

            chipLayout = QtWidgets.QHBoxLayout()
            chipLayout.setContentsMargins(6, 2, 4, 2)
            chipLayout.setSpacing(4)

            label = QtWidgets.QLabel(self._displayText(value))
            chipLayout.addWidget(label, alignment=QtCore.Qt.AlignmentFlag.AlignVCenter)

            removeButton = QtWidgets.QToolButton()
            removeButton.setIcon(gui.loadIcon(gui.Icon.Cross))
            removeButton.setIconSize(QtCore.QSize(12, 12))
            removeButton.setFixedSize(16, 16)
            removeButton.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly)
            removeButton.setAutoRaise(True)
            removeButton.setToolTip(f'Remove {self._displayText(value)}')
            removeButton.setAccessibleName(f'Remove {self._displayText(value)}')
            removeButton.setProperty('enumValue', value)
            removeButton.clicked.connect(self._handleRemoveButtonClicked)
            chipLayout.addWidget(removeButton, alignment=QtCore.Qt.AlignmentFlag.AlignVCenter)

            chip.setLayout(chipLayout)
            self._flowLayout.addWidget(chip)

        self._flowLayout.addWidget(self._addButton)

    def _displayText(self, value: enum.Enum) -> str:
        return self._textMap.get(value, str(value.value))

    def _handleAddAction(self, action: QtWidgets.QAction) -> None:
        self._addEnum(action.data())

    def _handleRemoveButtonClicked(self) -> None:
        button = self.sender()
        if not isinstance(button, QtWidgets.QToolButton):
            raise RuntimeError('Remove button signal received from unexpected sender')
        value = button.property('enumValue')
        if not isinstance(value, enum.Enum):
            raise RuntimeError('Remove button does not contain a valid enum value')
        self._removeEnum(value)
