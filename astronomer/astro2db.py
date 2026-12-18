import astronomer
import logging
import multiverse
import traveller
import typing

#  █████   ███   █████                    ████      █████
# ░░███   ░███  ░░███                    ░░███     ░░███
#  ░███   ░███   ░███   ██████  ████████  ░███   ███████   █████
#  ░███   ░███   ░███  ███░░███░░███░░███ ░███  ███░░███  ███░░
#  ░░███  █████  ███  ░███ ░███ ░███ ░░░  ░███ ░███ ░███ ░░█████
#   ░░░█████░█████░   ░███ ░███ ░███      ░███ ░███ ░███  ░░░░███
#     ░░███ ░░███     ░░██████  █████     █████░░████████ ██████
#      ░░░   ░░░       ░░░░░░  ░░░░░     ░░░░░  ░░░░░░░░ ░░░░░░

def convertAstronomerWorldToDbSystem(
        astroWorld: astronomer.World
        ) -> typing.List[multiverse.DbSystem]:
    logMessageContext = 'when converting astro world {id!r} ({name}) database system'.format(
        id=astroWorld.entityId(),
        name=astroWorld.name() if astroWorld.name() else '<Unnamed System>')

    astroStellar = astroWorld.stellar()
    dbStars = None
    if astroStellar.stars():
        for astroStar in astroStellar.stars():
            try:
                dbStar = multiverse.DbStar(
                    luminosityClass=astroStar.code(astronomer.Star.Element.LuminosityClass),
                    spectralClass=astroStar.code(astronomer.Star.Element.SpectralClass),
                    spectralScale=astroStar.code(astronomer.Star.Element.SpectralScale))
                if dbStars is None:
                    dbStars: typing.List[multiverse.DbStar] = []
                dbStars.append(dbStar)
            except Exception as ex:
                logging.warning('Failed to create star {string!r} {context}'.format(
                        string=astroStar.string(),
                        context=logMessageContext),
                    exc_info=ex)

    astroNobilities = astroWorld.nobilities()
    dbNobilities = None
    if astroNobilities:
        for astroNobility in astroNobilities:
            try:
                dbNobility = multiverse.DbNobility(
                    code=astronomer.nobilityTypeToCode(astroNobility))
                if dbNobilities is None:
                    dbNobilities: typing.List[multiverse.DbNobility] = []
                dbNobilities.append(dbNobility)
            except Exception as ex:
                logging.warning('Failed to create nobility {string!r} {context}'.format(
                        string=astroNobility.name,
                        context=logMessageContext),
                    exc_info=ex)

    astroBases = astroWorld.bases()
    dbBases = None
    if astroBases:
        for astroBase in astroBases:
            try:
                dbBase = multiverse.DbBase(
                    code=astronomer.baseTypeToCode(astroBase))
                if dbBases is None:
                    dbBases: typing.List[multiverse.DbBase] = []
                dbBases.append(dbBase)
            except Exception as ex:
                logging.warning('Failed to create base {string!r} {context}'.format(
                        string=astroBase.name,
                        context=logMessageContext),
                    exc_info=ex)

    astroTradeCodes = astroWorld.tradeCodes()
    dbTradeCodes = None
    if astroTradeCodes:
        for astroTradeCode in astroTradeCodes:
            try:
                dbTradeCode = multiverse.DbTradeCode(
                    code=astronomer.tradeCodeToString(astroTradeCode))
                if dbTradeCodes is None:
                    dbTradeCodes: typing.List[multiverse.DbTradeCode] = []
                dbTradeCodes.append(dbTradeCode)
            except Exception as ex:
                logging.warning('Failed to create trade code {string!r} {context}'.format(
                        string=astroTradeCode,
                        context=logMessageContext),
                    exc_info=ex)

    astroPopulations = astroWorld.sophontPopulations()
    dbPopulations = None
    if astroPopulations:
        for astroPopulation in astroPopulations:
            try:
                astroSophont = astroPopulation.sophont()
                dbPopulation = multiverse.DbSophontPopulation(
                    sophontId=astroSophont.entityId(),
                    percentage=astroPopulation.percentage(),
                    isHomeWorld=astroPopulation.isHomeWorld(),
                    isDieBack=astroPopulation.isDieBack())
                if dbPopulations is None:
                    dbPopulations: typing.List[multiverse.DbSophontPopulation] = []
                dbPopulations.append(dbPopulation)
            except Exception as ex:
                logging.warning('Failed to create sophont population {string!r} {context}'.format(
                        string=astroPopulation.name(),
                        context=logMessageContext),
                    exc_info=ex)

    astroRulingAllegiances = astroWorld.rulingAllegiances()
    dbRulingAllegiances = None
    if astroRulingAllegiances:
        for astroRulingAllegiance in astroRulingAllegiances:
            try:
                dbRulingAllegiance = multiverse.DbRulingAllegiance(
                    allegianceId=astroRulingAllegiance.entityId())
                if dbRulingAllegiances is None:
                    dbRulingAllegiances: typing.List[multiverse.DbRulingAllegiance] = []
                dbRulingAllegiances.append(dbRulingAllegiance)
            except Exception as ex:
                logging.warning('Failed to create ruling allegiance {string!r} {context}'.format(
                        string=astroRulingAllegiance.name(),
                        context=logMessageContext),
                    exc_info=ex)

    astroOwningSystems = astroWorld.ownerWorldReferences()
    dbOwningSystems = None
    if astroOwningSystems:
        for astroOwningSystem in astroOwningSystems:
            try:
                dbOwningSystem = multiverse.DbOwningSystem(
                    hexX=astroOwningSystem.hexX(),
                    hexY=astroOwningSystem.hexY(),
                    sectorAbbreviation=astroOwningSystem.sectorAbbreviation())
                if dbOwningSystems is None:
                    dbOwningSystems: typing.List[multiverse.DbOwningSystem] = []
                dbOwningSystems.append(dbOwningSystem)
            except Exception as ex:
                logging.warning('Failed to create owning system {string!r} {context}'.format(
                        string=astroOwningSystem.string(),
                        context=logMessageContext),
                    exc_info=ex)

    astroColonySystems = astroWorld.colonyWorldReferences()
    dbColonySystems = None
    if astroColonySystems:
        for astroColonySystem in astroColonySystems:
            try:
                dbColonySystem = multiverse.DbColonySystem(
                    hexX=astroColonySystem.hexX(),
                    hexY=astroColonySystem.hexY(),
                    sectorAbbreviation=astroColonySystem.sectorAbbreviation())
                if dbColonySystems is None:
                    dbColonySystems: typing.List[multiverse.DbColonySystem] = []
                dbColonySystems.append(dbColonySystem)
            except Exception as ex:
                logging.warning('Failed to create colony system {string!r} {context}'.format(
                        string=astroColonySystem.string(),
                        context=logMessageContext),
                    exc_info=ex)

    astroResearchStations = astroWorld.researchStations()
    dbResearchStations = None
    if astroResearchStations:
        for astroResearchStation in astroResearchStations:
            try:
                dbResearchStation = multiverse.DbResearchStation(
                    code=astronomer.researchStationToCode(astroResearchStation))
                if dbResearchStations is None:
                    dbResearchStations: typing.List[multiverse.DbResearchStation] = []
                dbResearchStations.append(dbResearchStation)
            except Exception as ex:
                logging.warning('Failed to create research station {string!r} {context}'.format(
                        string=astroResearchStation,
                        context=logMessageContext),
                    exc_info=ex)

    astroRemarks = astroWorld.customRemarks()
    dbRemarks = None
    if astroRemarks:
        for astroRemark in astroRemarks:
            try:
                dbRemark = multiverse.DbCustomRemark(remark=astroRemark)
                if dbRemarks is None:
                    dbRemarks: typing.List[multiverse.DbCustomRemark] = []
                dbRemarks.append(dbRemark)
            except Exception as ex:
                logging.warning('Failed to crete remark {string!r} {context}'.format(
                        string=astroRemark,
                        context=logMessageContext),
                    exc_info=ex)

    astroUWP = astroWorld.uwp()
    astroEconomics = astroWorld.economics()
    astroCulture = astroWorld.culture()
    astroPBG = astroWorld.pbg()

    hasWorld = not astroUWP.isUnknown() or \
        not astroEconomics.isUnknown() or \
        not astroCulture.isUnknown() or \
        astroPBG.hasElement(astronomer.PBG.Element.PopulationMultiplier) or \
        dbNobilities or dbBases or dbTradeCodes or dbPopulations or \
        dbRulingAllegiances or dbOwningSystems or dbColonySystems or \
        dbResearchStations or dbRemarks

    dbWorld = None
    if hasWorld:
        dbWorld = multiverse.DbWorld(
            # NOTE: Currently a new id is allocated for the DbWorld each time it's
            # converted.
            orbitIndex=astroWorld.orbit(),
            isMainWorld=True,
            starport=astroUWP.code(astronomer.UWP.Element.StarPort, None),
            worldSize=astroUWP.code(astronomer.UWP.Element.WorldSize, None),
            atmosphere=astroUWP.code(astronomer.UWP.Element.Atmosphere, None),
            hydrographics=astroUWP.code(astronomer.UWP.Element.Hydrographics, None),
            population=astroUWP.code(astronomer.UWP.Element.Population, None),
            government=astroUWP.code(astronomer.UWP.Element.Government, None),
            lawLevel=astroUWP.code(astronomer.UWP.Element.LawLevel, None),
            techLevel=astroUWP.code(astronomer.UWP.Element.TechLevel, None),
            resources=astroEconomics.code(astronomer.Economics.Element.Resources, None),
            labour=astroEconomics.code(astronomer.Economics.Element.Labour, None),
            infrastructure=astroEconomics.code(astronomer.Economics.Element.Infrastructure, None),
            efficiency=astroEconomics.code(astronomer.Economics.Element.Efficiency, None),
            heterogeneity=astroCulture.code(astronomer.Culture.Element.Heterogeneity, None),
            acceptance=astroCulture.code(astronomer.Culture.Element.Acceptance, None),
            strangeness=astroCulture.code(astronomer.Culture.Element.Strangeness, None),
            symbols=astroCulture.code(astronomer.Culture.Element.Symbols, None),
            populationMultiplier=astroPBG.code(astronomer.PBG.Element.PopulationMultiplier, None),
            nobilities=dbNobilities,
            bases=dbBases,
            tradeCodes=dbTradeCodes,
            sophontPopulations=dbPopulations,
            rulingAllegiances=dbRulingAllegiances,
            owningSystems=dbOwningSystems,
            colonySystems=dbColonySystems,
            researchStations=dbResearchStations,
            customRemarks=dbRemarks,
            notes=None) # TODO: Support notes

    astroAllegiance = astroWorld.allegiance()
    return multiverse.DbSystem(
        id=astroWorld.entityId(),
        hexX=astroWorld.hex().absoluteX(),
        hexY=astroWorld.hex().absoluteY(),
        name=astroWorld.name(),
        planetoidBeltCount=astroWorld.numberOfPlanetoidBelts(),
        gasGiantCount=astroWorld.numberOfGasGiants(),
        worldCount=astroWorld.numberOfSystemWorlds(),
        zone=astronomer.zoneTypeToCode(astroWorld.zone()),
        allegianceId=astroAllegiance.entityId() if astroAllegiance is not None else None,
        stars=dbStars,
        bodies=[dbWorld] if dbWorld is not None else None,
        notes=None) # TODO: Implement notes

def convertAstronomerWorldsToDbSystems(
        astroWorlds: typing.Collection[astronomer.World]
        ) -> typing.List[multiverse.DbSystem]:
    dbSystems: typing.List[multiverse.DbSystem] = []
    for astroWorld in astroWorlds:
        try:
            dbSystems.append(astroWorld)
        except Exception as ex:
            logging.warning('Failed to convert astro world {string!r} to database system'.format(
                    string=astroWorld.entityId()),
                exc_info=ex)

    return dbSystems