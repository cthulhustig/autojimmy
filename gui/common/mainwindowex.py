import gui
import typing
from PyQt5 import QtWidgets, QtCore, QtGui

class MainWindowEx(QtWidgets.QMainWindow):
    def __init__(
            self,
            title: str,
            configSection: str,
            parent: typing.Optional['QtWidgets.QWidget'] = None,
            flags: QtCore.Qt.WindowType = QtCore.Qt.WindowType(0)
            ) -> None:
        super().__init__(parent=parent, flags=flags)

        self.setWindowTitle(title)
        self._configSection = configSection
        self._settings = gui.globalWindowSettings()
        self._hasBeenShown = False

    def bringToFront(self) -> None:
        self.setWindowState(
            self.windowState() & ~QtCore.Qt.WindowState.WindowMinimized | QtCore.Qt.WindowState.WindowActive)
        self.show()
        self.activateWindow()

    def showEvent(self, e: QtGui.QShowEvent) -> None:
        if not e.spontaneous():
            # Setting up the title bar needs to be done before the window is show to take effect. It
            # needs to be done every time the window is shown as the setting is lost if the window is
            # closed then reshown. Do this before calling first show so we don't get stuck with the
            # wrong title bar if a derived class overrides firstShowEvent and blocks
            gui.configureWindowTitleBar(widget=self)

        if not self._hasBeenShown:
            self.firstShowEvent(e)
            self._hasBeenShown = True

        return super().showEvent(e)

    def firstShowEvent(self, e: QtGui.QShowEvent) -> None:
        self.loadSettings()

    def closeEvent(self, e: QtGui.QCloseEvent):
        self.saveSettings()
        return super().closeEvent(e)

    # Derived classes should override this to load custom settings when the window is shown for the
    # first time
    def loadSettings(self) -> None:
        self._settings.beginGroup(self._configSection)
        isMaximised = gui.safeLoadSetting(
            settings=self._settings,
            key='WindowIsMaximised',
            type=bool,
            default=False)
        storedGeometry = gui.safeLoadSetting(
            settings=self._settings,
            key='WindowGeometry',
            type=QtCore.QRect if isMaximised else QtCore.QByteArray)
        storedState = gui.safeLoadSetting(
            settings=self._settings,
            key='WindowState',
            type=QtCore.QByteArray)

        if storedGeometry is not None:
            if isMaximised:
                self.setGeometry(storedGeometry)
            else:
                self.restoreGeometry(storedGeometry)
        if isMaximised:
            self.showMaximized()

        if storedState is not None:
            self.restoreState(storedState)

        self._settings.endGroup()

    # Derived classes should override this to store custom settings when the window is closed
    def saveSettings(self) -> None:
        self._settings.beginGroup(self._configSection)
        isMaximised = self.isMaximized()
        self._settings.setValue('WindowIsMaximised', isMaximised)
        if isMaximised:
            self._settings.setValue('WindowGeometry', self.normalGeometry())
        else:
            self._settings.setValue('WindowGeometry', self.saveGeometry())
        self._settings.setValue('WindowState', self.saveState())
        self._settings.endGroup()
