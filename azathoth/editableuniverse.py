import astronomer
import azathoth
import common
import typing

class EditableUniverse(astronomer.Universe):
    def __init__(
            self,
            universeId: str,
            milieu: astronomer.Milieu,
            allegiances: typing.Collection[astronomer.Allegiance],
            sophonts: typing.Collection[astronomer.Sophont],
            sectors: typing.Collection[astronomer.Sector],
            worlds: typing.Collection[astronomer.World],
            routes: typing.Collection[astronomer.Route],
            borders: typing.Collection[astronomer.Border],
            regions: typing.Collection[astronomer.Region],
            labels: typing.Collection[astronomer.MapLabel],
            vectors: typing.Collection[astronomer.MapVector]
            ) -> None:
        super().__init__(
            universeId=universeId,
            milieu=milieu,
            allegiances=allegiances,
            sophonts=sophonts,
            sectors=sectors,
            worlds=worlds,
            routes=routes,
            borders=borders,
            regions=regions,
            labels=labels,
            vectors=vectors)

    def addWorld(
            self,
            world: astronomer.World
            ) -> None:
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)
        self._addWorld(world)

    def removeWorld(
            self,
            world: astronomer.World
            ) -> None:
        common.validateObject(name='world', value=world, objectType=astronomer.World, allowNone=False)
        self._removeWorld(world)
