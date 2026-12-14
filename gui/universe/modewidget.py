import astronomer
import azathoth
import collections
import common
import gui
import logging
import survey
import traveller
import typing
from PyQt5 import QtCore, QtWidgets, QtGui

class ModeWidget(QtWidgets.QWidget):
    commandExecuted = QtCore.pyqtSignal()

    _DelayedEditMs = 1000

    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            mapWidget: gui.MapWidgetEx,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._universe = universe
        self._mapWidget = mapWidget

        azathoth.UniverseEditor.instance().addPostUpdateObserver(self._handleUniverseContentChanged)

    def __del__(self) -> None:
        azathoth.UniverseEditor.instance().removeObserver(self._handleUniverseContentChanged)

    def activateMode(self) -> None:
        pass

    def deactivateMode(self) -> None:
        pass

    def setUniverse(self, universe: azathoth.EditableUniverse) -> None:
        if universe is self._universe:
            return

        self._universe = universe

    def _handleUniverseContentChanged(
            self,
            universe: azathoth.EditableUniverse,
            changeEvent: azathoth.ChangeEvent
            ) -> None:
        pass
