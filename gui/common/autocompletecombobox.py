import gui
import logging
import typing
from PyQt5 import QtCore, QtGui, QtWidgets

class AutoCompleteComboBox(gui.ComboBoxEx):
    # NOTE: This state string doesn't match the class name so the user doesn't
    # lose the last selected history due to the updates made to add dead space
    # support. It was already writing a sector hex so previous data should load
    # correctly
    _StateVersion = 'AutoCompleteComboBox_v1'

    _NoneItemString = '<None>'

    def __init__(
            self,
            allowNone: bool = False,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ):
        super().__init__(parent)

        self._allowNone = allowNone
        self._lastSelectedIndex = -1

        self._completerModel = QtGui.QStandardItemModel()

        self._completer = QtWidgets.QCompleter()
        self._completer.setCaseSensitivity(QtCore.Qt.CaseSensitivity.CaseInsensitive)
        # I don't completely understand what unfiltered does compared to the standard popup but
        # using it fixed an issue I was seeing where in some cases the completer would automatically
        # select the first entry in the list when scrolling through with the cursor keys but wouldn't
        # call activate.
        self._completer.setCompletionMode(
            QtWidgets.QCompleter.CompletionMode.UnfilteredPopupCompletion)
        self._completer.setCompletionRole(QtCore.Qt.ItemDataRole.DisplayRole)
        self._completer.setModel(self._completerModel)

        self.setEditable(True)
        self.setInsertPolicy(QtWidgets.QComboBox.InsertPolicy.NoInsert)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed)
        self.setCompleter(self._completer)
        self.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self.installEventFilter(self)
        self.editTextChanged.connect(self._updateCompleter)
        self.currentIndexChanged.connect(self._currentIndexChanged)
        self.customContextMenuRequested.connect(self._showContextMenu)

        if self._allowNone:
            self.addItem(AutoCompleteComboBox._NoneItemString)

    def allowNone(self) -> bool:
        return self._allowNone

    def setAllowNone(self, allow: bool = True) -> None:
        if allow == self._allowNone:
            return

        if allow:
            self.insertItem(0, AutoCompleteComboBox._NoneItemString)
        else:
            self.removeItem(0)

        self._allowNone = allow

    def isNone(self) -> bool:
        return self._allowNone and self.currentIndex() == 0

    def currentText(self) -> typing.Optional[str]:
        text = super().currentText()

        # NOTE: It's important to check the actual string rather than
        # using isNone as, when the user is typing into the edit box
        # we need currentText to return the string they've types rather
        # even though the currently selected item could still be the
        # <None> placeholder item. If you don't do this then the auto
        # complete dropdown breaks
        if text == AutoCompleteComboBox._NoneItemString:
            return None

        return text

    def setCurrentText(self, text: typing.Optional[str]) -> None:
        if text is None and self._allowNone:
            text = AutoCompleteComboBox._NoneItemString

        index = self.findText(text, QtCore.Qt.MatchFlag.MatchExactly)
        if index < 0:
            return

        super().setCurrentText(text)
        self._lastSelectedIndex = index

    def clear(self) -> None:
        super().clear()
        if self._allowNone:
            self.addItem(AutoCompleteComboBox._NoneItemString)

    def focusInEvent(self, event: QtGui.QFocusEvent) -> None:
        if event.reason() != QtCore.Qt.FocusReason.PopupFocusReason:
            # The widget has received focus and it wasn't because it regained
            # focus after its dropdown was displayed.
            if self.isNone():
                # The None item is currently selected then just clear the edit
                # box text so the user can start typing what they want
                self.clearEditText()
            else:
                # A non-None item is currently displayed so select all the text
                # so the user can overwrite it all if they start something new.
                # The text isn't cleared as the user may want to edit it rather
                # than completely overwrite it. Selecting the text needs to be
                # done with a timer for it work reliably.
                QtCore.QTimer.singleShot(0, self.selectAll)

        return super().focusInEvent(event)

    def focusOutEvent(self, event: QtGui.QFocusEvent) -> None:
        if event.reason() != QtCore.Qt.FocusReason.PopupFocusReason:
            # The control has lost focus and it's not because its dropdown has
            # been displayed. Validate the selection so, if what the user has
            # types is not a valid option, the current selection is reset back
            # to the last selected valid option
            self._validateSelection()
        return super().focusOutEvent(event)

    def keyPressEvent(self, event: QtGui.QKeyEvent) -> None:
        if event.key() in (QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Enter):
            # Validate the selection so, if what the user has typed is not a
            # valid option, the current selection is reset back to the last
            # selected valid option
            self._validateSelection()
            event.accept()
            return

        super().keyPressEvent(event)

    def sizeHint(self) -> QtCore.QSize:
        hint = super().sizeHint()
        return QtCore.QSize(200, hint.height())

    def minimumSizeHint(self) -> QtCore.QSize:
        hint = super().minimumSizeHint()
        return QtCore.QSize(200, hint.height())

    def showPopup(self) -> None:
        view = self.view()
        view.setFixedWidth(self._popupWidth(view))
        super().showPopup()

    def eventFilter(self, object: QtCore.QObject, event: QtCore.QEvent) -> bool:
        if object == self:
            if event.type() == QtCore.QEvent.Type.KeyPress:
                assert(isinstance(event, QtGui.QKeyEvent))
                if event.matches(QtGui.QKeySequence.StandardKey.Paste):
                    self._pasteText()
                    event.accept()
                    return True

        return super().eventFilter(object, event)

    def _updateCompleter(self) -> None:
        if not self._completer:
            return

        matches = self._findCompletionMatches()

        self._completerModel.clear()
        if not matches:
            return

        self._completerModel.setColumnCount(1)
        self._completerModel.setRowCount(len(matches))
        for index, match in enumerate(matches):
            modelIndex = self._completerModel.index(index, 0)
            self._completerModel.setData(
                modelIndex,
                match,
                QtCore.Qt.ItemDataRole.DisplayRole)

        popup = self._completer.popup()
        popup.setMinimumWidth(self._popupWidth(popup))

        # Clear the completer prefix as we don't want it doing any filtering.
        # It's really just being used to display the drop down.
        self._completer.setCompletionPrefix('')

        # Set the widget completion is being performed on to the comboboxes
        # line edit. This needs to be done to avoid weird issues where
        # activate isn't called in some cases, an example being just typing
        # z then using the mouse to select the first item in the list. It
        # would fill in the text for the hex in the comboboxes edit box
        # but it wouldn't call activate so the selected hex would be set
        # and the hex changed notification wouldn't be emitted. It needs
        # to be set each time the search changes as something keeps resetting
        # so it's set back to target the actual combobox
        self._completer.setWidget(self.lineEdit())

    def _popupWidth(self, view: QtWidgets.QAbstractItemView) -> int:
        width = max(0, view.sizeHintForColumn(0))
        margins = view.contentsMargins()
        width += margins.left() + margins.right() + 2 * view.frameWidth()
        width += view.verticalScrollBar().sizeHint().width()

        screen = self.screen()
        if screen:
            width = min(width, screen.availableGeometry().width())

        return max(self.width(), width)

    def _currentIndexChanged(self, index: int) -> None:
        if index >= 0:
            self._lastSelectedIndex = index

    # https://forum.qt.io/topic/123909/how-to-override-paste-or-catch-the-moment-before-paste-happens-in-qlineedit/10
    # NOTE: I suspect this might not work with RTL languages
    def _showContextMenu(self, pos: QtCore.QPoint) -> None:
        menu = self.lineEdit().createStandardContextMenu()

        try:
            translatedText = QtWidgets.QApplication.translate('QComboBox', '&Paste')
            foundActions = [action for action in menu.actions() if action.text().startswith(translatedText)]
            if len(foundActions) == 1:
                action = foundActions[0]
                action.triggered.disconnect()
                action.triggered.connect(self._pasteText)
        except Exception as ex:
            logging.error(
                'An exception occurred while overriding the AutoCompleteComboBox paste action',
                exc_info=ex)
            # Continue so menu is still displayed

        menu.exec(self.mapToGlobal(pos))

    def _pasteText(self) -> None:
        lineEdit = self.lineEdit()
        lineEdit.paste()
        if self._completer:
            # Force display of the completer after pasting text into the line
            # edit as QT doesn't seem to do it it's self. Setting the completer
            # widget to the line edit used by the combo box is needed otherwise
            # the hex changed event isn't trigged if the user selects an entry
            # from the completer. This happens as for some reason activated
            # isn't called even though the completer does still set the text
            self._completer.setWidget(lineEdit)
            self._completer.complete()

    def _findCompletionMatches(self) -> typing.Collection[str]:
        searchString = self.currentText()
        if searchString is not None: # Can be None if allowNone is enabled
            searchString = searchString.strip()
        if not searchString:
            return []

        searchString = searchString.lower()
        matches: typing.List[str] = []

        if searchString:
            # NOTE: For sorting to make sense it's important that the world
            # search returns ALL worlds that match the search string so they
            # can be sorted. The limiting of the number of results added to
            # the completer should be done on the sorted list.
            for index in range(self.count()):
                if self._allowNone and index == 0:
                    # Don't include the <None> placeholder
                    continue

                text = self.itemText(index)
                if text.lower().find(searchString) >= 0:
                    matches.append(text)

            matches.sort()

        return matches

    def _validateSelection(self) -> None:
        currentText = self.currentText()
        if currentText is None:
            currentText = AutoCompleteComboBox._NoneItemString
        index = self.findText(currentText, QtCore.Qt.MatchFlag.MatchExactly)
        if index >= 0:
            # The current text is a valid item so make sure that item index
            # is selected
            self.setCurrentIndex(index)
            self._lastSelectedIndex = index
        else:
            # The current text is not one of the valid selections so reset
            # it to the last valid selection
            self.setCurrentIndex(self._lastSelectedIndex)