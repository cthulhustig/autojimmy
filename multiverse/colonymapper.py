import logging
import multiverse
import survey
import typing

class ColonyMapper(object):
    def __init__(
            self,
            rawSectors: typing.Sequence[typing.Tuple[survey.RawMetadata, typing.Sequence[survey.RawWorld]]]
            ):
        self._ownerHexToColonyHexes: typing.Dict[typing.Tuple[int, int], typing.Set[typing.Tuple[typing.Tuple[int, int]]]] = {}

        self._populate(rawSectors)

    def lookupColonies(
            self,
            rawMetadata: survey.RawMetadata,
            rawWorld: survey.RawWorld
            ) -> typing.Optional[typing.Collection[typing.Tuple[int, int]]]:
        worldHex = multiverse.relativeSpaceToAbsoluteSpace(
            (rawMetadata.x(), rawMetadata.y(), rawWorld.x(), rawWorld.y()))
        return self._ownerHexToColonyHexes.get(worldHex)

    def _populate(
            self,
            rawSectors: typing.Sequence[typing.Tuple[survey.RawMetadata, typing.Sequence[survey.RawWorld]]],
            ) -> None:
        sectorAbbreviationToMetadata: typing.Dict[str, survey.RawMetadata] = {}
        hexToSectorWorld: typing.Mapping[typing.Tuple[int, int], typing.Tuple[survey.RawMetadata, survey.RawWorld]] = {}
        for rawMetadata, rawWorlds in rawSectors:
            abbrev = rawMetadata.abbreviation()
            if abbrev:
                if abbrev not in sectorAbbreviationToMetadata:
                    sectorAbbreviationToMetadata[abbrev] = rawMetadata
                else:
                    # TODO: Better logging
                    print(f'Colony mapper ignoring sector {rawMetadata.canonicalName()!r} with duplicate abbreviation {abbrev!r}')

            for rawWorld in rawWorlds:
                worldHex = multiverse.relativeSpaceToAbsoluteSpace(
                    (rawMetadata.x(), rawMetadata.y(), rawWorld.x(), rawWorld.y()))
                hexToSectorWorld[worldHex] = (rawMetadata, rawWorld)

        for rawMetadata, rawWorlds in rawSectors:
            for rawWorld in rawWorlds:
                rawRemarks = rawWorld.remarks()
                if not rawRemarks:
                    continue

                rawColonies = rawRemarks.colonySystems()
                rawOwners = rawRemarks.owningSystems()
                if not rawColonies and not rawOwners:
                    continue

                worldHex = multiverse.relativeSpaceToAbsoluteSpace(
                    (rawMetadata.x(), rawMetadata.y(), rawWorld.x(), rawWorld.y()))

                if rawColonies:
                    for rawColony in rawColonies:
                        if rawColony.sector():
                            rawColonyMetadata = sectorAbbreviationToMetadata.get(rawColony.sector())
                            if not rawColonyMetadata:
                                print(f'Colony mapper ignoring colony reference with unknown sector {rawColony.sector()!r} in sector {rawMetadata.canonicalName()!r}')
                                continue
                        else:
                            rawColonyMetadata = rawMetadata

                        colonyHex = multiverse.relativeSpaceToAbsoluteSpace(
                            (rawColonyMetadata.x(), rawColonyMetadata.y(), rawColony.x(), rawColony.y()))
                        if colonyHex not in hexToSectorWorld:
                            # TODO: Better logging
                            print(f'Colony mapper ignoring colony reference for unpopulated hex {colonyHex} in sector {rawMetadata.canonicalName()!r}')
                            continue
                        colonies = self._ownerHexToColonyHexes.get(worldHex)
                        if colonies is None:
                            colonies = set()
                            self._ownerHexToColonyHexes[worldHex] = colonies
                        logging.debug(f'Colony mapper adding mapping from {worldHex} -> {colonyHex} from sector {rawMetadata.canonicalName()!r}')
                        colonies.add(colonyHex)

                if rawOwners:
                    for rawOwner in rawOwners:
                        if rawOwner.sector():
                            rawOwnerMetadata = sectorAbbreviationToMetadata.get(rawOwner.sector())
                            if not rawOwnerMetadata:
                                print(f'Colony mapper ignoring owner reference with unknown sector {rawOwner.sector()!r} in sector {rawMetadata.canonicalName()!r}')
                                continue
                        else:
                            rawOwnerMetadata = rawMetadata

                        ownerHex = multiverse.relativeSpaceToAbsoluteSpace(
                            (rawOwnerMetadata.x(), rawOwnerMetadata.y(), rawOwner.x(), rawOwner.y()))
                        if ownerHex not in hexToSectorWorld:
                            # TODO: Better logging
                            print(f'Colony mapper ignoring owner reference for unpopulated hex {ownerHex} in sector {rawMetadata.canonicalName()!r}')
                            continue
                        colonies = self._ownerHexToColonyHexes.get(ownerHex)
                        if colonies is None:
                            colonies = set()
                            self._ownerHexToColonyHexes[ownerHex] = colonies
                        logging.debug(f'Colony mapper adding mapping from {ownerHex} -> {worldHex} from sector {rawMetadata.canonicalName()!r}')
                        colonies.add(worldHex)
