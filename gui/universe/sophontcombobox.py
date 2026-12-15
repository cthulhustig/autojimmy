import astronomer
import gui
import typing
from PyQt5 import QtCore

class SophontComboBox(gui.AutoCompleteComboBox):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(
            self,
            sophonts = typing.Iterable[astronomer.Sophont],
            allowNone = False,
            parent = None
            ) -> None:
        super().__init__(allowNone=allowNone, parent=parent)

        self._sophonts = SophontComboBox._sortSophonts(sophonts)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(SophontComboBox._NoWheelFilter)

        self._syncItems()

    def setSophonts(self, sophonts: typing.Iterable[astronomer.Sophont]) -> None:
        sorted = SophontComboBox._sortSophonts(sophonts)
        if sorted == self._sophonts:
            return

        self._sophonts = sorted
        self._syncItems()

    def currentSophont(self) -> typing.Optional[astronomer.Sophont]:
        return self.currentUserData()

    def setCurrentSophont(
            self,
            sophont: typing.Optional[astronomer.Sophont]
            ) -> None:
        self.setCurrentByUserData(sophont)

    def sophontByIndex(self, index: int) -> typing.Optional[astronomer.Sophont]:
        return self.userDataByIndex(index)

    def _syncItems(self) -> None:
        oldCurrentIndex = self.currentIndex()
        oldCurrentText = self.currentText()
        oldCurrentSophont = self.currentSophont()
        oldCurrentEntityId = oldCurrentSophont.entityId() if oldCurrentSophont is not None else None

        with gui.SignalBlocker(self):
            indexOffset = 1 if self._allowNone else 0
            requiredItems = len(self._sophonts) + indexOffset

            while self.count() > requiredItems:
                self.removeItem(self.count() - 1)

            for index, sophont in enumerate(self._sophonts):
                if index < self.count():
                    insertIndex = index + indexOffset
                    self.setItemText(insertIndex, sophont.name())
                    self.setUserData(insertIndex, sophont)
                else:
                    self.addItem(sophont.name(), sophont)

            newCurrentIndex = self.currentIndex()
            newCurrentText = self.currentText()
            newCurrentSophont = self.currentSophont()
            newCurrentEntityId = newCurrentSophont.entityId() if newCurrentSophont is not None else None
            if newCurrentEntityId != oldCurrentEntityId:
                targetIndex = 0 # Select the first item if the old selection isn't found
                for index in range(self.count()):
                    sophont = self.sophontByIndex(index)
                    entityId = sophont.entityId() if sophont is not None else None

                    if entityId == oldCurrentEntityId:
                        targetIndex = index
                        break

                self.setCurrentIndex(targetIndex)
                newCurrentIndex = self.currentIndex()
                newCurrentText = self.currentText()

        # Manually generate the signals if appropriate
        if oldCurrentIndex != newCurrentIndex:
            self.currentIndexChanged.emit(newCurrentIndex)

        if oldCurrentText != newCurrentText:
            self.currentTextChanged.emit(newCurrentText)

    @staticmethod
    def _sortSophonts(
            sophonts: typing.Iterable[astronomer.Sophont]
            ) -> typing.List[astronomer.Sophont]:
        return sorted(sophonts, key=lambda sophont: sophont.name().lower())