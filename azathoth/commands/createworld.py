import astronomer
import azathoth
import common
import typing

# TODO: If the world being created has owner/colony entries, this code should
# check that the world being referenced has the opposite entry and, if it doesn't
# include modifying that world as part of this command. If the world being referenced
# doesn't exist then the constructor should throw an error to indicate to the caller
# the data is invalid.
class CreateWorldCommand(azathoth.EditCommandInterface):
    def __init__(
            self,
            universe: azathoth.EditableUniverse,
            world: astronomer.World
            ) -> None:
        super().__init__()

        common.validateObject(name='universe', value=universe, objectType=azathoth.EditableUniverse, allowNone=False)
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)

        self._universe = universe
        self._world = world

    def applyEvent(self) -> azathoth.ChangeEvent:
        return azathoth.ChangeEvent(added=[self._world])

    def applyChanges(self) -> None:
        self._universe.addWorld(self._world)

    def revertEvent(self) -> azathoth.ChangeEvent:
        return azathoth.ChangeEvent(deleted=[self._world])

    def revertChanges(self) -> None:
        self._universe.removeWorld(self._world)
