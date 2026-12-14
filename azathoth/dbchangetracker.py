import astronomer
import azathoth
import database
import multiverse
import typing

ASTRO_T = typing.TypeVar('ASTRO_T', bound=astronomer.Entity)
DB_T = typing.TypeVar('DB_T', bound=multiverse.DbObject)

class _ObjectChangeTracker(typing.Generic[ASTRO_T, DB_T]):
    def __init__(
            self,
            astroToDbFn: typing.Callable[[ASTRO_T], DB_T],
            writeDbFn: typing.Callable[[
                    multiverse.UniverseDb,
                    database.Transaction,
                    typing.Sequence[DB_T], # Added objects
                    typing.Sequence[str]], # Deleted object ids
                typing.NoReturn]
            ) -> None:
        super().__init__()

        self._astroToDbFn = astroToDbFn
        self._writeDbFn = writeDbFn

        self._writeObjects = dict[str, DB_T]()
        self._deleteIds = set[str]()

    def applyAdd(self, astroObj: ASTRO_T) -> None:
        dbObj = self._astroToDbFn(astroObj)
        self._writeObjects[dbObj.id()] = dbObj
        self._deleteIds.discard(dbObj.id())

    def applyDelete(self, astroObj: ASTRO_T) -> None:
        self._deleteIds.add(astroObj.entityId())
        self._writeObjects.pop(astroObj.entityId(), None)

    def added(self) -> typing.Collection[DB_T]:
        return self._writeObjects.values()

    def deleted(self) -> typing.Collection[str]:
        return self._deleteIds

    def isModified(self) -> bool:
        return self._writeObjects or self._deleteIds

    def flushChanges(
            self,
            universeDb: multiverse.UniverseDb,
            transaction: database.Transaction
            ) -> None:
        if not self.isModified():
            return
        self._writeDbFn(
            universeDb,
            transaction,
            tuple(self._writeObjects.values()),
            tuple(self._deleteIds))
        self.clear()

    def clear(self) -> None:
        self._writeObjects.clear()
        self._deleteIds.clear()

class DbChangeTracker(object):
    def __init__(self):
        self._trackers: typing.Dict[typing.Type[astronomer.Entity], _ObjectChangeTracker] = {
            astronomer.Allegiance: _ObjectChangeTracker[astronomer.Allegiance, multiverse.DbAllegiance](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.Sophont: _ObjectChangeTracker[astronomer.Sophont, multiverse.DbSophont](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.Sector: _ObjectChangeTracker[astronomer.Sector, multiverse.DbSector](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.World: _ObjectChangeTracker[astronomer.World, multiverse.DbSystem](
                astroToDbFn=astronomer.convertAstronomerWorldToDbSystem,
                writeDbFn=lambda db, transaction, added, deleted: db.updateSystems(transaction=transaction, writeSystems=added, deleteIds=deleted)),
            astronomer.Route: _ObjectChangeTracker[astronomer.Route, multiverse.DbRoute](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.Border: _ObjectChangeTracker[astronomer.Border, multiverse.DbBorder](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.Border: _ObjectChangeTracker[astronomer.Border, multiverse.DbBorder](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.Region: _ObjectChangeTracker[astronomer.Region, multiverse.DbRegion](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.MapLabel: _ObjectChangeTracker[astronomer.MapLabel, multiverse.DbMapLabel](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None), #TODO: Add me
            astronomer.MapVector: _ObjectChangeTracker[astronomer.MapVector, multiverse.DbMapVector](
                astroToDbFn=None, #TODO: Add me
                writeDbFn=None)} #TODO: Add me

    def applyChange(self, changes: azathoth.ChangeEvent) -> None:
        for deleted in changes.deleted():
            tracker = self._trackers.get(type(deleted))
            if tracker is None:
                # TODO Log something
                continue

            tracker.applyDelete(astroObj=deleted)

        for added in changes.added():
            tracker = self._trackers.get(type(added))
            if tracker is None:
                # TODO Log something
                continue

            tracker.applyAdd(astroObj=added)

    def isModified(self) -> None:
        for tracker in self._trackers.values():
            if tracker.isModified():
                return True
        return False

    def flushChanges(self, universeDb: multiverse.UniverseDb) -> None:
        with universeDb.createTransaction() as transaction:
            for tracker in self._trackers.values():
                tracker.flushChanges(
                    universeDb=universeDb,
                    transaction=transaction)

    def clear(self) -> None:
        for tracker in self._trackers.values():
            tracker.clear()
