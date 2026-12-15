import astronomer
import gui
import typing
from PyQt5 import QtCore

class AllegianceComboBox(gui.AutoCompleteComboBox):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(
            self,
            allegiances = typing.Iterable[astronomer.Allegiance],
            allowNone = False,
            parent = None
            ) -> None:
        super().__init__(allowNone=allowNone, parent=parent)

        self._allegiances = AllegianceComboBox._sortAllegiances(allegiances)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(AllegianceComboBox._NoWheelFilter)

        self._syncItems()

    def setAllegiances(self, allegiances: typing.Iterable[astronomer.Allegiance]) -> None:
        sorted = AllegianceComboBox._sortAllegiances(allegiances)
        if sorted == self._allegiances:
            return

        self._allegiances = sorted
        self._syncItems()

    def currentAllegiance(self) -> typing.Optional[astronomer.Allegiance]:
        return self.currentUserData()

    def setCurrentAllegiance(
            self,
            allegiance: typing.Optional[astronomer.Allegiance]
            ) -> None:
        self.setCurrentByUserData(allegiance)

    def allegianceByIndex(self, index: int) -> typing.Optional[astronomer.Allegiance]:
        return self.userDataByIndex(index)

    def _syncItems(self) -> None:
        oldCurrentIndex = self.currentIndex()
        oldCurrentText = self.currentText()
        oldCurrentAllegiance = self.currentAllegiance()
        oldCurrentEntityId = oldCurrentAllegiance.entityId() if oldCurrentAllegiance is not None else None

        with gui.SignalBlocker(self):
            indexOffset = 1 if self._allowNone else 0
            requiredItems = len(self._allegiances) + indexOffset

            while self.count() > requiredItems:
                self.removeItem(self.count() - 1)

            for index, allegiance in enumerate(self._allegiances):
                if index < self.count():
                    insertIndex = index + indexOffset
                    self.setItemText(insertIndex, allegiance.name())
                    self.setUserData(insertIndex, allegiance)
                else:
                    self.addItem(allegiance.name(), allegiance)

            newCurrentIndex = self.currentIndex()
            newCurrentText = self.currentText()
            newCurrentAllegiance = self.currentAllegiance()
            newCurrentEntityId = newCurrentAllegiance.entityId() if newCurrentAllegiance is not None else None
            if newCurrentEntityId != oldCurrentEntityId:
                targetIndex = 0 # Select the first item if the old selection isn't found
                for index in range(self.count()):
                    allegiance = self.allegianceByIndex(index)
                    entityId = allegiance.entityId() if allegiance is not None else None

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
    def _sortAllegiances(
            allegiances: typing.Iterable[astronomer.Allegiance]
            ) -> typing.List[astronomer.Allegiance]:
        return sorted(allegiances, key=lambda allegiance: allegiance.name().lower())