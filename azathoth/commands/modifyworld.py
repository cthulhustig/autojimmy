import astronomer
import azathoth
import common
import typing

# TODO: If the world being created has owner/colony entries, this code should
# check that the world being referenced has the opposite entry and, if it doesn't
# include modifying that world as part of this command. If the world being referenced
# doesn't exist then the constructor should throw an error to indicate to the caller
# the data is invalid.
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
        self._originalWorld = self._universe.entityById(world.entityId())
        if self._originalWorld is None:
            raise ValueError(f'Unknown world {world.entityId()!r}')

    def applyEvent(self) -> azathoth.ChangeEvent:
        return azathoth.ChangeEvent(added=[self._modifiedWorld], deleted=[self._originalWorld])

    def applyChanges(self) -> None:
        self._universe.removeWorld(self._originalWorld)
        self._universe.addWorld(self._modifiedWorld)

    def revertEvent(self) -> azathoth.ChangeEvent:
        return azathoth.ChangeEvent(added=[self._originalWorld], deleted=[self._modifiedWorld])

    def revertChanges(self) -> None:
        self._universe.removeWorld(self._modifiedWorld)
        self._universe.addWorld(self._originalWorld)
