import app
import astronomer
import azathoth
import cartographer
import enum
import gui
import logging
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

class CustomUniverseWindow(gui.MainWindowEx):
    class Mode(enum.IntEnum):
        World = 0
    DefaultMode = Mode.World

    class Actions(enum.StrEnum):
        Undo = 'undo'
        Redo = 'redo'
        Save = 'save'

    _IconSize = 24

    def __init__(self) -> None:
        super().__init__(
            title='Custom Universe',
            configSection='CustomUniverseWindow')

        self._mode = None

        self._createMainToolbar()
        self._createModeToolbar()
        self._createMapWidget()

        self._actions: typing.Dict[CustomUniverseWindow.Actions, QtWidgets.QAction] = {}
        self._createActions()

        self._modeToWidgetMap: typing.Dict[CustomUniverseWindow.Mode, gui.ModeWidget] = {}
        self._createModePane()

        self._setMode(CustomUniverseWindow.DefaultMode)

        self._syncActions()

        self.resize(640, 480)

        app.Config.instance().configChanged.connect(self._handleAppConfigChanged)

    def __del__(self) -> None:
        app.Config.instance().configChanged.disconnect(self._handleAppConfigChanged)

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

    def _createMainToolbar(self) -> None:
        self._mainToolbar = CustomUniverseWindow._createToolbar('MainToolbar')
        self.addToolBar(self._mainToolbar)

    def _createModeToolbar(self) -> None:
        self._modeToolbar = CustomUniverseWindow._createToolbar('ModeToolbar')
        self._modeToolbar.setVisible(False)
        self.addToolBar(self._modeToolbar)

    def _createMapWidget(self) -> None:
        universe = astronomer.WorldManager.instance().universe()
        rules = app.Config.instance().value(option=app.ConfigOption.Rules)
        mapStyle = app.Config.instance().value(option=app.ConfigOption.MapStyle)
        mapOptions = app.Config.instance().value(option=app.ConfigOption.MapOptions)
        mapRendering = app.Config.instance().value(option=app.ConfigOption.MapRendering)
        mapAnimations = app.Config.instance().value(option=app.ConfigOption.MapAnimations)
        worldTagging = app.Config.instance().value(option=app.ConfigOption.WorldTagging)
        taggingColours = app.Config.instance().value(option=app.ConfigOption.TaggingColours)

        self._mapWidget = gui.MapWidgetEx(
            universe=universe,
            rules=rules,
            style=mapStyle,
            options=mapOptions,
            rendering=mapRendering,
            animated=mapAnimations,
            worldTagging=worldTagging,
            taggingColours=taggingColours)
        self._mapWidget.mapStyleChanged.connect(self._handleMapStyleChanged)
        self._mapWidget.mapOptionsChanged.connect(self._handleMapOptionsChanged)
        self._mapWidget.mapRenderingChanged.connect(self._handleMapRenderingChanged)
        self._mapWidget.mapAnimationChanged.connect(self._handleMapAnimationChanged)
        self._mapWidget.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self._mapWidget.customContextMenuRequested.connect(self._handleMapShowContextMenu)

        self.setCentralWidget(self._mapWidget)

    def _createModePane(self) -> None:
        universe = astronomer.WorldManager.instance().universe()

        self._worldModeWidget = gui.WorldModeWidget(universe=universe, mapWidget=self._mapWidget)
        self._worldModeWidget.commandExecuted.connect(self._handleCommandExecuted)
        self._modeToWidgetMap[CustomUniverseWindow.Mode.World] = self._worldModeWidget

        self._modeControlsStack = QtWidgets.QStackedWidget()
        # Keep the stack at the natural minimum height for the mode widgets. This helps
        # prevent jitter when widgets on the mode widget are expanded/collapsed
        self._modeControlsStack.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Minimum)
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

    def _createActions(self) -> None:
        action = QtWidgets.QAction(gui.loadIcon(gui.Icon.FileSave), 'Save', self)
        action.triggered.connect(self._save)
        action.setShortcut(QtGui.QKeySequence.StandardKey.Save)
        self._actions[CustomUniverseWindow.Actions.Save] = action
        self.addAction(action)
        self._mainToolbar.addAction(action)

        action = QtWidgets.QAction(gui.loadIcon(gui.Icon.Undo), 'Undo', self)
        action.triggered.connect(self._undo)
        action.setShortcut(QtGui.QKeySequence.StandardKey.Undo)
        self._actions[CustomUniverseWindow.Actions.Undo] = action
        self.addAction(action)
        self._mainToolbar.addAction(action)

        action = QtWidgets.QAction(gui.loadIcon(gui.Icon.Redo), 'Redo', self)
        action.triggered.connect(self._redo)
        action.setShortcut(QtGui.QKeySequence.StandardKey.Redo)
        self._actions[CustomUniverseWindow.Actions.Redo] = action
        self.addAction(action)
        self._mainToolbar.addAction(action)

    def _syncActions(self) -> None:
        self._actions[CustomUniverseWindow.Actions.Save].setEnabled(azathoth.UniverseEditor.instance().isModified())
        self._actions[CustomUniverseWindow.Actions.Undo].setEnabled(azathoth.UniverseEditor.instance().canUndo())
        self._actions[CustomUniverseWindow.Actions.Redo].setEnabled(azathoth.UniverseEditor.instance().canRedo())

    def _setMode(self, mode: Mode) -> None:
        if mode is self._mode:
            return

        oldModeWidget = self._modeToWidgetMap.get(self._mode)
        if oldModeWidget is not None:
            oldModeWidget.deactivateMode()

        self._mode = mode

        self._modeToolbar.clear()

        newModeWidget = self._modeToWidgetMap.get(self._mode)
        if newModeWidget is None:
            self._modeControlsStack.setCurrentWidget(None)
            self._modeControlsPanel.setOpen(False)
            self._modeToolbar.setVisible(False)
            return

        self._modeControlsStack.setCurrentWidget(newModeWidget)
        self._modeControlsPanel.setOpen(True)

        hasAction = False
        for action in newModeWidget.actions():
            self._modeToolbar.addAction(action)
            hasAction = True
        self._modeToolbar.setVisible(hasAction)

        newModeWidget.activateMode()

    def _handleAppConfigChanged(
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

    def _handleMapStyleChanged(
            self,
            style: cartographer.MapStyle
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapStyle,
            value=style)

    def _handleMapOptionsChanged(
            self,
            options: typing.Iterable[app.MapOption]
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapOptions,
            value=options)

    def _handleMapRenderingChanged(
            self,
            renderingType: app.MapRendering,
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapRendering,
            value=renderingType)

    def _handleMapAnimationChanged(
            self,
            animations: bool
            ) -> None:
        app.Config.instance().setValue(
            option=app.ConfigOption.MapAnimations,
            value=animations)

    def _handleMapShowContextMenu(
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

    def _handleCommandExecuted(self) -> None:
        self._syncActions()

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

    def _save(self) -> None:
        try:
            if not azathoth.UniverseEditor.instance().isModified():
                return
            azathoth.UniverseEditor.instance().save()
            self._syncActions()
        except Exception as ex:
            message = 'An error occurred while saving.'
            logging.critical(message, exc_info=ex)
            gui.MessageBoxEx.critical(
                parent=self,
                text=message,
                exception=ex)
            return

    @staticmethod
    def _createToolbar(objectName: str) -> QtWidgets.QToolBar:
        iconSize = int(CustomUniverseWindow._IconSize * gui.interfaceScale())
        toolbar = QtWidgets.QToolBar()
        toolbar.setObjectName(objectName)
        toolbar.setIconSize(QtCore.QSize(iconSize, iconSize))
        toolbar.setOrientation(QtCore.Qt.Orientation.Horizontal)
        toolbar.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Minimum,
            QtWidgets.QSizePolicy.Policy.Minimum)
        toolbar.setMovable(True)
        toolbar.setFloatable(False)
        return toolbar