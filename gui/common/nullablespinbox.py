import gui
import logging
import typing
from PyQt5 import QtWidgets, QtGui, QtCore


class NullableSpinBox(gui.SpinBoxEx):
    _StateVersion = 'NullableSpinBox_v1'

    def __init__(self, parent=None):
        super().__init__(parent)

        self._valueIsNone = False

    def value(self) -> typing.Optional[int]:
        if self._valueIsNone:
            return None
        return super().value()

    def setValue(self, value: typing.Optional[int]) -> None:
        self._valueIsNone = value is None

        if value is not None:
            super().setValue(value)

        self.lineEdit().setText(
            '' if self._valueIsNone else str(super().value()))

    def textFromValue(self, value: int) -> str:
        if self._valueIsNone:
            return ''

        return super().textFromValue(value)

    def valueFromText(self, text: str) -> int:
        if not text.strip():
            return 0

        return super().valueFromText(text)

    def validate(self, text: str, pos: int) -> typing.Tuple[QtGui.QValidator.State, str, int]:
        self._valueIsNone = not len(text.strip())
        if self._valueIsNone:
            return (QtGui.QValidator.State.Acceptable, text, pos)

        return super().validate(text, pos)

    def interpretText(self):
        if not self.lineEdit().text().strip():
            self._valueIsNone = True
            self.lineEdit().setText('')
            return

        self._valueIsNone = False
        super().interpretText()

    def focusOutEvent(self, event):
        if not self.lineEdit().text().strip():
            self._valueIsNone = True
            self.lineEdit().setText('')
        else:
            self._valueIsNone = False
            super().interpretText()

        super(gui.SpinBoxEx, self).focusOutEvent(event)

    def stepBy(self, steps):
        if self._valueIsNone:
            self.setValue(self.minimum())
            return
        return super().stepBy(steps)

    def saveState(self) -> QtCore.QByteArray:
        state = QtCore.QByteArray()
        stream = QtCore.QDataStream(state, QtCore.QIODevice.OpenModeFlag.WriteOnly)
        stream.writeQString(NullableSpinBox._StateVersion)

        stream.writeBool(self._valueIsNone)
        if not self._valueIsNone:
            stream.writeInt32(self.value())

        return state

    def restoreState(
            self,
            state: QtCore.QByteArray
            ) -> bool:
        stream = QtCore.QDataStream(state, QtCore.QIODevice.OpenModeFlag.ReadOnly)
        version = stream.readQString()
        if version != NullableSpinBox._StateVersion:
            # Wrong version so unable to restore state safely
            logging.debug(f'Failed to restore SpinBoxEx state (Incorrect version)')
            return False

        self._valueIsNone = stream.readBool()
        if not self._valueIsNone:
            self.setValue(stream.readInt32())
        return True
