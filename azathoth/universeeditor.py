import astronomer
import azathoth
import common
import logging
import multiverse
import threading
import typing

class UniverseEditor(object):
    _UndoStackSize = 100 # TODO: Not sure what size this should be

    _instance = None # Singleton instance
    _lock = threading.Lock()
    _preUpdateObservers = common.ObserverSet[azathoth.EditableUniverse, azathoth.ChangeEvent]()
    _postUpdateObservers = common.ObserverSet[azathoth.EditableUniverse, azathoth.ChangeEvent]()
    _entityFactory = azathoth.EditableEntityFactory()
    _universe: azathoth.EditableUniverse = None
    _undoStack = azathoth.UndoRedoStack(maxDepth=_UndoStackSize)
    _dbChangeTracker = azathoth.DbChangeTracker()

    def __init__(self) -> None:
        raise RuntimeError('Call instance() instead')

    @classmethod
    def instance(cls):
        if not cls._instance:
            with cls._lock:
                # Recheck instance as another thread could have created it between the
                # first check adn the lock
                if not cls._instance:
                    cls._instance = cls.__new__(cls)
        return cls._instance

    def universe(self) -> azathoth.EditableUniverse:
        return self._universe

    def load(
            self,
            universeId: str,
            progress: typing.Optional[common.ProgressTracker] = None
            ) -> None:
        if self._universe and self._universe.id() == universeId:
            return # Nothing to do

        self._universe = astronomer.loadUniverseFromDatabase(
            universeId=universeId,
            entityFactory=self._entityFactory,
            progress=progress)
        self._universeDb = multiverse.UniverseManager.instance().universeDbById(
            id=self._universe.id())

        # Clear undo stack and change tracker of content from the previous universe
        self._undoStack.clear()
        self._dbChangeTracker.clear()

        astronomer.WorldManager.instance().setUniverse(universe=self._universe)

    def save(self) -> None:
        if self._universe is None:
            raise RuntimeError('No universe loaded')

        if not self._dbChangeTracker.isModified():
            return

        self._dbChangeTracker.flushChanges(self._universeDb)

    def isModified(self) -> bool:
        return self._dbChangeTracker.isModified()

    def entityFactory(self) -> azathoth.EditableEntityFactory:
        return self._entityFactory

    def addPreUpdateObserver(self, handler: typing.Callable[[azathoth.EditableUniverse, azathoth.ChangeEvent], None]) -> None:
        self._preUpdateObservers.register(handler)

    def addPostUpdateObserver(self, handler: typing.Callable[[azathoth.EditableUniverse, azathoth.ChangeEvent], None]) -> None:
        self._postUpdateObservers.register(handler)

    def removeObserver(self, handler: typing.Callable[[azathoth.EditableUniverse, azathoth.ChangeEvent], None]) -> None:
        self._preUpdateObservers.unregister(handler)
        self._postUpdateObservers.unregister(handler)

    def executeCommand(self, command: azathoth.EditCommandInterface) -> None:
        self._applyCommand(command=command)
        self._undoStack.push(command=command)

    def canUndo(self) -> bool:
        return self._undoStack.canUndo()

    def undo(self) -> None:
        command = self._undoStack.undo()
        self._revertCommand(command=command)

    def canRedo(self) -> bool:
        return self._undoStack.canRedo()

    def redo(self) -> None:
        command = self._undoStack.redo()
        self._applyCommand(command=command)

    def _applyCommand(self, command: azathoth.EditCommandInterface) -> None:
        added = command.added()
        deleted = command.deleted()

        changeEvent = azathoth.ChangeEvent(added=added, deleted=deleted)

        self._notifyObservers(
            observers=self._preUpdateObservers,
            changeEvent=changeEvent,
            errorMsg='Editor observer threw an exception when handling pre change notification')

        self._universe.applyUpdate(added=added, deleted=deleted)
        self._dbChangeTracker.applyChange(changeEvent)

        self._notifyObservers(
            observers=self._postUpdateObservers,
            changeEvent=changeEvent,
            errorMsg='Editor observer threw an exception when handling post change notification')

    def _revertCommand(self, command: azathoth.EditCommandInterface) -> None:
        # When removing the deleted entities are added and the added entities are deleted
        added = command.deleted()
        deleted = command.added()

        changeEvent = azathoth.ChangeEvent(added=added, deleted=deleted)

        self._notifyObservers(
            observers=self._preUpdateObservers,
            changeEvent=changeEvent,
            errorMsg='Editor observer threw an exception when handling pre revert notification')

        self._universe.applyUpdate(added=added, deleted=deleted)
        self._dbChangeTracker.applyChange(changeEvent)

        self._notifyObservers(
            observers=self._postUpdateObservers,
            changeEvent=changeEvent,
            errorMsg='Editor observer threw an exception when handling post revert notification')

    def _notifyObservers(
            self,
            observers: common.ObserverSet[azathoth.ChangeEvent],
            changeEvent: azathoth.ChangeEvent,
            errorMsg: str
            ) -> None:
        observers.notify(
            self._universe,
            changeEvent,
            exceptionCallback=lambda ex: logging.error(errorMsg, exc_info=ex))