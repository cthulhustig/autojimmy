import gui
from PyQt5 import QtCore

# This control is intended to be used to embed a spinbox in a table
class EmbeddedSpinBox(gui.SpinBoxEx):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(self, parent = None):
        super().__init__(parent)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(EmbeddedSpinBox._NoWheelFilter)

class EmbeddedNullableSpinBox(gui.NullableSpinBox):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(self, parent = None):
        super().__init__(parent)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(EmbeddedSpinBox._NoWheelFilter)