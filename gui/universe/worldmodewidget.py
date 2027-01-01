import astronomer
import azathoth
import cartographer
import collections
import common
import enum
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

class _PBGStringModel(gui.ElementStringModelInterface):
    _ElementNames = (
        (astronomer.PBG.Element.PopulationMultiplier, 'Population Multiplier'),
        (astronomer.PBG.Element.PlanetoidBelts, 'Planetoid Belts'),
        (astronomer.PBG.Element.GasGiants, 'Gas Giants'))

    # This dictionary MUST be kept in index order
    _ElementToIndex = collections.OrderedDict([
        ('Population Multiplier', 0),
        ('Planetoid Belts', 1),
        ('Gas Giants', 2)])

    _ElementToValidCodes = {
        'Population Multiplier': survey.pbgPopulationMultiplierCodes(),
        'Planetoid Belts': survey.pbgPlanetoidBeltsCodes(),
        'Gas Giants': survey.pbgGasGiantsCodes()}

    _IndexToValidChars = {
        0: survey.pbgPopulationMultiplierCodes(),
        1: survey.pbgPlanetoidBeltsCodes(),
        2: survey.pbgGasGiantsCodes()}

    _ElementToAstroEnum = {
        'Population Multiplier': astronomer.PBG.Element.PopulationMultiplier,
        'Planetoid Belts': astronomer.PBG.Element.PlanetoidBelts,
        'Gas Giants': astronomer.PBG.Element.GasGiants}

    def pattern(self) -> str:
        return '???'

    def elements(self) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_PBGStringModel._ElementToIndex.keys())

    def elementCodes(self, element: str) -> typing.Sequence[str]:
        return common.ConstSequenceRef(_PBGStringModel._ElementToValidCodes.get(element))

    def codeDescription(self, element: str, code: str) -> typing.Optional[str]:
        astroEnum = _PBGStringModel._ElementToAstroEnum.get(element)
        if not astroEnum:
            return None
        elementDescriptions = astronomer.PBG.descriptionMap(element=astroEnum)
        return elementDescriptions.get(code)

    def formatString(self, elementCodes: typing.Mapping[str, str]) -> str:
        values = [elementCodes.get(element) for element in _PBGStringModel._ElementToIndex.keys()]
        return survey.formatPBGString(*values)

    def sanitizeString(self, string: str) -> str:
        return survey.formatPBGString(*survey.parsePBGString(string))

    def extractElement(self, element: str, string: str) -> typing.Optional[str]:
        index = _PBGStringModel._ElementToIndex.get(element)
        if index is None:
            return None
        if index >= len(string):
            return None
        return string[index]

    def indexToValidChars(self, index) -> typing.Optional[str]:
        validChars = _PBGStringModel._IndexToValidChars.get(index)
        if validChars is None:
            return None
        return common.ConstSequenceRef(validChars)

class _ElementLineEditWidget(QtWidgets.QWidget):
    textEdited = QtCore.pyqtSignal(str)
    delayedTextEdited = QtCore.pyqtSignal(str)
    expandToggled = QtCore.pyqtSignal(bool)

    def __init__(
            self,
            model: gui.ElementStringModelInterface,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        self._lineEdit = gui.ElementStringLineEdit(model=model)
        self._lineEdit.textEdited.connect(self._handleStringEdited)
        self._lineEdit.delayedTextEdited.connect(self._handleDelayedStringEdited)

        self._expandButton = gui.ToolButtonEx()
        self._expandButton.setCheckable(True)
        self._expandButton.toggled.connect(self._handleExpandToggled)

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._lineEdit, 1)
        layout.addWidget(self._expandButton)

        self.setLayout(layout)

        self._updateExpandButton()

    def text(self) -> str:
        return self._lineEdit.text()

    def setText(self, text: str) -> None:
        self._lineEdit.setText(text)

    def expanded(self) -> bool:
        return self._expandButton.isChecked()

    def setExpanded(self, expanded: bool) -> None:
        if expanded == self._expandButton.isChecked():
            return

        self._expandButton.setChecked(expanded)

    def clear(self) -> None:
        self._lineEdit.clear()

    def setDelayedSignalMs(self, msecs: int) -> None:
        self._lineEdit.setDelayedSignalMs(msecs)

    def flushDelayedSignals(self) -> None:
        self._lineEdit.flushDelayedSignals()

    def _updateExpandButton(self) -> None:
        expand = self._expandButton.isChecked()

        self._expandButton.setArrowType(
            QtCore.Qt.ArrowType.DownArrow if expand else QtCore.Qt.ArrowType.LeftArrow)

        self._expandButton.setToolTip('{action} element controls'.format(
            action='Hide' if expand else 'Show'))

        self.expandToggled.emit(expand)

    # NOTE: Ignore the passed in text and retrieve the current text from
    # the line edit as the text that is passed in may be missing placeholder
    # characters (for example if delete bas been used to delete the last
    # character)
    def _handleStringEdited(self, text: str) -> None:
        self.textEdited.emit(self._lineEdit.text())

    def _handleDelayedStringEdited(self, text: str) -> None:
        self.delayedTextEdited.emit(self._lineEdit.text())

    def _handleExpandToggled(self) -> None:
        self._updateExpandButton()
        self.expandToggled.emit(self._expandButton.isChecked())

class _MoveWorldOverlay(gui.MapOverlay):
    _OverlayDepth = 1000
    _ValidHexLineColour = QtGui.QColor(cartographer.makeAlphaColour(
        alpha=128,
        colour=common.HtmlColours.TravellerGreen))
    _InvalidHexLineColour = QtGui.QColor(cartographer.makeAlphaColour(
        alpha=128,
        colour=common.HtmlColours.TravellerRed))
    _LineWidth = 3

    def __init__(
            self,
            universe: astronomer.Universe,
            onCompleteCallback: typing.Callable[[astronomer.HexPosition], typing.Any]
            ):
        super().__init__(depth=_MoveWorldOverlay._OverlayDepth, enabled=True)

        self._universe = universe
        self._onCompleteCallback = onCompleteCallback
        self._cursorHex = None
        self._overlay = gui.HexMapOverlay(
            depth=_MoveWorldOverlay._OverlayDepth,
            enabled=True,
            lineWidth=_MoveWorldOverlay._LineWidth)

    def setUniverse(self, universe: astronomer.Universe) -> None:
        if universe is self._universe:
            return

        self._universe = universe
        self._cursorHex = None
        self._overlay.clear()

    def handleLeftClick(self, hex: astronomer.HexPosition) -> bool:
        isValidHex = self._isValidHex(hex)
        if isValidHex:
            self._onCompleteCallback(hex)

        return True

    def cursorHexUpdate(self, hex: astronomer.HexPosition) -> bool:
        if hex == self._cursorHex:
            return False

        isValidHex = self._isValidHex(hex)

        self._overlay.setLineColour(
            _MoveWorldOverlay._ValidHexLineColour
            if isValidHex else
            _MoveWorldOverlay._InvalidHexLineColour)
        self._overlay.setFillColour(
            _MoveWorldOverlay._ValidHexLineColour
            if isValidHex else
            _MoveWorldOverlay._InvalidHexLineColour)

        self._cursorHex = hex
        self._overlay.clear()
        self._overlay.addHex(self._cursorHex)
        return True

    def reset(self) -> None:
        self._cursorHex = None
        self._overlay.clear()

    def draw(
            self,
            painter: QtGui.QPainter,
            currentScale: gui.MapScale
            ) -> bool:
        return self._overlay.draw(painter=painter, currentScale=currentScale)

    def _isValidHex(self, hex: astronomer.HexPosition) -> bool:
        world = self._universe.worldByPosition(hex)
        sector = self._universe.sectorByPosition(hex)
        # To be valid the hex must be located in a sector and a position
        # where there is not currently a world
        return sector is not None and world is None

class WorldModeWidget(gui.ModeWidget):
    class State(enum.Enum):
        Edit = 0
        Move = 1

    commandExecuted = QtCore.pyqtSignal()

    _DelayedEditMs = 1000

    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            mapWidget: gui.MapWidgetEx,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(universe=universe, mapWidget=mapWidget, parent=parent)

        self._world: typing.Optional[astronomer.World] = None
        self._isUpdatingWorld = False
        self._syncedWorldId: typing.Optional[str] = None
        self._state = WorldModeWidget.State.Edit

        self._moveWorldOverlay = _MoveWorldOverlay(
            universe=universe,
            onCompleteCallback=self._completeWorldMove)

        layout = gui.FormLayoutEx()
        self._createNameControls(layout)
        self._createAllegianceControls(layout)
        self._createZoneControls(layout)
        self._createUWPControls(layout)
        self._createEconomicsControls(layout)
        self._createCultureControls(layout)
        self._createPBGControls(layout)
        self._createSystemWorldsControls(layout)
        self._createNobilitiesControls(layout)
        self._createBasesControls(layout)
        self._createTradeCodeControls(layout)
        self._createStellarControls(layout)
        self._createSophontPopulationControls(layout)
        self._createRulingAllegianceControls(layout)
        self._createOwningWorldControls(layout)
        self._createColonyWorldControls(layout)
        self._createResearchStationsControls(layout)
        self._createCustomRemarksControls(layout)

        self._createActions()

        self._syncControls()
        self._syncActions()

        self.setLayout(layout)

        # Keep this widget at it's natural minimum height as controls inside
        # it expand/collapse. This is done to help prevent jitter when those
        # controls are expanded/collapsed
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Minimum)

    def activateMode(self) -> None:
        super().activateMode()

        self._attachMapWidget()

        self._syncControls()
        self._syncActions()

    def deactivateMode(self) -> None:
        # Flush any delayed signals so they are processed before the
        # mode change takes place
        self._flushDelayedSignals()

        super().deactivateMode()

        if self._state is WorldModeWidget.State.Move:
            self._cancelWorldMove()

        self._detachMapWidget()

    def setUniverse(self, universe: azathoth.EditableUniverse) -> None:
        if universe is self._universe:
            return

        super().setUniverse(universe=universe)

        self._moveWorldOverlay.setUniverse(universe=universe)
        self._syncControls()

    def eventFilter(self, obj: QtCore.QObject, event: QtCore.QEvent) -> bool:
        if obj is self._mapWidget:
            if event.type() == QtCore.QEvent.Type.KeyPress:
                assert(isinstance(event, QtGui.QKeyEvent))
                if event.modifiers() == QtCore.Qt.KeyboardModifier.NoModifier:
                    if event.key() == QtCore.Qt.Key.Key_Escape:
                        if self._state is WorldModeWidget.State.Move:
                            self._cancelWorldMove()
                            event.accept()
                            return True

        return super().eventFilter(obj, event)

    def _createNameControls(self, layout: gui.FormLayoutEx) -> None:
        self._nameEdit = gui.LineEditEx()
        self._nameEdit.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._nameEdit.delayedTextEdited.connect(self._handleModifyWorld)

        layout.addRow('Name:', self._nameEdit)

    def _createAllegianceControls(self, layout: gui.FormLayoutEx) -> None:
        self._allegianceComboBox = gui.AllegianceComboBox(
            allegiances=self._universe.allegiances(),
            allowNone=True)
        self._allegianceComboBox.currentIndexChanged.connect(self._handleModifyWorld)

        layout.addRow('Allegiance:', self._allegianceComboBox)

    def _createZoneControls(self, layout: gui.FormLayoutEx) -> None:
        self._zoneComboBox = gui.ZoneComboBox(allowNone=True)
        self._zoneComboBox.currentIndexChanged.connect(self._handleModifyWorld)

        layout.addRow('Zone:', self._zoneComboBox)

    def _createUWPControls(self, layout: gui.FormLayoutEx) -> None:
        model = _UWPStringModel()

        self._uwpEditWidget = _ElementLineEditWidget(model=model)
        self._uwpEditWidget.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._uwpEditWidget.delayedTextEdited.connect(self._handleUWPStringChanged)
        self._uwpEditWidget.expandToggled.connect(self._handleUWPExpandToggled)

        self._uwpElementsWidget = gui.ElementStringWidget(model=model)
        self._uwpElementsWidget.textEdited.connect(self._handleUWPStringChanged)

        self._uwpExpander = gui.ExpanderWidget()
        self._uwpExpander.setHeaderVisible(False)
        self._uwpExpander.setContent(self._uwpElementsWidget)

        layout.addRow('UWP:', self._uwpEditWidget)
        layout.addWidget(self._uwpExpander)

    def _createEconomicsControls(self, layout: gui.FormLayoutEx) -> None:
        model = _EconomicsStringModel()

        self._economicsEditWidget = _ElementLineEditWidget(model=model)
        self._economicsEditWidget.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._economicsEditWidget.delayedTextEdited.connect(self._handleEconomicsStringChanged)
        self._economicsEditWidget.expandToggled.connect(self._handleEconomicsExpandToggled)

        self._economicsElementsWidget = gui.ElementStringWidget(model=model)
        self._economicsElementsWidget.textEdited.connect(self._handleEconomicsStringChanged)

        self._economicsExpander = gui.ExpanderWidget()
        self._economicsExpander.setHeaderVisible(False)
        self._economicsExpander.setContent(self._economicsElementsWidget)

        layout.addRow('Economics:', self._economicsEditWidget)
        layout.addWidget(self._economicsExpander)

    def _createCultureControls(self, layout: gui.FormLayoutEx) -> None:
        model = _CultureStringModel()

        self._cultureEditWidget = _ElementLineEditWidget(model=model)
        self._cultureEditWidget.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._cultureEditWidget.delayedTextEdited.connect(self._handleCultureStringChanged)
        self._cultureEditWidget.expandToggled.connect(self._handleCultureExpandToggled)

        self._cultureElementsWidget = gui.ElementStringWidget(model=model)
        self._cultureElementsWidget.textEdited.connect(self._handleCultureStringChanged)

        self._cultureExpander = gui.ExpanderWidget()
        self._cultureExpander.setHeaderVisible(False)
        self._cultureExpander.setContent(self._cultureElementsWidget)

        layout.addRow('Culture:', self._cultureEditWidget)
        layout.addWidget(self._cultureExpander)

    def _createNobilitiesControls(self, layout: gui.FormLayoutEx) -> None:
        self._nobilitiesChipList = gui.EnumChipList(
            enumType=astronomer.NobilityType,
            textMapping=astronomer.Nobilities.descriptionMap())
        self._nobilitiesChipList.chipsEdited.connect(self._handleModifyWorld)

        layout.addRow('Nobilities:', self._nobilitiesChipList)

    def _createBasesControls(self, layout: gui.FormLayoutEx) -> None:
        self._basesChipList = gui.EnumChipList(
            enumType=astronomer.BaseType,
            textMapping=astronomer.Bases.descriptionMap())
        self._basesChipList.chipsEdited.connect(self._handleModifyWorld)

        layout.addRow('Bases:', self._basesChipList)

    def _createPBGControls(self, layout: gui.FormLayoutEx) -> None:
        model = _PBGStringModel()

        self._pbgEditWidget = _ElementLineEditWidget(model=model)
        self._pbgEditWidget.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._pbgEditWidget.delayedTextEdited.connect(self._handlePBGStringChanged)
        self._pbgEditWidget.expandToggled.connect(self._handlePBGExpandToggled)

        self._pbgElementsWidget = gui.ElementStringWidget(model=model)
        self._pbgElementsWidget.textEdited.connect(self._handlePBGStringChanged)

        self._pbgExpander = gui.ExpanderWidget()
        self._pbgExpander.setHeaderVisible(False)
        self._pbgExpander.setContent(self._pbgElementsWidget)

        layout.addRow('PBG:', self._pbgEditWidget)
        layout.addWidget(self._pbgExpander)

    def _createSystemWorldsControls(self, layout: gui.FormLayoutEx) -> None:
        self._systemWorldSpinBox = gui.SystemWorldsSpinBox()
        self._systemWorldSpinBox.setDelayedSignalMs(WorldModeWidget._DelayedEditMs)
        self._systemWorldSpinBox.delayedTextChanged.connect(self._handleModifyWorld)

        layout.addRow('System Worlds:', self._systemWorldSpinBox)

    def _createTradeCodeControls(self, layout: gui.FormLayoutEx) -> None:
        self._tradeCodesChipList = gui.EnumChipList(
            enumType=astronomer.TradeCode,
            textMapping=astronomer.tradeCodeNameMap())
        self._tradeCodesChipList.chipsEdited.connect(self._handleModifyWorld)

        layout.addRow('Trade Codes:', self._tradeCodesChipList)

    def _createStellarControls(self, layout: gui.FormLayoutEx) -> None:
        self._stellarTable = gui.StellarTable()
        self._stellarTable.itemsEdited.connect(self._handleModifyWorld)
        self._stellarExpander = self._createParameterExpander(
            layout=layout,
            label='Stellar',
            table=self._stellarTable)

    def _createSophontPopulationControls(self, layout: gui.FormLayoutEx) -> None:
        self._sophontPopulationTable = gui.SophontPopulationTable()
        self._sophontPopulationTable.setSophonts(self._universe.sophonts())
        self._sophontPopulationTable.itemsEdited.connect(self._handleModifyWorld)
        self._sophontPopulationExpander = self._createParameterExpander(
            layout=layout,
            label='Sophont Populations',
            table=self._sophontPopulationTable)

    def _createRulingAllegianceControls(self, layout: gui.FormLayoutEx) -> None:
        self._rulingAllegianceTable = gui.RulingAllegianceTable()
        self._rulingAllegianceTable.setAllegiances(self._universe.allegiances())
        self._rulingAllegianceTable.itemsEdited.connect(self._handleModifyWorld)
        self._rulingAllegianceExpander = self._createParameterExpander(
            layout=layout,
            label='Ruling Allegiances',
            table=self._rulingAllegianceTable)

    def _createOwningWorldControls(self, layout: gui.FormLayoutEx) -> None:
        self._owningWorldTable = gui.WorldHexTable(universe=self._universe)
        self._owningWorldTable.itemsEdited.connect(self._handleModifyWorld)
        self._owningWorldExpander = self._createParameterExpander(
            layout=layout,
            label='Owned By',
            table=self._owningWorldTable)

    def _createColonyWorldControls(self, layout: gui.FormLayoutEx) -> None:
        self._colonyWorldTable = gui.WorldHexTable(universe=self._universe)
        self._colonyWorldTable.itemsEdited.connect(self._handleModifyWorld)
        self._colonyWorldExpander = self._createParameterExpander(
            layout=layout,
            label='Colonies',
            table=self._colonyWorldTable)

    def _createResearchStationsControls(self, layout: gui.FormLayoutEx) -> None:
        self._researchStationChipList = gui.EnumChipList(
            enumType=astronomer.ResearchStation,
            textMapping=astronomer.researchStationNameMap())
        self._researchStationChipList.chipsEdited.connect(self._handleModifyWorld)
        self._researchStationsExpander = self._createParameterExpander(
            layout=layout,
            label='Research Stations',
            table=self._researchStationChipList)

    def _createCustomRemarksControls(self, layout: gui.FormLayoutEx) -> None:
        self._customRemarksChipList = gui.ChipList()
        self._customRemarksChipList.setMaxDisplayLength(40)
        self._customRemarksChipList.setPlaceholderText('Enter a remark')
        self._customRemarksChipList.chipsEdited.connect(self._handleModifyWorld)
        self._customRemarksExpander = self._createParameterExpander(
            layout=layout,
            label='Custom Remarks',
            table=self._customRemarksChipList)

    def _createParameterExpander(
            self,
            layout: gui.FormLayoutEx,
            label: str,
            table: gui.WorldParameterTable
            ) -> gui.ExpanderWidget:
        expander = gui.ExpanderWidget(label)
        expander.setContent(table)
        layout.addRow(expander)
        return expander

    def _createActions(self) -> None:
        self._addWorldAction = QtWidgets.QAction(gui.loadIcon(gui.Icon.Plus), 'Add World', self)
        self._addWorldAction.triggered.connect(self._handleAddWorld)
        self._addWorldAction.setShortcut(QtGui.QKeySequence.StandardKey.Save)
        self.addAction(self._addWorldAction)

        self._deleteWorldAction = QtWidgets.QAction(gui.loadIcon(gui.Icon.Cross), 'Delete World', self)
        self._deleteWorldAction.triggered.connect(self._handleDeleteWorld)
        self._deleteWorldAction.setShortcut(QtGui.QKeySequence.StandardKey.Save)
        self.addAction(self._deleteWorldAction)

        self._moveWorldAction = QtWidgets.QAction(gui.loadIcon(gui.Icon.ArrowsMove), 'Move World', self)
        self._moveWorldAction.triggered.connect(self._handleMoveWorld)
        # TODO: Could do with a keyboard shortcut
        self.addAction(self._moveWorldAction)

    def _syncControls(self) -> None:
        hasWorld = self._world is not None
        worldId = self._world.entityId() if self._world else None
        worldChanged = worldId != self._syncedWorldId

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
                self._allegianceComboBox.setCurrentAllegiance(self._world.allegiance())
                self._zoneComboBox.setCurrentZone(self._world.zone())
                self._uwpEditWidget.setText(self._world.uwp().string())
                self._uwpElementsWidget.setText(self._world.uwp().string())
                self._economicsEditWidget.setText(self._world.economics().string())
                self._economicsElementsWidget.setText(self._world.economics().string())
                self._cultureEditWidget.setText(self._world.culture().string())
                self._cultureElementsWidget.setText(self._world.culture().string())
                self._pbgEditWidget.setText(self._world.pbg().string())
                self._pbgElementsWidget.setText(self._world.pbg().string())
                self._systemWorldSpinBox.setValue(self._world.numberOfSystemWorlds())
                self._nobilitiesChipList.setCurrentEnums(self._world.nobilities().elements())
                self._basesChipList.setCurrentEnums(self._world.bases().elements())
                self._tradeCodesChipList.setCurrentEnums(self._world.tradeCodes())
                self._stellarTable.setStellar(
                    self._world.stellar(),
                    force=worldChanged)
                self._sophontPopulationTable.setSophonts(self._universe.sophonts())
                self._sophontPopulationTable.setSophontPopulations(
                    self._world.sophontPopulations(),
                    force=worldChanged)
                self._rulingAllegianceTable.setAllegiances(self._universe.allegiances())
                self._rulingAllegianceTable.setRulingAllegiances(
                    self._world.rulingAllegiances(),
                    force=worldChanged)
                self._owningWorldTable.setContext(
                    universe=self._universe,
                    sourceWorld=self._world)
                self._owningWorldTable.setWorldHexes(
                    self._world.ownerHexes(),
                    force=worldChanged)
                self._colonyWorldTable.setContext(
                    universe=self._universe,
                    sourceWorld=self._world)
                self._colonyWorldTable.setWorldHexes(
                    self._world.colonyHexes(),
                    force=worldChanged)
                self._researchStationChipList.setCurrentEnums(self._world.researchStations())
                self._customRemarksChipList.setCurrentChips(self._world.customRemarks())
            else:
                self._nameEdit.clear()
                self._allegianceComboBox.setCurrentAllegiance(None)
                self._zoneComboBox.setCurrentZone(None)
                self._uwpEditWidget.clear()
                self._uwpElementsWidget.clear()
                self._economicsEditWidget.clear()
                self._economicsElementsWidget.clear()
                self._cultureEditWidget.clear()
                self._cultureElementsWidget.clear()
                self._pbgEditWidget.clear()
                self._pbgElementsWidget.clear()
                self._systemWorldSpinBox.clear()
                self._nobilitiesChipList.clear()
                self._basesChipList.clear()
                self._tradeCodesChipList.clear()
                self._stellarTable.setStellar(
                    astronomer.Stellar(),
                    force=worldChanged)
                self._sophontPopulationTable.setSophontPopulations(
                    [],
                    force=worldChanged)
                self._sophontPopulationTable.setSophonts(self._universe.sophonts())
                self._rulingAllegianceTable.setRulingAllegiances(
                    [],
                    force=worldChanged)
                self._rulingAllegianceTable.setAllegiances(self._universe.allegiances())
                self._owningWorldTable.setContext(
                    universe=self._universe,
                    sourceWorld=None)
                self._owningWorldTable.setWorldHexes(
                    [],
                    force=worldChanged)
                self._colonyWorldTable.setContext(
                    universe=self._universe,
                    sourceWorld=None)
                self._colonyWorldTable.setWorldHexes(
                    [],
                    force=worldChanged)
                self._researchStationChipList.clear()
                self._customRemarksChipList.clear()

            enableControls = hasWorld and self._state is WorldModeWidget.State.Edit
            self._syncedWorldId = worldId
            self._nameEdit.setEnabled(enableControls)
            self._allegianceComboBox.setEnabled(enableControls)
            self._zoneComboBox.setEnabled(enableControls)
            self._uwpEditWidget.setEnabled(enableControls)
            self._uwpElementsWidget.setEnabled(enableControls)
            self._economicsEditWidget.setEnabled(enableControls)
            self._economicsElementsWidget.setEnabled(enableControls)
            self._cultureEditWidget.setEnabled(enableControls)
            self._cultureElementsWidget.setEnabled(enableControls)
            self._pbgEditWidget.setEnabled(enableControls)
            self._pbgElementsWidget.setEnabled(enableControls)
            self._systemWorldSpinBox.setEnabled(enableControls)
            self._nobilitiesChipList.setEnabled(enableControls)
            self._basesChipList.setEnabled(enableControls)
            self._tradeCodesChipList.setEnabled(enableControls)
            self._stellarTable.setEnabled(enableControls)
            self._sophontPopulationTable.setEnabled(enableControls)
            self._rulingAllegianceTable.setEnabled(enableControls)
            self._owningWorldTable.setEnabled(enableControls)
            self._colonyWorldTable.setEnabled(enableControls)
            self._researchStationChipList.setEnabled(enableControls)
            self._customRemarksChipList.setEnabled(enableControls)
        finally:
            self._isUpdatingWorld = False

    def _syncActions(self) -> None:
        isEditMode = self._state is WorldModeWidget.State.Edit
        hasSelectedHex = self._mapHexSelection() is not None
        hasSelectedWorld = self._world is not None
        self._addWorldAction.setEnabled(isEditMode and (hasSelectedHex and not hasSelectedWorld))
        self._deleteWorldAction.setEnabled(isEditMode and hasSelectedWorld)
        self._moveWorldAction.setEnabled(isEditMode and hasSelectedWorld)

    # TODO: This is hacky
    def _flushDelayedSignals(self) -> None:
        self._nameEdit.flushDelayedSignals()
        self._allegianceComboBox.flushDelayedSignals()
        self._zoneComboBox.flushDelayedSignals()
        self._uwpEditWidget.flushDelayedSignals()
        #self._uwpElementsWidget.flushDelayedSignals()
        self._economicsEditWidget.flushDelayedSignals()
        #self._economicsElementsWidget.flushDelayedSignals()
        self._cultureEditWidget.flushDelayedSignals()
        #self._cultureElementsWidget.flushDelayedSignals()
        self._pbgEditWidget.flushDelayedSignals()
        #self._pbgElementsWidget.flushDelayedSignals()
        self._systemWorldSpinBox.flushDelayedSignals()
        #self._nobilitiesChipList.flushDelayedSignals()
        #self._basesChipList.flushDelayedSignals()
        #self._tradeCodesChipList.flushDelayedSignals()
        #self._sophontPopulationTable.flushDelayedSignals()
        #self._sophontPopulationTable.flushDelayedSignals()
        #self._rulingAllegianceTable.flushDelayedSignals()
        #self._rulingAllegianceTable.flushDelayedSignals()
        #self._owningWorldTable.flushDelayedSignals()
        #self._owningWorldTable.flushDelayedSignals()
        #self._colonyWorldTable.flushDelayedSignals()
        #self._colonyWorldTable.flushDelayedSignals()
        #self._stellarTable.flushDelayedSignals()

    def _handleUWPStringChanged(self, string: str) -> None:
        self._uwpEditWidget.setText(string)
        self._uwpElementsWidget.setText(string)
        self._handleModifyWorld()

    def _handleUWPExpandToggled(self, expand: bool) -> None:
        self._uwpExpander.setExpanded(expand)

    def _handleEconomicsStringChanged(self, string: str) -> None:
        self._economicsEditWidget.setText(string)
        self._economicsElementsWidget.setText(string)
        self._handleModifyWorld()

    def _handleEconomicsExpandToggled(self, expand: bool) -> None:
        self._economicsExpander.setExpanded(expand)

    def _handleCultureStringChanged(self, string: str) -> None:
        self._cultureEditWidget.setText(string)
        self._cultureElementsWidget.setText(string)
        self._handleModifyWorld()

    def _handleCultureExpandToggled(self, expand: bool) -> None:
        self._cultureExpander.setExpanded(expand)

    def _handlePBGStringChanged(self, string: str) -> None:
        self._pbgEditWidget.setText(string)
        self._pbgElementsWidget.setText(string)
        self._handleModifyWorld()

    def _handlePBGExpandToggled(self, expand: bool) -> None:
        self._pbgExpander.setExpanded(expand)

    def _handleUniverseContentChanged(
            self,
            universe: azathoth.EditableUniverse,
            changeEvent: azathoth.ChangeEvent
            ) -> None:
        if universe is not self._universe:
            return

        self._allegianceComboBox.setAllegiances(self._universe.allegiances())
        self._sophontPopulationTable.setSophonts(self._universe.sophonts())
        self._rulingAllegianceTable.setAllegiances(self._universe.allegiances())

        world = self._mapWorldSelection()
        if world is self._world:
            return

        self._world = world
        self._syncControls()
        self._syncActions()

    def _handleMapSelectionChanged(self) -> None:
        if self._state is WorldModeWidget.State.Edit:
            selectedWorld = self._mapWorldSelection()
            if selectedWorld is self._world:
                return

            self._world = selectedWorld
            self._syncControls()
            self._syncActions()

    def _handleAddWorld(self) -> None:
        selectedHex = self._mapHexSelection()
        if selectedHex is None:
            gui.MessageBoxEx.information(
                parent=self,
                text='Select a hex to place the world in')
            return

        try:
            newWorld = astronomer.World(
                hex=selectedHex,
                orbit=0) # TODO: Not sure what the default orbit should be
            azathoth.UniverseEditor.instance().executeCommand(
                command=azathoth.CreateWorldCommand(
                    universe=self._universe,
                    world=newWorld))
            self.commandExecuted.emit()
        except Exception as ex:
            message = 'An error occurred when adding a new world'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    def _handleDeleteWorld(self) -> None:
        if self._world is None:
            return

        try:
            azathoth.UniverseEditor.instance().executeCommand(
                command=azathoth.DeleteWorldCommand(
                    universe=self._universe,
                    world=self._world))
            self.commandExecuted.emit()
        except Exception as ex:
            message = 'An error occurred when adding a new world'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    def _handleMoveWorld(self) -> None:
        if self._world is None:
            return

        self._startWorldMove()

    def _handleModifyWorld(self) -> None:
        if self._isUpdatingWorld:
            # Don't generate the modify command if this function was called
            # due to controls emitting signals while they're being synced to
            # a new world.
            return

        if self._world is None:
            return

        try:
            modifiedWorld = astronomer.World(
                entityId=self._world.entityId(),
                hex=self._world.hex(),
                orbit=self._world.orbit(),
                name=self._nameEdit.text() if self._nameEdit.text() else None,
                allegiance=self._allegianceComboBox.currentAllegiance(),
                zone=self._zoneComboBox.currentZone(),
                uwp=astronomer.UWP.fromString(self._uwpEditWidget.text()),
                economics=astronomer.Economics.fromString(self._economicsEditWidget.text()),
                culture=astronomer.Culture.fromString(self._cultureEditWidget.text()),
                pbg=astronomer.PBG.fromString(self._pbgEditWidget.text()),
                systemWorlds=self._systemWorldSpinBox.value(),
                nobilities=astronomer.Nobilities(self._nobilitiesChipList.currentEnums()),
                bases=astronomer.Bases(self._basesChipList.currentEnums()),
                stellar=self._stellarTable.stellar(),
                tradeCodes=self._tradeCodesChipList.currentEnums(),
                sophontPopulations=self._sophontPopulationTable.sophontPopulations(),
                rulingAllegiances=self._rulingAllegianceTable.rulingAllegiances(),
                ownerHexes=self._owningWorldTable.worldHexes(),
                colonyHexes=self._colonyWorldTable.worldHexes(),
                researchStations=self._researchStationChipList.currentEnums(),
                customRemarks=self._customRemarksChipList.currentChips())

            if self._world.isEquivalentTo(modifiedWorld):
                return # The world hasn't changed so nothing to do

            azathoth.UniverseEditor.instance().executeCommand(
                command=azathoth.ModifyWorldCommand(
                    universe=self._universe,
                    world=modifiedWorld))

            self._world = modifiedWorld

            self.commandExecuted.emit()
        except Exception as ex:
            message = f'An error occurred when modifying world {self._world.entityId()!r}'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    def _mapHexSelection(self) -> typing.Optional[astronomer.HexPosition]:
        selection = self._mapWidget.selectedHexes()
        return selection[0] if selection else None

    def _mapWorldSelection(self) -> typing.Optional[astronomer.World]:
        selectedHex = self._mapHexSelection()
        if selectedHex is None:
            return None
        return self._universe.worldByPosition(selectedHex)

    def _attachMapWidget(self) -> None:
        self._mapWidget.setSelectionMode(gui.MapWidgetEx.SelectionMode.SingleSelection)
        self._mapWidget.setSelectionCategory(gui.MapWidgetEx.SelectionCategory.HexSelection)
        self._mapWidget.enableDeadSpaceSelection(True)
        self._mapWidget.installEventFilter(self)
        self._mapWidget.selectionChanged.connect(self._handleMapSelectionChanged)

    def _detachMapWidget(self) -> None:
        self._mapWidget.removeEventFilter(self)
        self._mapWidget.selectionChanged.disconnect(self._handleMapSelectionChanged)

    def _startWorldMove(self) -> None:
        if self._state is WorldModeWidget.State.Move:
            return

        self._state = WorldModeWidget.State.Move
        self._moveWorldOverlay.reset()
        self._mapWidget.addOverlay(self._moveWorldOverlay)

        self._syncControls()
        self._syncActions()

    def _completeWorldMove(self, newHex: astronomer.HexPosition) -> None:
        if self._state is not WorldModeWidget.State.Move:
            return

        try:
            if self._world is None:
                return

            if newHex == self._world.hex():
                return

            if self._universe.worldByPosition(newHex):
                # TODO: Display an error telling the user there is already a world at this
                # location. Could prompt asking if they wanted to replace it.
                return

            if not self._universe.sectorByPosition(newHex):
                # TODO: Display an error telling the user there is no sector at this
                # location. Could prompt asking if they want to create one.
                return

            try:
                modifiedWorld = astronomer.World(
                    hex=newHex,
                    entityId=self._world.entityId(),
                    orbit=self._world.orbit(),
                    name=self._world.name(),
                    allegiance=self._world.allegiance(),
                    zone=self._world.zone(),
                    uwp=self._world.uwp(),
                    economics=self._world.economics(),
                    culture=self._world.culture(),
                    pbg=self._world.pbg(),
                    systemWorlds=self._world.numberOfSystemWorlds(),
                    nobilities=self._world.nobilities(),
                    bases=self._world.bases(),
                    stellar=self._world.stellar(),
                    tradeCodes=self._world.tradeCodes(),
                    sophontPopulations=self._world.sophontPopulations(),
                    rulingAllegiances=self._world.rulingAllegiances(),
                    ownerHexes=self._world.ownerHexes(),
                    colonyHexes=self._world.colonyHexes(),
                    researchStations=self._world.researchStations(),
                    customRemarks=self._world.customRemarks())

                azathoth.UniverseEditor.instance().executeCommand(
                    command=azathoth.ModifyWorldCommand(
                        universe=self._universe,
                        world=modifiedWorld))

                self._world = modifiedWorld
                self._mapWidget.selectHex(hex=newHex)

                self.commandExecuted.emit()
            except Exception as ex:
                message = f'An error occurred when moving world {self._world.entityId()!r}'
                logging.critical(message, exc_info=ex)
                gui.MessageBoxEx.critical(
                    parent=self,
                    text=message,
                    exception=ex)

                return
        finally:
            self._cancelWorldMove()

    def _cancelWorldMove(self) -> None:
        if self._state is not WorldModeWidget.State.Move:
            return

        self._mapWidget.removeOverlay(self._moveWorldOverlay)

        self._state = WorldModeWidget.State.Edit
        self._syncControls()
        self._syncActions()