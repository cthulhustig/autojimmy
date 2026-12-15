import gui
from PyQt5 import QtCore

class SystemWorldsSpinBox(gui.NullableSpinBox):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(self, parent = None):
        super().__init__(parent)

        self.setMinimum(0)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(SystemWorldsSpinBox._NoWheelFilter)