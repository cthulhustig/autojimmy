import astronomer
import typing

def syncWorldRelationships(
        universe: astronomer.Universe,
        oldWorld: typing.Optional[astronomer.World] = None,
        newWorld: typing.Optional[astronomer.World] = None
        ) -> typing.List[astronomer.World]:
    if oldWorld and newWorld and oldWorld.entityId() != newWorld.entityId():
        raise ValueError('Old and new worlds have different entity ids')

    oldWorldHex = oldWorld.hex() if oldWorld else None
    newWorldHex = newWorld.hex() if newWorld else None

    syncedWorlds: typing.Dict[typing.Tuple[int, int], astronomer.World] = {}

    if oldWorld:
        # Remove old world hex from original owner worlds
        for ownerHex in oldWorld.ownerHexes():
            ownerWorld = syncedWorlds.get(ownerHex)
            if not ownerWorld:
                ownerWorld = universe.worldByPosition(ownerHex)
                if not ownerWorld:
                    raise ValueError(f'No owner world at {ownerHex.absolute()}')

            ownerColonyHexes = ownerWorld.colonyHexes()
            if oldWorldHex in ownerColonyHexes:
                # Remove the old world hex from the owner worlds colonies
                syncedOwnerWorld = _updateWorldRelationships(
                    world=ownerWorld,
                    colonyHexes=[h for h in ownerColonyHexes if h != oldWorldHex])
                syncedWorlds[ownerHex] = syncedOwnerWorld

        # Remove old world hex from original colony worlds
        for colonyHex in oldWorld.colonyHexes():
            colonyWorld = syncedWorlds.get(colonyHex)
            if not colonyWorld:
                colonyWorld = universe.worldByPosition(colonyHex)
                if not colonyWorld:
                    raise ValueError(f'No colony world at {colonyHex.absolute()}')

            colonyOwnerHexes = colonyWorld.ownerHexes()
            if oldWorldHex in colonyOwnerHexes:
                # Remove the old world hex from the colony worlds owners
                syncedColonyWorld = _updateWorldRelationships(
                    world=colonyWorld,
                    ownerHexes=[h for h in colonyOwnerHexes if h != oldWorldHex])
                syncedWorlds[colonyHex] = syncedColonyWorld

    if newWorld:
        # Add new world hex to modified owner worlds
        for ownerHex in newWorld.ownerHexes():
            ownerWorld = syncedWorlds.get(ownerHex)
            if not ownerWorld:
                ownerWorld = universe.worldByPosition(ownerHex)
                if not ownerWorld:
                    raise ValueError(f'No owner world at {ownerHex.absolute()}')

            ownerColonyHexes = ownerWorld.colonyHexes()
            if newWorldHex not in ownerColonyHexes:
                # Add the new world hex to the owner world as a colony
                syncedOwnerWorld = _updateWorldRelationships(
                    world=ownerWorld,
                    colonyHexes=list(ownerColonyHexes) + [newWorldHex])
                syncedWorlds[ownerHex] = syncedOwnerWorld

        # Add new world hex to modified colony worlds
        for colonyHex in newWorld.colonyHexes():
            colonyWorld = syncedWorlds.get(colonyHex)
            if not colonyWorld:
                colonyWorld = universe.worldByPosition(colonyHex)
                if not colonyWorld:
                    raise ValueError(f'No colony world at {colonyHex.absolute()}')

            colonyOwnerHexes = colonyWorld.ownerHexes()
            if newWorldHex not in colonyOwnerHexes:
                # Add the new world hex to the colony world as an owner
                syncedColonyWorld = _updateWorldRelationships(
                    world=colonyWorld,
                    ownerHexes=list(colonyOwnerHexes) + [newWorldHex])
                syncedWorlds[colonyHex] = syncedColonyWorld

    return list(syncedWorlds.values())

def _updateWorldRelationships(
        world: astronomer.World,
        colonyHexes: typing.Optional[typing.Sequence[astronomer.HexPosition]] = None,
        ownerHexes: typing.Optional[typing.Sequence[astronomer.HexPosition]] = None
        ) -> None:
    return astronomer.World(
        entityId=world.entityId(),
        hex=world.hex(),
        orbit=world.orbit(),
        name=world.name(),
        allegiance=world.allegiance(),
        zone=world.zone(),
        uwp=world.uwp(),
        economics=world.economics(),
        culture=world.culture(),
        nobilities=world.nobilities(),
        bases=world.bases(),
        systemWorlds=world.numberOfSystemWorlds(),
        pbg=world.pbg(),
        stellar=world.stellar(),
        tradeCodes=world.tradeCodes(),
        sophontPopulations=world.sophontPopulations(),
        rulingAllegiances=world.rulingAllegiances(),
        ownerHexes=ownerHexes if ownerHexes is not None else world.ownerHexes(),
        colonyHexes=colonyHexes if colonyHexes is not None else world.colonyHexes(),
        researchStations=world.researchStations(),
        customRemarks=world.customRemarks())