import app
import enum
import gui
import typing
from PyQt5 import QtCore, QtGui, QtWidgets

class _ChipFrame(QtWidgets.QFrame):
    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(self.palette().color(QtGui.QPalette.ColorRole.Highlight))
        rect = QtCore.QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        radius = rect.height() / 2
        painter.drawRoundedRect(rect, radius, radius)
        event.accept()

class ChipList(QtWidgets.QWidget):
    # Triggered any time list of chips changes
    chipsChanged = QtCore.pyqtSignal()

    # Triggered when the list of chips is changed by the user
    chipsEdited = QtCore.pyqtSignal()

    def __init__(
            self,
            options: typing.Optional[typing.Collection[str]] = None,
            current: typing.Optional[typing.Collection[str]] = None,
            allowDuplicates: bool = False,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._options = list(options) if options else []
        self._chips = []
        self._allowDuplicates = allowDuplicates

        self._addMenu = QtWidgets.QMenu()
        self._addMenu.aboutToShow.connect(self._populateAddMenu)
        self._addMenu.triggered.connect(self._handleUserAddAction)

        self._addButton = gui.ToolButtonEx()
        self._addButton.setIcon(gui.loadIcon(gui.Icon.Plus))
        self._addButton.setMenu(self._addMenu)
        self._addButton.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        # Don't display the right click context menu if the user right clicks on the add button
        self._addButton.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.PreventContextMenu)
        # Hide the dropdown arrow a QToolButton usually has when in InstantPopup
        # mode as it's redundant
        self._addButton.setStyleSheet('QToolButton::menu-indicator { image: none; width: 0px; }')

        self._flowLayout = gui.FlowLayout()
        self._flowLayout.addWidget(self._addButton)

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(self._flowLayout)
        self.setLayout(layout)
        # Keep wrapped chip rows at their natural height instead of filling vertical slack.
        # This helps prevent jitter when expanding/collapsing widgets that are in the same
        # scroll area as this widget
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed)

        self.setCurrentChips(current if current is not None else [])
        self._updateMinimumHeight(self.width())

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width():
            self._updateMinimumHeight(event.size().width())

    def currentChips(self) -> typing.List[str]:
        return list(self._chips)

    def setCurrentChips(self, chips: typing.Iterable[str]) -> None:
        filtered = []
        for chip in chips:
            if chip not in self._options:
                continue
            if not self._allowDuplicates and chip in filtered:
                continue
            filtered.append(chip)

        if filtered == self._chips:
            return

        self._chips = filtered
        self._rebuildChips()
        self._updateMinimumHeight(self.width())
        self._addButton.setEnabled(self._allowDuplicates or (len(self._chips) < len(self._options)))
        self.chipsChanged.emit()

    def options(self) -> typing.List[str]:
        return list(self._options)

    def setOptions(self, options: typing.Iterable[str]) -> None:
        self._options = list(options)
        # Apply the current chips again as some may have become invalid
        self.setCurrentChips(self._chips)

    def allowDuplicates(self) -> bool:
        return self._allowDuplicates

    def setAllowDuplicates(self, allow: bool) -> None:
        self._allowDuplicates = allow
        # Apply the current chips again as some may have become invalid
        self.setCurrentChips(self._chips)

    def clear(self) -> None:
        self.setCurrentChips([])

    def _populateAddMenu(self) -> None:
        self._addMenu.clear()
        available = self._options if self._allowDuplicates else [c for c in self._options if c not in self._chips]
        for chip in available:
            action = self._addMenu.addAction(chip)
            action.setData(chip)

    def _rebuildChips(self) -> None:
        while self._flowLayout.count():
            item = self._flowLayout.takeAt(0)
            if item and item.widget() is not self._addButton:
                item.widget().deleteLater()

        interfaceScale = app.Config.instance().value(option=app.ConfigOption.InterfaceScale)
        chipMargins = (
            int(6 * interfaceScale),
            int(2 * interfaceScale),
            int(4 * interfaceScale),
            int(2 * interfaceScale))
        chipSpacing = int(4 * interfaceScale)
        removeIconSize = QtCore.QSize(
            int(12 * interfaceScale),
            int(12 * interfaceScale))
        removeButtonSize = (
            int(16 * interfaceScale),
            int(16 * interfaceScale))

        self._flowLayout.addWidget(self._addButton)

        for index, chip in enumerate(self._chips):
            chipFrame = _ChipFrame(self)
            chipFrame.setProperty('index', index)
            chipFrame.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
            chipFrame.setStyleSheet(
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
            chipLayout.setContentsMargins(*chipMargins)
            chipLayout.setSpacing(chipSpacing)

            label = QtWidgets.QLabel(chip)
            chipLayout.addWidget(label, alignment=QtCore.Qt.AlignmentFlag.AlignVCenter)

            removeButton = QtWidgets.QToolButton()
            removeButton.setIcon(gui.loadIcon(gui.Icon.Cross))
            removeButton.setIconSize(removeIconSize)
            removeButton.setFixedSize(*removeButtonSize)
            removeButton.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly)
            removeButton.setAutoRaise(True)
            removeButton.setToolTip(f'Remove {chip}')
            removeButton.setAccessibleName(f'Remove {chip}')
            removeButton.setProperty('index', index)
            removeButton.clicked.connect(self._handleUserRemoveClicked)
            chipLayout.addWidget(removeButton, alignment=QtCore.Qt.AlignmentFlag.AlignVCenter)

            chipFrame.setLayout(chipLayout)

            # Make the chip retain its size hint while hidden. This is needed to
            # prevent an issue where, for a brief time after the chip is added to
            # the FlowLayout, the QWidgetItem that represents it in the layout
            # has the wrong size hint. This is problematic because immediately after
            # _rebuildChips returns, _updateMinimumHeight size is called. It calls
            # heightForWidth on the flow widget to work out what height the chip
            # list should be but, without the correct sizeHint, it would return
            # the wrong value
            chipSizePolicy = chipFrame.sizePolicy()
            chipSizePolicy.setRetainSizeWhenHidden(True)
            chipFrame.setSizePolicy(chipSizePolicy)

            self._flowLayout.addWidget(chipFrame)

    def _updateMinimumHeight(self, width: int) -> None:
        flowMargins = self._flowLayout.contentsMargins()
        flowWidth = max(0, width - flowMargins.left() - flowMargins.right())
        height = self._flowLayout.heightForWidth(flowWidth)
        height += flowMargins.top() + flowMargins.bottom()

        layoutMargins = self.layout().contentsMargins()
        height += layoutMargins.top() + layoutMargins.bottom()
        self.setMinimumHeight(height)

    def contextMenuEvent(self, event: QtGui.QContextMenuEvent) -> None:
        menu = QtWidgets.QMenu(self)

        child = self.childAt(event.pos())
        while child is not None and child.parentWidget() is not self:
            child = child.parentWidget()

        if isinstance(child, _ChipFrame):
            index = child.property('index')
            if isinstance(index, int) and index < len(self._chips):
                changeToMenu = menu.addMenu('Change To')
                for option in self._options:
                    if option == self._chips[index]:
                        continue
                    if not self._allowDuplicates and option in self._chips:
                        continue
                    changeAction = changeToMenu.addAction(option)
                    changeAction.setData(option)
                    changeAction.setProperty('index', index)
                    changeAction.triggered.connect(self._handleUserChangeAction)
                changeToMenu.setEnabled(not changeToMenu.isEmpty())

                removeChipAction = menu.addAction(f'Remove')
                removeChipAction.setData(index)
                removeChipAction.triggered.connect(self._handleUserRemoveAction)

                menu.addSeparator()

        removeAllAction = menu.addAction('Remove All')
        removeAllAction.setEnabled(bool(self._chips))
        removeAllAction.triggered.connect(self._handleUserRemoveAll)
        event.accept()
        menu.exec(event.globalPos())

    def _handleUserAddAction(self, action: QtWidgets.QAction) -> None:
        self.setCurrentChips([*self._chips, action.data()])
        self.chipsEdited.emit()

    def _handleUserRemoveAction(self) -> None:
        action = self.sender()
        if not isinstance(action, QtWidgets.QAction):
            return
        index = action.data()
        if not isinstance(index, int):
            return
        self._removeChipAt(index)

    def _handleUserChangeAction(self) -> None:
        action = self.sender()
        if not isinstance(action, QtWidgets.QAction):
            return

        index = action.property('index')
        option = action.data()
        if not isinstance(index, int) or index < 0 or index >= len(self._chips):
            return
        if not isinstance(option, str) or option not in self._options:
            return
        if option == self._chips[index]:
            return
        if not self._allowDuplicates and option in self._chips:
            return

        updated = list(self._chips)
        updated[index] = option
        self.setCurrentChips(updated)
        self.chipsEdited.emit()

    def _removeChipAt(self, index: int) -> None:
        if index < 0 or index >= len(self._chips):
            return
        updated = [chip for i, chip in enumerate(self._chips) if i != index]
        self.setCurrentChips(updated)
        self.chipsEdited.emit()

    def _handleUserRemoveClicked(self) -> None:
        button = self.sender()
        if not isinstance(button, QtWidgets.QToolButton):
            return
        index = button.property('index')
        if not isinstance(index, int):
            return
        self._removeChipAt(index)

    def _handleUserRemoveAll(self) -> None:
        if not self._chips:
            return
        self.clear()
        self.chipsEdited.emit()

E = typing.TypeVar("E", bound=enum.Enum)
class EnumChipList(ChipList, typing.Generic[E]):
    def __init__(
            self,
            enumType: typing.Type[E],
            current: typing.Optional[typing.Iterable[E]] = None,
            textMapping: typing.Optional[typing.Mapping[E, str]] = None,
            allowDuplicates: bool = False,
            parent: typing.Optional[QtWidgets.QWidget] = None):
        super().__init__(
            allowDuplicates=allowDuplicates,
            parent=parent)
        self._enumType = enumType
        self._enumToChip = dict(textMapping) if textMapping is not None else {e: e.v for e in enumType}
        self._chipToEnum = {v: k for k, v in self._enumToChip.items()}

        self.setOptions([self._enumToChip[e] for e in enumType])
        self.setCurrentEnums(current)

    def currentEnums(self) -> typing.List[E]:
        enums = []
        for c in self.currentChips():
            e = self._chipToEnum.get(c)
            if e is not None:
                enums.append(e)
        return enums

    def setCurrentEnums(self, enums: typing.Optional[typing.Iterable[E]]) -> None:
        chips = []
        if enums is not None:
            for e in enums:
                if not isinstance(e, self._enumType):
                    continue
                c = self._enumToChip.get(e)
                if c is not None:
                    chips.append(c)
        self.setCurrentChips(chips)
