import astronomer
import azathoth
import common
import typing

class DeleteWorldCommand(azathoth.EditCommandInterface):
    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            world: astronomer.World
            ) -> None:
        super().__init__()

        common.validateObject(name='universe', value=universe, objectType=azathoth.EditableUniverse, allowNone=False)
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)

        if universe.entityById(world.entityId()) != world:
            raise ValueError(f'World {world.entityId()!r} is not in the universe')

        self._universe = universe
        self._world = world

        self._added = []
        self._deleted = [self._world]

        self._syncWorldRelationships()

    def added(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._added)

    def deleted(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._deleted)

    def _syncWorldRelationships(self) -> None:
        updatedWorlds = azathoth.syncWorldRelationships(
            universe=self._universe,
            oldWorld=self._world)

        self._added.extend(updatedWorlds)

        for syncedWorld in updatedWorlds:
            oldWorld = self._universe.entityById(syncedWorld.entityId())
            if oldWorld:
                self._deleted.append(oldWorld)