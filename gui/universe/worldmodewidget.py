import astronomer
import azathoth
import collections
import common
import gui
import logging
import survey
import typing
from PyQt5 import QtCore, QtWidgets, QtGui

class _UWPStringModel(gui.ElementStringModelInterface):
    # This dictionary MUST be kept in index order
    _ElementToIndex = collections.OrderedDict([
        ('StarPort', 0), # TODO: One word or two
        ('World Size', 1),
        ('Atmosphere', 2),
        ('Hydrographics', 3),
        ('Population', 4),
        ('Government', 5),
        ('Law Level', 6),
        ('Tech Level', 8)])
    _IndexToElement = {i: e for e, i in _ElementToIndex.items()}

    _ElementToValidCodes = {
        'StarPort': survey.uwpStarportCodes(),
        'World Size': survey.uwpWorldSizeCodes(),
        'Atmosphere': survey.uwpAtmosphereCodes(),
        'Hydrographics': survey.uwpHydrographicsCodes(),
        'Population': survey.uwpPopulationCodes(),
        'Government': survey.uwpGovernmentCodes(),
        'Law Level': survey.uwpLawLevelCodes(),
        'Tech Level': survey.uwpTechLevelCodes()}

    _IndexToValidChars = {
        0: survey.uwpStarportCodes(),
        1: survey.uwpWorldSizeCodes(),
        2: survey.uwpAtmosphereCodes(),
        3: survey.uwpHydrographicsCodes(),
        4: survey.uwpPopulationCodes(),
        5: survey.uwpGovernmentCodes(),
        6: survey.uwpLawLevelCodes(),
        7: ['-'],
        8: survey.uwpTechLevelCodes()}

    _ElementToAstroEnum = {
        'StarPort': astronomer.UWP.Element.StarPort,
        'World Size': astronomer.UWP.Element.WorldSize,
        'Atmosphere': astronomer.UWP.Element.Atmosphere,
        'Hydrographics': astronomer.UWP.Element.Hydrographics,
        'Population': astronomer.UWP.Element.Population,
        'Government': astronomer.UWP.Element.Government,
        'Law Level': astronomer.UWP.Element.LawLevel,
        'Tech Level': astronomer.UWP.Element.TechLevel}

    def pattern(self) -> str:
        return '???????-?'

    def elements(self) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_UWPStringModel._ElementToIndex.keys())

    def elementCodes(self, element: str) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_UWPStringModel._ElementToValidCodes.get(element))

    def codeDescription(self, element: str, code: str) -> typing.Optional[str]:
        astroEnum = _UWPStringModel._ElementToAstroEnum.get(element)
        if not astroEnum:
            return None
        elementDescriptions = astronomer.UWP.descriptionMap(element=astroEnum)
        return elementDescriptions.get(code)

    def formatString(self, elementCodes: typing.Mapping[str, str]) -> str:
        values = [elementCodes.get(element) for element in _UWPStringModel._ElementToIndex.keys()]
        return survey.formatUWPString(*values)

    def sanitizeString(self, string: str) -> str:
        return survey.formatUWPString(*survey.parseUWPString(string))

    def extractElement(self, element: str, string: str) -> typing.Optional[str]:
        index = _UWPStringModel._ElementToIndex.get(element)
        if index is None:
            return None
        if index >= len(string):
            return None
        return string[index]

    def indexToValidChars(self, index) -> typing.Optional[typing.Sequence[str]]:
        validChars = _UWPStringModel._IndexToValidChars.get(index)
        if validChars is None:
            return None
        return common.ConstSequenceRef(validChars)

class _EconomicsStringModel(gui.ElementStringModelInterface):
    _ElementNames = (
        (astronomer.Economics.Element.Resources, 'Resources'),
        (astronomer.Economics.Element.Labour, 'Labour'),
        (astronomer.Economics.Element.Infrastructure, 'Infrastructure'),
        (astronomer.Economics.Element.Efficiency, 'Efficiency'))

    # This dictionary MUST be kept in index order
    _ElementToIndex = collections.OrderedDict([
        ('Resources', 0),
        ('Labour', 1),
        ('Infrastructure', 2),
        ('Efficiency', 4)])

    _ElementToValidCodes = {
        'Resources': survey.economicsResourcesCodes(),
        'Labour': survey.economicsLabourCodes(),
        'Infrastructure': survey.economicsInfrastructureCodes(),
        'Efficiency': survey.economicsEfficiencyCodes()}

    _IndexToValidChars = {
        0: survey.economicsResourcesCodes(),
        1: survey.economicsLabourCodes(),
        2: survey.economicsInfrastructureCodes(),
        3: ['+', '-'],
        4: set([c.lstrip('+-') for c in survey.economicsEfficiencyCodes()])}

    _ElementToAstroEnum = {
        'Resources': astronomer.Economics.Element.Resources,
        'Labour': astronomer.Economics.Element.Labour,
        'Infrastructure': astronomer.Economics.Element.Infrastructure,
        'Efficiency': astronomer.Economics.Element.Efficiency}

    def pattern(self) -> str:
        return '?????'

    def elements(self) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_EconomicsStringModel._ElementToIndex.keys())

    def elementCodes(self, element: str) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_EconomicsStringModel._ElementToValidCodes.get(element))

    def codeDescription(self, element: str, code: str) -> typing.Optional[str]:
        astroEnum = _EconomicsStringModel._ElementToAstroEnum.get(element)
        if not astroEnum:
            return None
        elementDescriptions = astronomer.Economics.descriptionMap(element=astroEnum)
        return elementDescriptions.get(code)

    def formatString(self, elementCodes: typing.Mapping[str, str]) -> str:
        values = [elementCodes.get(element) for element in _EconomicsStringModel._ElementToIndex.keys()]
        return survey.formatEconomicsString(*values, includeBrackets=False)

    def sanitizeString(self, string: str) -> str:
        return survey.formatEconomicsString(
            *survey.parseEconomicsString(string),
            includeBrackets=False)

    def extractElement(self, element: str, string: str) -> typing.Optional[str]:
        index = _EconomicsStringModel._ElementToIndex.get(element)
        if index is None:
            return None
        if index >= len(string):
            return None

        # If the element is Efficiency, return the sign that precedes it
        if index == 4:
            return string[3:4]

        return string[index]

    def indexToValidChars(self, index) -> typing.Optional[str]:
        validChars = _EconomicsStringModel._IndexToValidChars.get(index)
        if validChars is None:
            return None
        return common.ConstSequenceRef(validChars)

class _CultureStringModel(gui.ElementStringModelInterface):
    _ElementNames = (
        (astronomer.Culture.Element.Heterogeneity, 'Heterogeneity'),
        (astronomer.Culture.Element.Acceptance, 'Acceptance'),
        (astronomer.Culture.Element.Strangeness, 'Strangeness'),
        (astronomer.Culture.Element.Symbols, 'Symbols'))

    # This dictionary MUST be kept in index order
    _ElementToIndex = collections.OrderedDict([
        ('Heterogeneity', 0),
        ('Acceptance', 1),
        ('Strangeness', 2),
        ('Symbols', 3)])

    _ElementToValidCodes = {
        'Heterogeneity': survey.cultureHeterogeneityCodes(),
        'Acceptance': survey.cultureAcceptanceCodes(),
        'Strangeness': survey.cultureStrangenessCodes(),
        'Symbols': survey.cultureSymbolsCodes()}

    _IndexToValidChars = {
        0: survey.cultureHeterogeneityCodes(),
        1: survey.cultureAcceptanceCodes(),
        2: survey.cultureStrangenessCodes(),
        3: survey.cultureSymbolsCodes()}

    _ElementToAstroEnum = {
        'Heterogeneity': astronomer.Culture.Element.Heterogeneity,
        'Acceptance': astronomer.Culture.Element.Acceptance,
        'Strangeness': astronomer.Culture.Element.Strangeness,
        'Symbols': astronomer.Culture.Element.Symbols}

    def pattern(self) -> str:
        return '????'

    def elements(self) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_CultureStringModel._ElementToIndex.keys())

    def elementCodes(self, element: str) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_CultureStringModel._ElementToValidCodes.get(element))

    def codeDescription(self, element: str, code: str) -> typing.Optional[str]:
        astroEnum = _CultureStringModel._ElementToAstroEnum.get(element)
        if not astroEnum:
            return None
        elementDescriptions = astronomer.Culture.descriptionMap(element=astroEnum)
        return elementDescriptions.get(code)

    def formatString(self, elementCodes: typing.Mapping[str, str]) -> str:
        values = [elementCodes.get(element) for element in _CultureStringModel._ElementToIndex.keys()]
        return survey.formatCultureString(*values, includeBrackets=False)

    def sanitizeString(self, string: str) -> str:
        return survey.formatCultureString(
            *survey.parseCultureString(string),
            includeBrackets=False)

    def extractElement(self, element: str, string: str) -> typing.Optional[str]:
        index = _CultureStringModel._ElementToIndex.get(element)
        if index is None:
            return None
        if index >= len(string):
            return None
        return string[index]

    def indexToValidChars(self, index) -> typing.Optional[str]:
        validChars = _CultureStringModel._IndexToValidChars.get(index)
        if validChars is None:
            return None
        return common.ConstSequenceRef(validChars)

class _ElementEditWidget(QtWidgets.QWidget):
    stringEdited = QtCore.pyqtSignal(str)
    expandToggled = QtCore.pyqtSignal(bool)

    def __init__(
            self,
            model: gui.ElementStringModelInterface,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._lineEdit = gui.ElementStringLineEdit(model=model)
        self._lineEdit.textEdited.connect(self.stringEdited)

        self._expandButton = gui.ToolButtonEx()
        self._expandButton.setCheckable(True)
        self._expandButton.toggled.connect(self._handleExpandToggled)

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._lineEdit, 1)
        layout.addWidget(self._expandButton)

        self.setLayout(layout)

        self._updateExpandButton()

    def string(self) -> str:
        return self._lineEdit.text()

    def setString(self, string: str) -> None:
        self._lineEdit.setText(string)

    def expanded(self) -> bool:
        return self._expandButton.isChecked()

    def setExpanded(self, expanded: bool) -> None:
        if expanded == self._expandButton.isChecked():
            return

        self._expandButton.setChecked(expanded)

    def _updateExpandButton(self) -> None:
        expand = self._expandButton.isChecked()

        self._expandButton.setArrowType(
            QtCore.Qt.ArrowType.DownArrow if expand else QtCore.Qt.ArrowType.LeftArrow)

        self._expandButton.setToolTip('{action} element controls'.format(
            action='Hide' if expand else 'Show'))

        self.expandToggled.emit(expand)

    def _handleExpandToggled(self) -> None:
        self._updateExpandButton()
        self.expandToggled.emit(self._expandButton.isChecked())

class WorldModeWidget(QtWidgets.QWidget):
    commandExecuted = QtCore.pyqtSignal()

    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._universe = universe
        self._world: typing.Optional[astronomer.World] = None
        self._isUpdatingWorld = False

        self._nameEdit = gui.LineEditEx()
        self._nameEdit.enableDelayedTextEdited()
        self._nameEdit.delayedTextEdited.connect(self._modifyWorld)

        self._allegianceComboBox = gui.AutoCompleteComboBox(allowNone=True)
        allegiances = sorted(
            self._universe.allegiances(),
            key=lambda a: a.name())
        for allegiance in allegiances:
            self._allegianceComboBox.addItem(allegiance.name(), allegiance)
        self._allegianceComboBox.currentIndexChanged.connect(self._modifyWorld)

        self._zoneComboBox = gui.AutoCompleteComboBox(allowNone=True)
        for zone in astronomer.ZoneType:
            self._zoneComboBox.addItem(astronomer.zoneTypeDescription(zone), zone)
        self._zoneComboBox.currentIndexChanged.connect(self._modifyWorld)

        self._initUWPControls()

        self._economicsWidget = gui.ElementStringEditWidget(model=_EconomicsStringModel())
        self._economicsWidget.stringEdited.connect(self._modifyWorld)

        self._cultureWidget = gui.ElementStringEditWidget(model=_CultureStringModel())
        self._cultureWidget.stringEdited.connect(self._modifyWorld)

        self._nobilitiesWidget = gui.EnumListEditWidget(
            type=astronomer.NobilityType,
            textMap=astronomer.Nobilities.descriptionMap())
        self._nobilitiesWidget.enumsEdited.connect(self._modifyWorld)

        self._basesWidget = gui.EnumListEditWidget(
            type=astronomer.BaseType,
            textMap=astronomer.Bases.descriptionMap())
        self._basesWidget.enumsEdited.connect(self._modifyWorld)

        layout = gui.FormLayoutEx()
        layout.addRow('Name:', self._nameEdit)
        layout.addRow('Allegiance:', self._allegianceComboBox)
        layout.addRow('Zone:', self._zoneComboBox)
        layout.addRow('UWP:', self._uwpEditWidget)
        self._uwpElementWidgetIndex = layout.rowCount()
        layout.addWidget(self._uwpElementsWidget)
        layout.setRowVisibility(self._uwpElementWidgetIndex, self._uwpEditWidget.expanded())
        layout.addRow('Economics:', self._economicsWidget)
        layout.addRow('Culture:', self._cultureWidget)
        layout.addRow('Nobilities:', self._nobilitiesWidget)
        layout.addRow('Bases:', self._basesWidget)

        self.setLayout(layout)

        azathoth.UniverseEditor.instance().addPostUpdateObserver(self._universeContentChanged)

        self._syncControlsToWorld()

    def __del__(self) -> None:
        azathoth.UniverseEditor.instance().removeObserver(self._universeContentChanged)

    def setUniverse(self, universe: azathoth.EditableUniverse) -> None:
        if universe is self._universe:
            return

        self._universe = universe
        self._world = None
        self._syncControlsToWorld()

    def setWorld(self, world: typing.Optional[astronomer.World]) -> None:
        if world is self._world:
            return

        self._world = world
        self._syncControlsToWorld()

    def _initUWPControls(self) -> None:
        model = _UWPStringModel()

        self._uwpEditWidget = _ElementEditWidget(model=model)
        self._uwpEditWidget.stringEdited.connect(self._handleUWPStringChanged)
        self._uwpEditWidget.expandToggled.connect(self._handleUWPExpandToggled)

        self._uwpElementsWidget = gui.ElementStringWidget(model=model)
        self._uwpElementsWidget.stringEdited.connect(self._handleUWPStringChanged)

    def _handleUWPStringChanged(self, string: str) -> None:
        self._uwpEditWidget.setString(string)
        self._uwpElementsWidget.setString(string)
        self._modifyWorld()

    def _handleUWPExpandToggled(self, expand: bool) -> None:
        layout = self.layout()
        if isinstance(layout, gui.FormLayoutEx):
            layout.setRowVisibility(self._uwpElementWidgetIndex, expand)

    # TODO: Update items in allegiance combo box is allegiances change
    # - This includes military rule allegiances not just the main system allegiance
    # TODO: Update items in sophont population combo boxes if sophonts change
    def _syncControlsToWorld(self) -> None:
        hasWorld = self._world is not None

        # NOTE: Set the updating world flag while we're syncing controls to the
        # new world. This prevents signals generated by the controls due to the
        # state change from causing this control to generate a modify command.
        # We can't block signals on the controls as this breaks controls that
        # listen on their own internal signals in order to work (for example
        # AutoCompleteComboBox)
        self._isUpdatingWorld = True
        try:
            if hasWorld:
                self._nameEdit.setText(self._world.name())
                self._allegianceComboBox.setCurrentByUserData(self._world.allegiance())
                self._zoneComboBox.setCurrentByUserData(self._world.zone())
                self._uwpEditWidget.setString(self._world.uwp().string())
                self._uwpElementsWidget.setString(self._world.uwp().string())
                self._economicsWidget.setString(self._world.economics().string())
                self._cultureWidget.setString(self._world.culture().string())
                self._nobilitiesWidget.setCurrentEnums(self._world.nobilities().elements())
                self._basesWidget.setCurrentEnums(self._world.bases().elements())
            else:
                self._nameEdit.clear()

            self._nameEdit.setEnabled(hasWorld)
            self._allegianceComboBox.setEnabled(hasWorld)
            self._zoneComboBox.setEnabled(hasWorld)
            self._uwpEditWidget.setEnabled(hasWorld)
            self._uwpElementsWidget.setEnabled(hasWorld)
            self._economicsWidget.setEnabled(hasWorld)
            self._cultureWidget.setEnabled(hasWorld)
            self._nobilitiesWidget.setEnabled(hasWorld)
            self._basesWidget.setEnabled(hasWorld)
        finally:
            self._isUpdatingWorld = False

    _ModifyCount = 0
    def _modifyWorld(self) -> None:
        # TODO: Remove debug code
        WorldModeWidget._ModifyCount += 1
        print(f'Modify {WorldModeWidget._ModifyCount}')

        if self._isUpdatingWorld:
            # Don't generate the modify command if this function was called
            # due to controls emitting signals while they're being synced to
            # a new world.
            return

        if self._world is None:
            return

        try:
            # TODO: Pull variables from controls
            modifiedWorld = astronomer.World(
                entityId=self._world.entityId(),
                hex=self._world.hex(),
                name=self._nameEdit.text() if self._nameEdit.text() else None,
                allegiance=self._allegianceComboBox.currentUserData(),
                zone=self._zoneComboBox.currentUserData(),
                uwp=astronomer.UWP.fromString(self._uwpEditWidget.string()),
                economics=astronomer.Economics.fromString(self._economicsWidget.string()),
                culture=astronomer.Culture.fromString(self._cultureWidget.string()),
                nobilities=astronomer.Nobilities(self._nobilitiesWidget.currentEnums()),
                bases=astronomer.Bases(self._basesWidget.currentEnums()),
                systemWorlds=self._world.numberOfSystemWorlds(),
                pbg=self._world.pbg(),
                stellar=self._world.stellar(),
                tradeCodes=self._world.tradeCodes(),
                sophontPopulations=self._world.sophontPopulations(),
                rulingAllegiances=self._world.rulingAllegiances(),
                owningWorldRefs=self._world.ownerWorldReferences(),
                colonyWorldRefs=self._world.colonyWorldReferences())

            if self._world.isEquivalentTo(modifiedWorld):
                return # The world hasn't changed so nothing to do

            azathoth.UniverseEditor.instance().executeCommand(
                command=azathoth.ModifyWorldCommand(
                    universe=self._universe,
                    world=modifiedWorld))
            self.commandExecuted.emit()
        except Exception as ex:
            message = f'An error occurred when modifying world {self._world.entityId()!r}'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    def _universeContentChanged(
            self,
            universe: azathoth.EditableUniverse,
            changeEvent: azathoth.ChangeEvent
            ) -> None:
        if universe is not self._universe or self._world is None:
            return

        world = self._universe.entityById(self._world.entityId())
        if world is self._world:
            return

        if not isinstance(world, astronomer.World):
            world = None

        self._world = world
        self._syncControlsToWorld()