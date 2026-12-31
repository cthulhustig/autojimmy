import astronomer
import azathoth
import common
import typing

class ModifyWorldCommand(azathoth.EditCommandInterface):
    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            world: astronomer.World
            ) -> None:
        super().__init__()

        common.validateObject(name='universe', value=universe, objectType=azathoth.EditableUniverse, allowNone=False)
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)

        self._universe = universe
        self._modifiedWorld = world
        self._originalWorld: astronomer.World = self._universe.entityById(world.entityId())
        if self._originalWorld is None:
            raise ValueError(f'Unknown world {world.entityId()!r}')
        elif not isinstance(self._originalWorld, astronomer.World):
            raise ValueError(f'Entity {world.entityId()!r} is no a world')

        self._added = [self._modifiedWorld]
        self._deleted = [self._originalWorld]

        self._syncWorldRelationships()

    def added(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._added)

    def deleted(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._deleted)

    def _syncWorldRelationships(self) -> None:
        updatedWorlds = azathoth.syncWorldRelationships(
            universe=self._universe,
            oldWorld=self._originalWorld,
            newWorld=self._modifiedWorld)

        self._added.extend(updatedWorlds)

        for syncedWorld in updatedWorlds:
            oldWorld = self._universe.entityById(syncedWorld.entityId())
            if oldWorld:
                self._deleted.append(oldWorld)