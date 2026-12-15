import astronomer
import gui
import typing
from PyQt5 import QtCore

class ZoneComboBox(gui.AutoCompleteComboBox):
    _NoWheelFilter = gui.NoWheelEventUnlessFocusedFilter()

    def __init__(
            self,
            allowNone = False,
            parent = None
            ) -> None:
        super().__init__(allowNone=allowNone, parent=parent)

        self.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.installEventFilter(ZoneComboBox._NoWheelFilter)

        for zone in astronomer.ZoneType:
            self.addItem(astronomer.zoneTypeDescription(zone), zone)

    def currentZone(self) -> typing.Optional[astronomer.ZoneType]:
        return self.currentUserData()

    def setCurrentZone(self, zone: typing.Optional[astronomer.ZoneType]) -> None:
        self.setCurrentByUserData(zone)