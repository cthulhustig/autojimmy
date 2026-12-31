import astronomer
import azathoth
import common
import typing

class CreateWorldCommand(azathoth.EditCommandInterface):
    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            world: astronomer.World
            ) -> None:
        super().__init__()

        common.validateObject(name='universe', value=universe, objectType=azathoth.EditableUniverse, allowNone=False)
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)

        worldId = world.entityId()
        if universe.entityById(worldId):
            raise ValueError(f'Entity {worldId!r} already exists')

        worldHex = world.hex()
        if universe.worldByPosition(worldHex):
            raise ValueError(f'There is already a world at {worldHex.absolute()}')

        self._universe = universe
        self._world = world

        self._added = [self._world]
        self._deleted = []

        self._syncWorldRelationships()

    def added(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._added)

    def deleted(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._deleted)

    def _syncWorldRelationships(self) -> None:
        updatedWorlds = azathoth.syncWorldRelationships(
            universe=self._universe,
            newWorld=self._world)

        self._added.extend(updatedWorlds)

        for syncedWorld in updatedWorlds:
            oldWorld = self._universe.entityById(syncedWorld.entityId())
            if oldWorld:
                self._deleted.append(oldWorld)
