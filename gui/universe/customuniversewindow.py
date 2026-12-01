import app
import astronomer
import azathoth
import cartographer
import common
import enum
import gui
import logging
import survey
import typing
from PyQt5 import QtCore, QtWidgets, QtGui

# TODO: Welcome message
# - Cover fact universe no longer auto updates to latest traveller map data and how the user can update it
# TODO: Need to save changes made to universe
# TODO: Something that causes other windows to update when new sectors are imported
# TODO: Option to update unmodified sectors to the versions from the stock database
# TODO: Ideally I would have more editor stuff in place for the first release
#   - System editor
#   - Route editor
#   - Border/Region editor
#   - Sophont editor
#   - Allegiance editor
#   - Label editor
#   - Sector editor (sector/subsector name etc)

class CustomUniverseWindow(gui.WindowWidget):
    class Mode(enum.IntEnum):
        World = 0
    DefaultMode = Mode.World

    class Actions(enum.StrEnum):
        Undo = 'undo'
        Redo = 'redo'

    def __init__(self) -> None:
        super().__init__(
            title='Custom Universe',
            configSection='CustomUniverseWindow')

        self._mode = CustomUniverseWindow.DefaultMode
        self._modeToWidgetMap: typing.Dict[CustomUniverseWindow.Mode, QtWidgets.QWidget] = {}

        universe = astronomer.WorldManager.instance().universe()
        rules = app.Config.instance().value(option=app.ConfigOption.Rules)
        mapStyle = app.Config.instance().value(option=app.ConfigOption.MapStyle)
        mapOptions = app.Config.instance().value(option=app.ConfigOption.MapOptions)
        mapRendering = app.Config.instance().value(option=app.ConfigOption.MapRendering)
        mapAnimations = app.Config.instance().value(option=app.ConfigOption.MapAnimations)
        worldTagging = app.Config.instance().value(option=app.ConfigOption.WorldTagging)
        taggingColours = app.Config.instance().value(option=app.ConfigOption.TaggingColours)
        app.Config.instance().configChanged.connect(self._appConfigChanged)

        self._mapWidget = gui.MapWidgetEx(
            universe=universe,
            rules=rules,
            style=mapStyle,
            options=mapOptions,
            rendering=mapRendering,
            animated=mapAnimations,
            worldTagging=worldTagging,
            taggingColours=taggingColours)
        self._mapWidget.setSelectionMode(gui.MapWidgetEx.SelectionMode.SingleSelection)
        self._mapWidget.setSelectionCategory(gui.MapWidgetEx.SelectionCategory.HexSelection)
        self._mapWidget.enableDeadSpaceSelection(True)
        self._mapWidget.selectionChanged.connect(self._mapSelectionChanged)
        self._mapWidget.mapStyleChanged.connect(self._mapStyleChanged)
        self._mapWidget.mapOptionsChanged.connect(self._mapOptionsChanged)
        self._mapWidget.mapRenderingChanged.connect(self._mapRenderingChanged)
        self._mapWidget.mapAnimationChanged.connect(self._mapAnimationChanged)
        self._mapWidget.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self._mapWidget.customContextMenuRequested.connect(self._mapShowContextMenu)

        windowLayout = QtWidgets.QVBoxLayout()
        windowLayout.addWidget(self._mapWidget)

        self._actions: typing.Dict[CustomUniverseWindow.Actions, QtWidgets.QAction] = {}
        self._createActions()

        self.resize(640, 480)
        self.setLayout(windowLayout)

        self._worldModeWidget = gui.WorldModeWidget(universe=universe)
        self._worldModeWidget.commandExecuted.connect(self._syncActions)
        self._modeToWidgetMap[CustomUniverseWindow.Mode.World] = self._worldModeWidget

        self._modeControlsStack = QtWidgets.QStackedWidget()
        self._modeControlsStack.addWidget(self._worldModeWidget)

        self._scrollArea = gui.ScrollAreaEx()
        self._scrollArea.setWidgetResizable(True)
        self._scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self._scrollArea.setWidget(self._modeControlsStack)

        panelLayout = QtWidgets.QVBoxLayout()
        panelLayout.setContentsMargins(0, 0, 0, 0)
        panelLayout.addWidget(self._scrollArea)

        self._modeControlsPanel = gui.SlideOutPanel(parent=self._mapWidget)
        self._modeControlsPanel.setLayout(panelLayout)
        self._modeControlsPanel.setOpen(True)

        self._syncControls()

    def firstShowEvent(self, e: QtGui.QShowEvent) -> None:
        super().firstShowEvent(e)

    def loadSettings(self) -> None:
        super().loadSettings()

        self._settings.beginGroup(self._configSection)

        storedValue = gui.safeLoadSetting(
            settings=self._settings,
            key='MapWidgetState',
            type=QtCore.QByteArray)
        if storedValue:
            self._mapWidget.restoreState(storedValue)

        self._settings.endGroup()

    def saveSettings(self) -> None:
        self._settings.beginGroup(self._configSection)
        self._settings.setValue('MapWidgetState', self._mapWidget.saveState())
        self._settings.endGroup()

        super().saveSettings()

    def _createActions(self) -> None:
        action = QtWidgets.QAction('Undo', self)
        action.triggered.connect(self._undo)
        action.setShortcut(QtGui.QKeySequence.StandardKey.Undo)
        self._actions[CustomUniverseWindow.Actions.Undo] = action
        self.addAction(action)

        action = QtWidgets.QAction('Redo', self)
        action.triggered.connect(self._redo)
        action.setShortcut(QtGui.QKeySequence.StandardKey.Redo)
        self._actions[CustomUniverseWindow.Actions.Redo] = action
        self.addAction(action)

        self._syncActions()

    def _syncActions(self) -> None:
        self._actions[CustomUniverseWindow.Actions.Undo].setEnabled(azathoth.UniverseEditor.instance().canUndo())
        self._actions[CustomUniverseWindow.Actions.Redo].setEnabled(azathoth.UniverseEditor.instance().canRedo())

    def _syncControls(self) -> None:
        modeWidget = self._modeToWidgetMap.get(self._mode)
        if modeWidget is not None:
            self._modeControlsStack.setCurrentWidget(modeWidget)
            self._modeControlsPanel.setOpen(True)
        else:
            self._modeControlsPanel.setOpen(False)

    def _appConfigChanged(
            self,
            option: app.ConfigOption,
            oldValue: typing.Any,
            newValue: typing.Any
            ) -> None:
        if option is app.ConfigOption.Universe:
            universe = astronomer.WorldManager.instance().universe()
            self._mapWidget.setUniverse(universe=universe)
            self._worldModeWidget.setUniverse(universe=universe)
        elif option is app.ConfigOption.Rules:
            self._mapWidget.setRules(rules=newValue)
        elif option is app.ConfigOption.MapStyle:
            self._mapWidget.setMapStyle(style=newValue)
        elif option is app.ConfigOption.MapOptions:
            self._mapWidget.setMapOptions(options=newValue)
        elif option is app.ConfigOption.MapRendering:
            self._mapWidget.setRendering(rendering=newValue)
        elif option is app.ConfigOption.MapAnimations:
            self._mapWidget.setAnimated(animated=newValue)
        elif option is app.ConfigOption.WorldTagging:
            self._mapWidget.setWorldTagging(tagging=newValue)
        elif option is app.ConfigOption.TaggingColours:
            self._mapWidget.setTaggingColours(colours=newValue)

    def _mapSelectionChanged(
            self,
            ) -> None:
        universe = astronomer.WorldManager.instance().universe()

        if self._mode is CustomUniverseWindow.Mode.World:
            selection = self._mapWidget.selectedHexes()
            hex = selection[0] if selection else None
            world = universe.worldByPosition(hex) if hex is not None else None
            self._worldModeWidget.setWorld(world)

        self._syncControls()
        self._syncActions()

    def _mapStyleChanged(
            self,
            style: cartographer.MapStyle
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapStyle,
            value=style)

    def _mapOptionsChanged(
            self,
            options: typing.Iterable[app.MapOption]
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapOptions,
            value=options)

    def _mapRenderingChanged(
            self,
            renderingType: app.MapRendering,
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapRendering,
            value=renderingType)

    def _mapAnimationChanged(
            self,
            animations: bool
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapAnimations,
            value=animations)

    def _mapShowContextMenu(
            self,
            pos: QtCore.QPoint
            ) -> None:
        sectorPos = self._mapWidget.sectorAt(pos=pos)
        universe = azathoth.UniverseEditor.instance().universe()

        sector = universe.sectorByPosition(position=sectorPos)
        if not sector:
            return

        actions: typing.List[QtWidgets.QAction] = []

        """
        action = QtWidgets.QAction('Export Sector....', self)
        action.triggered.connect(lambda: self._exportSector(sectorPos))
        actions.append(action)
        """

        menu = QtWidgets.QMenu()
        menu.addActions(actions)
        menu.exec(QtGui.QCursor.pos())

    def _undo(self) -> None:
        if not azathoth.UniverseEditor.instance().canUndo():
            return

        try:
            azathoth.UniverseEditor.instance().undo()
            self._syncActions()
        except Exception as ex:
            message = 'An error occurred while performing undo.'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    def _redo(self) -> None:
        if not azathoth.UniverseEditor.instance().canRedo():
            return

        try:
            azathoth.UniverseEditor.instance().redo()
            self._syncActions()
        except Exception as ex:
            message = 'An error occurred while performing redo.'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return