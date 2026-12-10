import gui
from PyQt5 import QtWidgets, QtCore, QtGui

# This control is intended to be used to embed a checkbox in a table
class EmbeddedCheckBox(QtWidgets.QWidget):
    stateChanged = QtCore.pyqtSignal([int])
    clicked = QtCore.pyqtSignal([bool])
    toggled = QtCore.pyqtSignal([bool])

    def __init__(self) -> None:
        super().__init__()

        self._checkBox = gui.CheckBoxEx()
        self._checkBox.stateChanged.connect(self.stateChanged.emit)
        self._checkBox.clicked.connect(self.clicked.emit)
        self._checkBox.toggled.connect(self.toggled.emit)

        if gui.isDarkModeEnabled():
            # In dark mode put an outline around the check box as they have a tendency to blend into
            # the background
            palette = self._checkBox.palette()
            palette.setColor(
                QtGui.QPalette.ColorGroup.Active,
                self.backgroundRole(),
                palette.color(QtGui.QPalette.ColorRole.WindowText))
            self._checkBox.setPalette(palette)

        layout = QtWidgets.QHBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._checkBox)

        self.setLayout(layout)

    def isChecked(self) -> bool:
        return self._checkBox.isChecked()

    def setChecked(self, checked: bool) -> None:
        self._checkBox.setChecked(checked)