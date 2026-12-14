import app
import astronomer
import gui
import survey
import typing
from PyQt5 import QtCore, QtWidgets

T = typing.TypeVar('T')
_NamedEntity = typing.Union[astronomer.Sophont, astronomer.Allegiance]

def _setEntityComboOptions(
        combo: gui.AutoCompleteComboBox,
        entities: typing.Iterable[_NamedEntity],
        selected: typing.Optional[_NamedEntity]
        ) -> None:
    entityOptions = list(entities)
    if selected and all(entity.entityId() != selected.entityId() for entity in entityOptions):
        entityOptions.append(selected)

    combo.clear()
    for entity in entityOptions:
        combo.addItem(entity.name(), entity)

    if selected:
        for index in range(combo.count()):
            candidate = combo.itemData(index, QtCore.Qt.ItemDataRole.UserRole)
            if isinstance(candidate, (astronomer.Sophont, astronomer.Allegiance)) and \
                    candidate.entityId() == selected.entityId():
                combo.setCurrentIndex(index)
                break

class WorldParameterTable(QtWidgets.QWidget, typing.Generic[T]):
    itemsChanged = QtCore.pyqtSignal()
    itemsEdited = QtCore.pyqtSignal()

    def __init__(
            self,
            headers: typing.Sequence[str],
            addButtonText: str = 'Add',
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._isUpdating = False

        self._table = gui.TableWidgetEx(0, len(headers) + 1)
        self._table.setHorizontalHeaderLabels([*headers, ''])
        header = self._table.horizontalHeader()
        for column in range(len(headers)):
            header.setSectionResizeMode(
                column,
                QtWidgets.QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(
            len(headers),
            QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self._table.verticalHeader().hide()
        self._table.setEditTriggers(
            QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setMaximumHeight(160)
        self._table.setMinimumHeight(
            self._table.horizontalHeader().sizeHint().height() +
            self._table.verticalHeader().defaultSectionSize() +
            (2 * self._table.frameWidth()))
        self._addButton = QtWidgets.QPushButton(addButtonText)
        self._addButton.clicked.connect(self._handleAddClicked)

        buttonLayout = QtWidgets.QHBoxLayout()
        buttonLayout.setContentsMargins(0, 0, 0, 0)
        buttonLayout.addWidget(self._addButton)
        buttonLayout.addStretch()

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._table)
        layout.addLayout(buttonLayout)
        self.setLayout(layout)

    def itemCount(self) -> int:
        return len(self.currentItems())

    def currentItems(self) -> typing.List[T]:
        items = []
        for row in range(self._table.rowCount()):
            item = self._itemAtRow(row)
            if item is not None:
                items.append(item)
        return items

    # TODO: Having to specify the force parameter is ugly. It's
    # used to force the rows to be recreated when the world changes
    # even if the current elements happened to be the same. I'm
    # not sure why it's actually needed. I had initially thought it
    # might be because the control was holding the astronomer item
    # instances and we needed to update to the instances for the new
    # world in the case they happened to be equivalent to the values
    # for the previous world. However, from looking at the code I'm
    # not sure that is actually the case.
    def setItems(self, items: typing.Iterable[T], force: bool = False) -> None:
        updatedItems = list(items)
        if not force and self._itemsAreEquivalent(
                self.currentItems(),
                updatedItems):
            return

        self._isUpdating = True
        try:
            self._table.setRowCount(0)
            for item in updatedItems:
                self._appendRow(item)
        finally:
            self._isUpdating = False

        self.itemsChanged.emit()

    @staticmethod
    def _itemsAreEquivalent(first: typing.Sequence[T], second: typing.Sequence[T]) -> bool:
        if len(first) != len(second):
            return False

        for index, firstItem in enumerate(first):
            isEquivalentTo = getattr(firstItem, 'isEquivalentTo', None)
            if callable(isEquivalentTo):
                if not isEquivalentTo(second[index]):
                    return False
            elif firstItem != second[index]:
                return False

        return True

    def _appendRow(self, item: T) -> None:
        row = self._table.rowCount()
        self._table.insertRow(row)
        self._populateRow(row=row, item=item)
        removeButton = gui.ToolButtonEx()
        removeButton.setIcon(gui.loadIcon(gui.Icon.Cross))
        removeButton.setToolTip('Remove row')
        removeButton.setAccessibleName('Remove row')
        removeButton.clicked.connect(self._handleRemoveRowClicked)
        self._table.setCellWidget(row, self._table.columnCount() - 1, removeButton)
        self._setRowIndexProperties()
        self._table.resizeRowToContents(row)

    def _handleAddClicked(self) -> None:
        self._addItem()

    def _addItem(self) -> None:
        self._isUpdating = True
        try:
            newItem = self._newItem()
            if newItem is None:
                return
            self._appendRow(newItem)
        finally:
            self._isUpdating = False

        self.itemsChanged.emit()
        self.itemsEdited.emit()

    def _handleRemoveRowClicked(self) -> None:
        button = self.sender()
        if not isinstance(button, QtWidgets.QWidget):
            return
        row = button.property('row')
        if not isinstance(row, int) or row < 0 or row >= self._table.rowCount():
            return
        self._table.removeRow(row)
        self._setRowIndexProperties()
        self.itemsChanged.emit()
        self.itemsEdited.emit()

    def _setRowIndexProperties(self) -> None:
        for row in range(self._table.rowCount()):
            for column in range(self._table.columnCount()):
                widget = self._table.cellWidget(row, column)
                if widget:
                    widget.setProperty('row', row)

    def _notifyItemEdited(self) -> None:
        if self._isUpdating:
            return
        self.itemsChanged.emit()
        self.itemsEdited.emit()

    def _populateRow(self, _row: int, _item: T) -> None:
        raise NotImplementedError()

    def _itemAtRow(self, _row: int) -> T:
        raise NotImplementedError()

    def _newItem(self) -> typing.Optional[T]:
        raise NotImplementedError()

class StellarTable(WorldParameterTable[astronomer.Star]):
    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(
            headers=('Luminosity', 'Spectral Class', 'Scale'),
            parent=parent)

    def stellar(self) -> astronomer.Stellar:
        return astronomer.Stellar(stars=self.currentItems())

    def setStellar(self, stellar: astronomer.Stellar, force: bool = False) -> None:
        self.setItems(stellar.stars(), force=force)

    def _populateRow(
            self,
            row: int,
            item: astronomer.Star
            ) -> None:
        selectedLuminosity = item.code(astronomer.Star.Element.LuminosityClass)
        luminosityClass = self._createCodeCombo(
            astronomer.Star.descriptionMap(astronomer.Star.Element.LuminosityClass),
            survey.stellarLuminosityClassCodes(),
            selectedLuminosity,
            allowNone=False)
        selectedSpectralClass = item.code(astronomer.Star.Element.SpectralClass)
        spectralClass = self._createCodeCombo(
            astronomer.Star.descriptionMap(astronomer.Star.Element.SpectralClass),
            survey.stellarSpectralClassCodes(selectedLuminosity),
            selectedSpectralClass,
            allowNone=True)
        spectralScale = self._createCodeCombo(
            astronomer.Star.descriptionMap(astronomer.Star.Element.SpectralScale),
            survey.stellarSpectralScaleCodes(selectedLuminosity, selectedSpectralClass),
            item.code(astronomer.Star.Element.SpectralScale) if item else None,
            allowNone=True)

        for column, combo in enumerate((luminosityClass, spectralClass, spectralScale)):
            self._table.setCellWidget(row, column, combo)

        self._updateSpectralControls(
            luminosityClassComboBox=luminosityClass,
            spectralClassComboBox=spectralClass,
            spectralScaleComboBox=spectralScale)

        luminosityClass.currentIndexChanged.connect(self._handleLuminosityClassChanged)
        spectralClass.currentIndexChanged.connect(self._handleSpectralClassChanged)
        spectralScale.currentIndexChanged.connect(self._notifyItemEdited)

    def _itemAtRow(self, row: int) -> typing.Optional[astronomer.Star]:
        luminosityClass = typing.cast(gui.ComboBoxEx, self._table.cellWidget(row, 0)).currentData()
        spectralClass = typing.cast(gui.ComboBoxEx, self._table.cellWidget(row, 1)).currentData()
        spectralScale = typing.cast(gui.ComboBoxEx, self._table.cellWidget(row, 2)).currentData()
        if not isinstance(luminosityClass, str):
            return None
        return astronomer.Star(
            luminosityClass=luminosityClass,
            spectralClass=spectralClass,
            spectralScale=spectralScale)

    def _newItem(self) -> astronomer.Star:
        return astronomer.Star(luminosityClass='V')

    @staticmethod
    def _createCodeCombo(
            descriptions: typing.Mapping[str, str],
            validCodes: typing.Iterable[str],
            current: typing.Optional[str],
            allowNone: bool = True
            ) -> gui.ComboBoxEx:
        combo = gui.ComboBoxEx()
        StellarTable._setCodeComboOptions(
            combo=combo,
            descriptions=descriptions,
            validCodes=validCodes,
            allowNone=allowNone)
        combo.setCurrentByUserData(current)
        return combo

    def _setCodeComboOptions(
            combo: gui.ComboBoxEx,
            descriptions: typing.Mapping[str, str],
            validCodes: typing.Iterable[str],
            allowNone: bool = True
            ) -> None:
        with gui.SignalBlocker(combo):
            currentData = combo.currentData()

            combo.clear()
            if allowNone:
                combo.addItem('—', None)
            for code in validCodes:
                description = descriptions.get(code)
                name = f'{code} - {description}' if description else code
                combo.addItem(name, code)

            if currentData is not combo.currentData():
                combo.setCurrentByUserData(currentData)

    def _handleLuminosityClassChanged(self) -> None:
        row = self._senderRow()
        if row < 0:
            return
        self._refreshSpectralControls(row)
        self._notifyItemEdited()

    def _handleSpectralClassChanged(self) -> None:
        row = self._senderRow()
        if row < 0:
            return
        self._refreshSpectralControls(row)
        self._notifyItemEdited()

    def _senderRow(self) -> int:
        widget = self.sender()
        if not isinstance(widget, QtWidgets.QWidget):
            return -1
        row = widget.property('row')
        return row if isinstance(row, int) else -1

    def _refreshSpectralControls(self, row: int) -> None:
        luminosityClass = typing.cast(
            gui.ComboBoxEx,
            self._table.cellWidget(row, 0))
        spectralClass = typing.cast(
            gui.ComboBoxEx,
            self._table.cellWidget(row, 1))
        spectralScale = typing.cast(
            gui.ComboBoxEx,
            self._table.cellWidget(row, 2))
        wasUpdating = self._isUpdating
        self._isUpdating = True
        try:
            self._updateSpectralControls(
                luminosityClassComboBox=luminosityClass,
                spectralClassComboBox=spectralClass,
                spectralScaleComboBox=spectralScale)
        finally:
            self._isUpdating = wasUpdating

    @staticmethod
    def _updateSpectralControls(
            luminosityClassComboBox: gui.ComboBoxEx,
            spectralClassComboBox: gui.ComboBoxEx,
            spectralScaleComboBox: gui.ComboBoxEx
            ) -> None:
        luminosityClass = luminosityClassComboBox.currentData()
        validSpectralClasses = survey.stellarSpectralClassCodes(luminosityClass)
        hasSpectralClasses = bool(validSpectralClasses)
        spectralClassComboBox.setEnabled(hasSpectralClasses)
        StellarTable._setCodeComboOptions(
            combo=spectralClassComboBox,
            descriptions=astronomer.Star.descriptionMap(astronomer.Star.Element.SpectralClass),
            validCodes=validSpectralClasses,
            allowNone=True)

        if not hasSpectralClasses and spectralClassComboBox.currentData() is not None:
            spectralClassComboBox.setCurrentByUserData(None)

        spectralClass = spectralClassComboBox.currentData()
        validSpectralScales = survey.stellarSpectralScaleCodes(luminosityClass, spectralClass)
        hasSpectralScales = bool(validSpectralScales)
        spectralScaleComboBox.setEnabled(hasSpectralScales)
        StellarTable._setCodeComboOptions(
            combo=spectralScaleComboBox,
            descriptions=astronomer.Star.descriptionMap(astronomer.Star.Element.SpectralScale),
            validCodes=validSpectralScales,
            allowNone=True)

        if not hasSpectralScales and spectralScaleComboBox.currentData() is not None:
            spectralScaleComboBox.setCurrentByUserData(None)

class SophontPopulationTable(WorldParameterTable[astronomer.SophontPopulation]):
    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(
            headers=('Sophont', 'Percentage', 'Homeworld', 'Dieback'),
            parent=parent)
        self._sophonts: typing.List[astronomer.Sophont] = []

    def setSophonts(self, sophonts: typing.Iterable[astronomer.Sophont]) -> None:
        updated = sorted(sophonts, key=lambda sophont: sophont.name().lower())
        if [(s.entityId(), s.name()) for s in updated] == \
                [(s.entityId(), s.name()) for s in self._sophonts]:
            return

        self._sophonts = updated
        self._isUpdating = True
        try:
            self._refreshSophontComboOptions()
        finally:
            self._isUpdating = False

    def sophontPopulations(self) -> typing.List[astronomer.SophontPopulation]:
        return self.currentItems()

    def setSophontPopulations(
            self,
            populations: typing.Iterable[astronomer.SophontPopulation],
            force: bool = False
            ) -> None:
        self.setItems(populations, force=force)
        self._refreshSophontComboOptions()

    def _populateRow(
            self,
            row: int,
            item: astronomer.SophontPopulation
            ) -> None:
        sophontComboBox = gui.AutoCompleteComboBox(allowNone=False)
        _setEntityComboOptions(
            combo=sophontComboBox,
            entities=self._sophonts,
            selected=item.sophont())
        sophontComboBox.currentIndexChanged.connect(self._handleSophontChanged)

        percentageSpinBox = gui.NullableSpinBox()
        percentageSpinBox.setRange(0, 100)
        percentageSpinBox.setValue(item.percentage() if item else None)
        percentageSpinBox.textChanged.connect(self._notifyItemEdited)

        homeworldCheckBox = gui.EmbeddedCheckBox()
        homeworldCheckBox.setChecked(item.isHomeWorld() if item else False)
        homeworldCheckBox.toggled.connect(self._notifyItemEdited)

        diebackCheckBox = gui.EmbeddedCheckBox()
        diebackCheckBox.setChecked(item.isDieBack() if item else False)
        diebackCheckBox.toggled.connect(self._notifyItemEdited)

        self._table.setCellWidget(row, 0, sophontComboBox)
        self._table.setCellWidget(row, 1, percentageSpinBox)
        self._table.setCellWidget(row, 2, homeworldCheckBox)
        self._table.setCellWidget(row, 3, diebackCheckBox)

    def _itemAtRow(self, row: int) -> typing.Optional[astronomer.SophontPopulation]:
        sophontCombo = typing.cast(
            gui.AutoCompleteComboBox,
            self._table.cellWidget(row, 0))
        sophont = sophontCombo.currentUserData()
        if not isinstance(sophont, astronomer.Sophont):
            return None

        percentage = typing.cast(
            gui.NullableSpinBox,
            self._table.cellWidget(row, 1))
        homeworld = typing.cast(
            gui.CheckBoxEx,
            self._table.cellWidget(row, 2))
        dieback = typing.cast(
            gui.CheckBoxEx,
            self._table.cellWidget(row, 3))
        return astronomer.SophontPopulation(
            sophont=sophont,
            percentage=percentage.value(),
            isHomeWorld=homeworld.isChecked(),
            isDieBack=dieback.isChecked())

    def _newItem(self) -> typing.Optional[astronomer.SophontPopulation]:
        usedIds = {
            population.sophont().entityId()
            for population in self.currentItems()}
        for sophont in self._sophonts:
            if sophont.entityId() not in usedIds:
                return astronomer.SophontPopulation(
                    sophont=sophont,
                    percentage=None,
                    isHomeWorld=False,
                    isDieBack=False)
        gui.MessageBoxEx.information('All available sophonts have already been added.')
        return None

    def _handleSophontChanged(self) -> None:
        self._refreshSophontComboOptions()
        self._notifyItemEdited()

    def _refreshSophontComboOptions(self) -> None:
        selectedByRow: typing.Dict[int, astronomer.Sophont] = {}
        for row in range(self._table.rowCount()):
            combo = typing.cast(
                gui.AutoCompleteComboBox,
                self._table.cellWidget(row, 0))
            selected = combo.currentUserData()
            if isinstance(selected, astronomer.Sophont):
                selectedByRow[row] = selected

        for row in range(self._table.rowCount()):
            selected = selectedByRow.get(row)
            usedIds = {
                candidate.entityId()
                for candidateRow, candidate in selectedByRow.items()
                if candidateRow != row}
            combo = typing.cast(
                gui.AutoCompleteComboBox,
                self._table.cellWidget(row, 0))
            available = [
                sophont for sophont in self._sophonts
                if sophont.entityId() not in usedIds]
            with gui.SignalBlocker(widget=combo):
                _setEntityComboOptions(
                    combo=combo,
                    entities=available,
                    selected=selected)

class RulingAllegianceTable(WorldParameterTable[astronomer.Allegiance]):
    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(headers=('Allegiance',), parent=parent)
        self._allegiances: typing.List[astronomer.Allegiance] = []

        # There is only one data column so hide the horizontal header
        header = self._table.horizontalHeader()
        header.setVisible(False)

    def setAllegiances(
            self,
            allegiances: typing.Iterable[astronomer.Allegiance]
            ) -> None:
        updated = sorted(allegiances, key=lambda allegiance: allegiance.name().lower())
        if [(a.entityId(), a.name()) for a in updated] == \
                [(a.entityId(), a.name()) for a in self._allegiances]:
            return

        self._allegiances = updated
        self._isUpdating = True
        try:
            self._refreshAllegianceComboOptions()
        finally:
            self._isUpdating = False

    def rulingAllegiances(self) -> typing.List[astronomer.Allegiance]:
        allegiances = []
        seenIds = set()
        for allegiance in self.currentItems():
            if allegiance.entityId() in seenIds:
                continue
            seenIds.add(allegiance.entityId())
            allegiances.append(allegiance)
        return allegiances

    def setRulingAllegiances(
            self,
            allegiances: typing.Iterable[astronomer.Allegiance],
            force: bool = False
            ) -> None:
        self.setItems(allegiances, force=force)
        self._refreshAllegianceComboOptions()

    def _populateRow(
            self,
            row: int,
            item: astronomer.Allegiance
            ) -> None:
        combo = gui.AutoCompleteComboBox(allowNone=False)
        _setEntityComboOptions(
            combo=combo,
            entities=self._allegiances,
            selected=item)

        self._table.setCellWidget(row, 0, combo)
        combo.currentIndexChanged.connect(self._handleAllegianceChanged)

    def _itemAtRow(self, row: int) -> typing.Optional[astronomer.Allegiance]:
        combo = typing.cast(gui.AutoCompleteComboBox, self._table.cellWidget(row, 0))
        allegiance = combo.currentUserData()
        return allegiance if isinstance(allegiance, astronomer.Allegiance) else None

    def _newItem(self) -> typing.Optional[astronomer.Allegiance]:
        usedIds = {
            allegiance.entityId()
            for allegiance in self.currentItems()}
        for allegiance in self._allegiances:
            if allegiance.entityId() not in usedIds:
                return allegiance
        gui.MessageBoxEx.information('All available allegiances have already been added.')
        return None

    def _handleAllegianceChanged(self) -> None:
        self._refreshAllegianceComboOptions()
        self._notifyItemEdited()

    def _refreshAllegianceComboOptions(self) -> None:
        selectedByRow: typing.Dict[int, astronomer.Allegiance] = {}
        for row in range(self._table.rowCount()):
            combo = typing.cast(
                gui.AutoCompleteComboBox,
                self._table.cellWidget(row, 0))
            selected = combo.currentUserData()
            if isinstance(selected, astronomer.Allegiance):
                selectedByRow[row] = selected

        for row in range(self._table.rowCount()):
            selected = selectedByRow.get(row)
            usedIds = {
                candidate.entityId()
                for candidateRow, candidate in selectedByRow.items()
                if candidateRow != row}
            combo = typing.cast(
                gui.AutoCompleteComboBox,
                self._table.cellWidget(row, 0))
            available = [
                allegiance for allegiance in self._allegiances
                if allegiance.entityId() not in usedIds]
            with gui.SignalBlocker(widget=combo):
                _setEntityComboOptions(
                    combo=combo,
                    entities=available,
                    selected=selected)

class WorldReferenceTable(WorldParameterTable[astronomer.WorldReference]):
    def __init__(
            self,
            universe: astronomer.Universe,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(
            headers=('World', ''),
            addButtonText='Add...',
            parent=parent)
        self._universe = universe
        self._sourceWorld: typing.Optional[astronomer.World] = None

        header = self._table.horizontalHeader()
        # There is only one data column so hide the horizontal header
        header.setVisible(False)
        # Don't allow resizing of the edit button
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

    def setContext(
            self,
            universe: astronomer.Universe,
            sourceWorld: typing.Optional[astronomer.World]
            ) -> None:
        if universe is self._universe and sourceWorld is self._sourceWorld:
            return

        self._universe = universe
        self._sourceWorld = sourceWorld
        self.setItems(self.currentItems(), force=True)

    def worldReferences(self) -> typing.List[astronomer.WorldReference]:
        return self.currentItems()

    def setWorldReferences(
            self,
            references: typing.Iterable[astronomer.WorldReference],
            force: bool = False
            ) -> None:
        self.setItems(references, force=force)

    def _populateRow(
            self,
            row: int,
            item: astronomer.WorldReference
            ) -> None:
        worlds = self._universe.worldsByWorldRef(
            worldRef=item,
            sourceSectorPos=self._sourceWorld.hex().sectorPosition()) \
            if self._sourceWorld else []
        if len(worlds) == 1:
            world = worlds[0]
            name = world.name() or gui.UnnamedWorldString
            text = f'{name} ({self._universe.formatSectorHex(hex=world.hex())})'
            tooltip = text
        else:
            text = item.string()
            tooltip = 'World reference could not be resolved in this universe.'

        tableItem = QtWidgets.QTableWidgetItem(text)
        tableItem.setToolTip(tooltip)
        tableItem.setData(QtCore.Qt.ItemDataRole.UserRole, item)
        self._table.setItem(row, 0, tableItem)

        editButton = gui.ToolButtonEx()
        editButton.setIcon(gui.loadIcon(gui.Icon.Pencil))
        editButton.setToolTip('Change world')
        editButton.setAccessibleName('Change world')
        editButton.clicked.connect(self._handleEditRowClicked)
        self._table.setCellWidget(row, 1, editButton)

    def _itemAtRow(self, row: int) -> typing.Optional[astronomer.WorldReference]:
        item = self._table.item(row, 0)
        reference = item.data(QtCore.Qt.ItemDataRole.UserRole) if item else None
        return reference if isinstance(reference, astronomer.WorldReference) else None

    def _newItem(self) -> None:
        return None

    def _handleEditRowClicked(self) -> None:
        button = self.sender()
        if not isinstance(button, QtWidgets.QWidget):
            return
        row = button.property('row')
        if not isinstance(row, int) or row < 0 or row >= self._table.rowCount():
            return

        oldReference = self._itemAtRow(row)
        if oldReference is None or self._sourceWorld is None:
            return

        selectedHex = self._selectWorldReference(oldReference)
        if selectedHex is None:
            return

        newReference = self._worldReferenceForHex(selectedHex)
        if newReference is None:
            return

        references = self.currentItems()
        if any(
                index != row and existing.isEquivalentTo(newReference)
                for index, existing in enumerate(references)):
            gui.MessageBoxEx.information(
                f'{newReference.string()!r} has already been added.')
            return

        references[row] = newReference
        self.setWorldReferences(references)
        self.itemsEdited.emit()

    def _addItem(self) -> None:
        if self._sourceWorld is None:
            return
        selectedHex = self._selectWorldReference()
        if selectedHex is None:
            return

        newReference = self._worldReferenceForHex(selectedHex)
        if newReference is None:
            return

        references = self.currentItems()
        if any(existing.isEquivalentTo(newReference) for existing in references):
            message = f'{newReference.string()!r} has already been added.'
            gui.MessageBoxEx.information(message)
            return
        references.append(newReference)

        self.setWorldReferences(references)
        self.itemsEdited.emit()

    def _selectWorldReference(
            self,
            reference: typing.Optional[astronomer.WorldReference] = None
            ) -> typing.Optional[astronomer.HexPosition]:
        config = app.Config.instance()
        dialog = gui.HexSelectDialog(
            universe=self._universe,
            rules=config.value(option=app.ConfigOption.Rules),
            mapStyle=config.value(option=app.ConfigOption.MapStyle),
            mapOptions=config.value(option=app.ConfigOption.MapOptions),
            mapRendering=config.value(option=app.ConfigOption.MapRendering),
            mapAnimations=config.value(option=app.ConfigOption.MapAnimations),
            worldTagging=config.value(option=app.ConfigOption.WorldTagging),
            taggingColours=config.value(option=app.ConfigOption.TaggingColours),
            parent=self)
        dialog.configureSelection(singleSelect=True, includeDeadSpace=False)
        if reference is not None:
            worlds = self._universe.worldsByWorldRef(
                worldRef=reference,
                sourceSectorPos=self._sourceWorld.hex().sectorPosition())
            if len(worlds) == 1:
                dialog.selectHex(worlds[0].hex(), setInfoHex=True)
        if dialog.exec() != QtWidgets.QDialog.DialogCode.Accepted:
            return None

        selection = dialog.selectedHexes()
        if not selection:
            return None
        return selection[0]

    def _worldReferenceForHex(
            self,
            selectedHex: astronomer.HexPosition
            ) -> typing.Optional[astronomer.WorldReference]:
        if self._universe.worldByPosition(hex=selectedHex) is None:
            return None
        if selectedHex.sectorPosition() == self._sourceWorld.sectorPosition():
            sectorAbbreviation = None
        else:
            sector = self._universe.sectorByPosition(position=selectedHex)
            sectorAbbreviation = sector.abbreviation() if sector else None
            if not sectorAbbreviation:
                message = f'Sector {sector.name()!r} doesn\'t have a sector abbreviation.'
                gui.MessageBoxEx.critical(message)
                return None

        return astronomer.WorldReference(
            hexX=selectedHex.offsetX(),
            hexY=selectedHex.offsetY(),
            sectorAbbreviation=sectorAbbreviation)
