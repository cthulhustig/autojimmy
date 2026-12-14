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
