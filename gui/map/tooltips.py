import app
import astronomer
import cartographer
import base64
import common
import gui
import html
import logging
import logic
import survey
import traveller
import typing

def _formatAllegianceString(allegiance: astronomer.Allegiance) -> str:
    allegianceCode = allegiance.code()
    allegianceName = allegiance.name()
    if allegianceCode == allegianceName:
        return allegianceCode

    return f'{allegianceCode} - {allegianceName}'

def createHexToolTip(
        universe: astronomer.Universe,
        hex: astronomer.HexPosition,
        rules: traveller.Rules,
        width: int = 512, # 0 means no fixed width
        worldTagging: typing.Optional[logic.WorldTagging] = None,
        taggingColours: typing.Optional[app.TaggingColours] = None,
        includeHexImage: bool = False,
        # hexImageStyle & hexImageOptions must be supplied if includeHexImage is True
        hexImageStyle: typing.Optional[cartographer.MapStyle] = None,
        hexImageOptions: typing.Optional[typing.Collection[app.MapOption]] = None,
        includeCredits: bool = True
        ) -> str:
    world = universe.worldByPosition(hex=hex)
    sector = universe.sectorByPosition(position=hex)
    uwp = world.uwp() if world else None

    formatTaggingStyle = lambda level: '' if not level or not taggingColours else f'background-color:{taggingColours.colour(level=level)}'

    toolTip = '<html>'

    toolTip += '<table>'
    toolTip += '<tr>'

    #
    # Image
    #
    if includeHexImage:
        try:
            tileBytes = gui.generateThumbnail(
                universe=universe,
                hex=hex,
                width=256,
                height=256,
                linearScale=64,
                style=hexImageStyle,
                options=hexImageOptions)
            if tileBytes:
                tileString = base64.b64encode(tileBytes).decode()
                toolTip += '<td width="256">'
                # https://travellermap.com/doc/api#tile-render-an-arbitrary-rectangle-of-space
                toolTip += f'<p style="vertical-align:middle"><img src=data:image/png;base64,{tileString} width="256" height="256"></p>'
                toolTip += '</td>'
        except Exception as ex:
            logging.error(f'Failed to generate tool tip image for hex {hex}', exc_info=ex)

    widthString = '' if not width else f'width="{width}"'
    toolTip += f'<td style="padding-left:10" {widthString}>'

    #
    # World
    #

    canonicalName = universe.canonicalHexName(hex=hex)
    toolTip += f'<h1>{html.escape(canonicalName)}</h1>'

    subsectorName = None
    if sector:
        subsectorName = sector.subsectorName(code=hex.subsectorCode())
    if not subsectorName:
        subsectorName = hex.subsectorCode()

    sectorHex = universe.formatSectorHex(hex=hex)

    toolTip += '<ul style="list-style-type:none; margin-left:0px; -qt-list-indent:0">'
    toolTip += f'<li>Subsector: {html.escape(subsectorName)}</li>'
    toolTip += f'<li>Sector Hex: {html.escape(sectorHex)}</li>'
    toolTip += f'<li>Sector Position: ({hex.sectorX()}, {hex.sectorY()})</li>'

    if world:
        zone = astronomer.zoneTypeDescription(world.zone())
        if zone:
            tagLevel = worldTagging.calculateZoneTagLevel(world=world) if worldTagging else None
            toolTip += '<li><span style="{style}">Zone: {zone}</span></li>'.format(
                style=formatTaggingStyle(level=tagLevel),
                zone=html.escape(zone))

    refuellingTypes = []
    if world:
        if world.hasStarPortRefuelling(rules=rules):
            refuellingTypes.append('Star Port ({code})'.format(
                code=uwp.code(astronomer.UWP.Element.StarPort)))
        if world.hasGasGiantRefuelling():
            refuellingTypes.append('Gas Giant(s)')
        if world.hasWaterRefuelling():
            refuellingTypes.append('Water')
        if world.isFuelCache():
            refuellingTypes.append('Fuel Cache')
        if world.isAnomaly():
            refuellingTypes.append('Anomaly')

        if not refuellingTypes:
            refuellingTypes.append('None')
    else:
        refuellingTypes.append('None (Dead Space)')
    toolTip += '<li><span style="{style}">Refuelling: {types}</span></li>'.format(
        style=formatTaggingStyle(level=None if refuellingTypes else logic.TagLevel.Danger),
        types=html.escape(common.humanFriendlyListString(refuellingTypes)) if refuellingTypes else 'None')

    if world:
        toolTip += '<li><span>Total Worlds: {count}</span></li>'.format(
            count=world.numberOfSystemWorlds() if world.numberOfSystemWorlds() is not None else 'Unknown')

    if world:
        allegiance = world.allegiance()
        allegianceString = _formatAllegianceString(allegiance=allegiance) if allegiance else 'Unknown'
        tagLevel = worldTagging.calculateAllegianceTagLevel(allegiance=allegiance) if allegiance and worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Allegiance: {html.escape(allegianceString)}</span><li>'

        for rulingAllegiance in world.rulingAllegiances():
            allegianceString = _formatAllegianceString(allegiance=rulingAllegiance)
            tagLevel = worldTagging.calculateAllegianceTagLevel(allegiance=rulingAllegiance) if rulingAllegiance and worldTagging else None
            style = formatTaggingStyle(level=tagLevel)
            toolTip += f'<li><span style="{style}">Military Rule Allegiance: {html.escape(allegianceString)}</span><li>'

        population = world.population()
        toolTip += f'<li><span>Population: {common.formatNumber(population) if population >= 0 else "Unknown"}</span><li>'

        if world.ownerCount() > 0:
            ownerInfo: typing.List[typing.Tuple[str, logic.TagLevel]] = []
            for ownerWorldRef in world.ownerWorldReferences():
                ownerWorlds = universe.worldsByWorldRef(
                    worldRef=ownerWorldRef,
                    sourceSectorPos=hex.sectorPosition())
                if len(ownerWorlds) == 1:
                    ownerWorld = ownerWorlds[0]
                    ownerString = '{world} ({hex})'.format(
                        world=ownerWorld.name() if ownerWorld.name() else gui.UnnamedWorldString,
                        hex=universe.formatSectorHex(hex=ownerWorld.hex()))
                    tagLevel = worldTagging.calculateWorldTagLevel(world=ownerWorld) if worldTagging else None
                    ownerInfo.append((ownerString, tagLevel))
                elif len(ownerWorlds) > 1:
                    # There are multiple sectors with the code specified in the world ref
                    # so which world it is referring to is ambiguous
                    for ownerWorld in ownerWorlds:
                        ownerString = 'Ambiguous: {world} ({hex})'.format(
                            world=ownerWorld.name() if ownerWorld.name() else gui.UnnamedWorldString,
                            hex=universe.formatSectorHex(hex=ownerWorld.hex()))
                        tagLevel = worldTagging.calculateWorldTagLevel(world=ownerWorld) if worldTagging else None
                        ownerInfo.append((ownerString, logic.TagLevel.Danger))
                else:
                    # We don't know about this world so just display the sector hex and tag it as danger
                    ownerString = 'Unknown world at {refString!r}'.format(
                        refString=ownerWorldRef.string())
                    ownerInfo.append((ownerString, logic.TagLevel.Danger))

            if len(ownerInfo) == 1:
                worldText, tagLevel = ownerInfo[0]
                style = formatTaggingStyle(level=tagLevel)
                toolTip += f'<li><span style="{style}">Owner: {html.escape(worldText)}</span><li>'
            else:
                toolTip += '<li>Owners</li>'
                toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

                for worldText, tagLevel in ownerInfo:
                    style = formatTaggingStyle(level=tagLevel)
                    toolTip += f'<li><span style="{style}">{html.escape(worldText)}</span></li>'
                toolTip += '</ul>'

        #
        # UWP
        #
        toolTip += f'<li>UWP: {html.escape(uwp.string())}<li>'
        toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

        tagLevel = worldTagging.calculateStarPortTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Star Port: {uwp.code(astronomer.UWP.Element.StarPort)} - {html.escape(uwp.description(astronomer.UWP.Element.StarPort))}</span></li>'

        tagLevel = worldTagging.calculateWorldSizeTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">World Size: {uwp.code(astronomer.UWP.Element.WorldSize)} - {html.escape(uwp.description(astronomer.UWP.Element.WorldSize))}</span></li>'

        tagLevel = worldTagging.calculateAtmosphereTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Atmosphere: {uwp.code(astronomer.UWP.Element.Atmosphere)} - {html.escape(uwp.description(astronomer.UWP.Element.Atmosphere))}</span></li>'

        tagLevel = worldTagging.calculateHydrographicsTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Hydrographics: {uwp.code(astronomer.UWP.Element.Hydrographics)} - {html.escape(uwp.description(astronomer.UWP.Element.Hydrographics))}</span></li>'

        tagLevel = worldTagging.calculatePopulationTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Population: {uwp.code(astronomer.UWP.Element.Population)} - {html.escape(uwp.description(astronomer.UWP.Element.Population))}</span></li>'

        tagLevel = worldTagging.calculateGovernmentTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Government: {uwp.code(astronomer.UWP.Element.Government)} - {html.escape(uwp.description(astronomer.UWP.Element.Government))}</span></li>'

        tagLevel = worldTagging.calculateLawLevelTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Law Level: {uwp.code(astronomer.UWP.Element.LawLevel)} - {html.escape(uwp.description(astronomer.UWP.Element.LawLevel))}</span></li>'

        tagLevel = worldTagging.calculateTechLevelTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Tech Level: {uwp.code(astronomer.UWP.Element.TechLevel)} ({uwp.numeric(astronomer.UWP.Element.TechLevel, default="?")}) - {html.escape(uwp.description(astronomer.UWP.Element.TechLevel))}</span></li>'

        toolTip += '</ul>'

        #
        # Economics
        #
        economics = world.economics()
        toolTip += f'<li>Economics: {html.escape(economics.string())}</li>'
        toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

        tagLevel = worldTagging.calculateResourcesTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Resources: {economics.code(astronomer.Economics.Element.Resources)} - {html.escape(economics.description(astronomer.Economics.Element.Resources))}</span></li>'

        tagLevel = worldTagging.calculateLabourTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Labour: {economics.code(astronomer.Economics.Element.Labour)} - {html.escape(economics.description(astronomer.Economics.Element.Labour))}</span></li>'

        tagLevel = worldTagging.calculateInfrastructureTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Infrastructure: {economics.code(astronomer.Economics.Element.Infrastructure)} - {html.escape(economics.description(astronomer.Economics.Element.Infrastructure))}</span></li>'

        tagLevel = worldTagging.calculateEfficiencyTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Efficiency: {economics.code(astronomer.Economics.Element.Efficiency)} - {html.escape(economics.description(astronomer.Economics.Element.Efficiency))}</span></li>'

        toolTip += '</ul>'

        #
        # Culture
        #
        culture = world.culture()
        toolTip += f'<li>Culture: {html.escape(culture.string())}</li>'
        toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

        tagLevel = worldTagging.calculateHeterogeneityTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Heterogeneity: {culture.code(astronomer.Culture.Element.Heterogeneity)} - {html.escape(culture.description(astronomer.Culture.Element.Heterogeneity))}</span></li>'

        tagLevel = worldTagging.calculateAcceptanceTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Acceptance: {culture.code(astronomer.Culture.Element.Acceptance)} - {html.escape(culture.description(astronomer.Culture.Element.Acceptance))}</span></li>'

        tagLevel = worldTagging.calculateStrangenessTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Strangeness: {culture.code(astronomer.Culture.Element.Strangeness)} - {html.escape(culture.description(astronomer.Culture.Element.Strangeness))}</span></li>'

        tagLevel = worldTagging.calculateSymbolsTagLevel(world=world) if worldTagging else None
        style = formatTaggingStyle(level=tagLevel)
        toolTip += f'<li><span style="{style}">Symbols: {html.escape(culture.code(astronomer.Culture.Element.Symbols))} - {html.escape(culture.description(astronomer.Culture.Element.Symbols))}</span></li>'

        toolTip += '</ul>'

        #
        # Nobilities
        #
        nobilities = world.nobilities()
        if not nobilities.isEmpty():
            toolTip += f'<li>Nobilities: {html.escape(nobilities.string())}</li>'
            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'
            for nobilityType in nobilities:
                tagLevel = worldTagging.calculateNobilityTagLevel(nobilityType) if worldTagging else None
                style = formatTaggingStyle(level=tagLevel)
                toolTip += f'<li><span style="{style}">{astronomer.Nobilities.code(nobilityType)} - {html.escape(astronomer.Nobilities.description(nobilityType))}</span></li>'
            toolTip += '</ul>'

        #
        # Remarks
        #
        remarks = world.remarksString()
        if remarks:
            toolTip += f'<li>Remarks: {html.escape(remarks)}</li>'

        tradeCodes = world.tradeCodes()
        if tradeCodes:
            toolTip += '<li>Trade Codes:</li>'
            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

            tradeCodeStrings = [astronomer.tradeCodeToString(tc) for tc in tradeCodes]
            tradeCodeStrings.sort()

            for tradeCodeString in tradeCodeStrings:
                tradeCode = astronomer.tradeCode(tradeCodeString=tradeCodeString)
                if not tradeCode:
                    continue
                tagLevel = worldTagging.calculateTradeCodeTagLevel(tradeCode) if worldTagging else None
                style = formatTaggingStyle(level=tagLevel)
                toolTip += '<li><span style="{style}">{code} - {name} - {description}</span></li>'.format(
                    style=style,
                    code=html.escape(tradeCodeString),
                    name=html.escape(astronomer.tradeCodeName(tradeCode)),
                    description=html.escape(astronomer.tradeCodeDescription(tradeCode)))
            toolTip += '</ul>'

        sophonts = world.sophontPopulations()
        if sophonts:
            toolTip += '<li>Sophonts:</li>'
            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'
            for sophont in sophonts:
                tags = ''

                if sophont.isHomeWorld():
                    tags += ' (Home World)'

                if sophont.isDieBack():
                    tags += ' (Die Back)'
                elif sophont.percentage() is not None:
                    tags += f' (Population: {sophont.percentage()}%)'

                toolTip += '<li><span>{sophont}{tags}</span></li>'.format(
                    sophont=html.escape(sophont.name()),
                    tags=html.escape(tags))
            toolTip += '</ul>'

        #
        # PBG
        #
        pbg = world.pbg()
        toolTip += f'<li><span>PBG: {html.escape(pbg.string())}</span></li>'
        toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'
        toolTip += f'<li><span>Population Multiplier: {pbg.code(astronomer.PBG.Element.PopulationMultiplier)} ({pbg.numeric(astronomer.PBG.Element.PopulationMultiplier, default="?")})</span></li>'
        toolTip += f'<li><span>Planetoid Belts: {pbg.code(astronomer.PBG.Element.PlanetoidBelts)} ({pbg.numeric(astronomer.PBG.Element.PlanetoidBelts, default="?")})</span></li>'
        toolTip += f'<li><span>Gas Giants: {pbg.code(astronomer.PBG.Element.GasGiants)} ({pbg.numeric(astronomer.PBG.Element.GasGiants, default="?")})</span></li>'
        toolTip += '</ul>'

        #
        # Stellar
        #
        stellar = world.stellar()
        if not stellar.isEmpty():
            toolTip += f'<li><span>Stellar: {html.escape(stellar.string())}</span></li>'

            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'
            for star in stellar.stars():
                toolTip += f'<li><span">Classification: {html.escape(star.string())}</span></li>'
                toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

                luminosityClass = star.code(astronomer.Star.Element.LuminosityClass)
                tagLevel = worldTagging.calculateLuminosityTagLevel(star) if worldTagging else None
                style = formatTaggingStyle(level=tagLevel)
                toolTip += f'<li><span style="{style}">Luminosity Class: {luminosityClass} - {html.escape(star.description(astronomer.Star.Element.LuminosityClass))}</span></li>'

                spectralClass = star.code(astronomer.Star.Element.SpectralClass)
                if spectralClass is not None:
                    tagLevel = worldTagging.calculateSpectralTagLevel(star) if worldTagging else None
                    style = formatTaggingStyle(level=tagLevel)
                    toolTip += f'<li><span style="{style}">Spectral Class: {spectralClass} - {html.escape(star.description(astronomer.Star.Element.SpectralClass))}</span></li>'

                    spectralScale = star.code(astronomer.Star.Element.SpectralScale)
                    if spectralScale is not None:
                        toolTip += f'<li><span style="{style}">Spectral Scale: {spectralScale} - {html.escape(star.description(astronomer.Star.Element.SpectralScale))}</span></li>'
                toolTip += '</ul>'
            toolTip += '</ul>'

        #
        # Bases
        #
        bases = world.bases()
        if not bases.isEmpty():
            toolTip += f'<li>Bases: {html.escape(bases.string())}</li>'
            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'
            for base in bases:
                tagLevel = worldTagging.calculateBaseTypeTagLevel(base) if worldTagging else None
                style = formatTaggingStyle(level=tagLevel)
                toolTip += f'<li><span style="{style}">{html.escape(astronomer.Bases.description(base))}</span></li>'
            toolTip += '</ul>'

        #
        # Colonies
        #
        if world.colonyCount() > 0:
            colonyInfo: typing.List[typing.Tuple[str, logic.TagLevel]] = []
            for colonyWorldRef in world.colonyWorldReferences():
                colonyWorlds = universe.worldsByWorldRef(
                    worldRef=colonyWorldRef,
                    sourceSectorPos=hex.sectorPosition())

                if len(colonyWorlds) == 1:
                    colonyWorld = colonyWorlds[0]
                    colonyString = '{world} ({hex})'.format(
                        world=colonyWorld.name() if colonyWorld.name() else gui.UnnamedWorldString,
                        hex=universe.formatSectorHex(hex=colonyWorld.hex()))
                    tagLevel = worldTagging.calculateWorldTagLevel(world=colonyWorld) if worldTagging else None
                    colonyInfo.append((colonyString, tagLevel))
                elif len(colonyWorlds) > 1:
                    # There are multiple sectors with the code specified in the world ref
                    # so which world it is referring to is ambiguous
                    for colonyWorld in colonyWorlds:
                        colonyString = 'Ambiguous: {world} ({hex})'.format(
                            world=colonyWorld.name() if colonyWorld.name() else gui.UnnamedWorldString,
                            hex=universe.formatSectorHex(hex=colonyWorld.hex()))
                        tagLevel = worldTagging.calculateWorldTagLevel(world=colonyWorld) if worldTagging else None
                        colonyInfo.append((colonyString, logic.TagLevel.Danger))
                else:
                    # We don't know about this world so just display the sector hex and tag it as danger
                    colonyString = 'Unknown world at {refString!r}'.format(
                        refString=colonyWorldRef.string())
                    colonyInfo.append((colonyString, logic.TagLevel.Danger))

            toolTip += '<li>Colonies</li>'
            toolTip += f'<ul style="{gui.TooltipIndentListStyle}">'

            for worldText, tagLevel in colonyInfo:
                style = formatTaggingStyle(level=tagLevel)
                toolTip += f'<li><span style="{style}">{html.escape(worldText)}</span></li>'
            toolTip += '</ul>'
    toolTip += '</ul>'

    if includeCredits and sector:
        credits = sector.credits()
        source = sector.source()
        products = sector.products()

        toolTip += '<br>'

        if credits:
            toolTip += '<ul style="list-style-type:none; margin-left:0px; -qt-list-indent:0">'

            toolTip += '<li><i><u>Sector Credits</u></i></li>'
            toolTip += '<li>'
            # NOTE: Credits are expected to be preformatted html so no escaping
            toolTip += credits
            toolTip += '</li>'
            toolTip += '</ul>'

        if source:
            toolTip += '<ul style="list-style-type:none; margin-left:0px; -qt-list-indent:0">'

            toolTip += '<li><i><u>Sector Data</u></i></li>'
            text = ', '.join([s for s in [source.publication(), source.author(), source.publisher()] if s])

            if text or source.reference():
                toolTip += '<li>'
                if text:
                    toolTip += html.escape(text)
                if source.reference():
                    if text:
                        toolTip += ' - '
                    toolTip += '<a href="{url}">Source</a>'.format(
                        url=html.escape(source.reference()))
                toolTip += '</li>'

            toolTip += '</ul>'

        if products:
            toolTip += '<ul style="list-style-type:none; margin-left:0px; -qt-list-indent:0">'

            toolTip += '<li><i><u>Reference Products</u></i></li>'
            isFirst = True
            for product in products:
                if not product.publication():
                    continue # No publication so no product to mention

                if not isFirst:
                    toolTip += '<li>&nbsp;</li>'
                isFirst = False

                toolTip += '<li>'
                if product.reference():
                    toolTip += '<a href="{url}">{text}</a>'.format(
                        url=html.escape(product.reference()),
                        text=html.escape(product.publication()))
                else:
                    toolTip += html.escape(product.publication())
                toolTip += '</li>'

                if product.author():
                    toolTip += '<li>'
                    toolTip += html.escape(product.author())
                    toolTip += '</li>'

                if product.publisher():
                    toolTip += '<li>'
                    toolTip += html.escape(product.publisher())
                    toolTip += '</li>'

            toolTip += '</ul>'

    toolTip += '</td>'
    toolTip += '</tr>'
    toolTip += '</table>'

    toolTip += '</html>'

    return toolTip

def createBasesToolTip(
        world: astronomer.World,
        includeBaseTypes: typing.Optional[typing.Iterable[astronomer.BaseType]] = None,
        worldTagging: typing.Optional[logic.WorldTagging] = None,
        taggingColours: typing.Optional[app.TaggingColours] = None
        ) -> str:
    baseStrings = []
    baseColours = {}
    for baseType in includeBaseTypes if includeBaseTypes else world.bases():
        if includeBaseTypes and not world.hasBase(baseType=baseType):
            # An include list is being used and the world doesn't have the base type
            continue
        baseString = astronomer.Bases.description(baseType=baseType)
        baseStrings.append(baseString)

        tagLevel = worldTagging.calculateBaseTypeTagLevel(baseType=baseType) if worldTagging else None
        if tagLevel and taggingColours:
            baseColours[baseString] = taggingColours.colour(level=tagLevel)
    if not baseStrings:
        return ''

    return gui.createListToolTip(
        title='Bases',
        strings=baseStrings,
        stringColours=baseColours)

def createWorldRefListTooltip(
        title: str,
        universe: astronomer.Universe,
        worldRefs: typing.Iterable[astronomer.WorldReference],
        sourceSectorPos: astronomer.SectorPosition,
        worldTagging: typing.Optional[logic.WorldTagging] = None,
        taggingColours: typing.Optional[app.TaggingColours] = None
        ) -> str:
    listStrings = []
    listColours = {}

    for worldRef in worldRefs:
        refWorlds = universe.worldsByWorldRef(
            worldRef=worldRef,
            sourceSectorPos=sourceSectorPos)

        if len(refWorlds) == 1:
            refWorld = refWorlds[0]
            lineString = '{world} ({hex})'.format(
                world=refWorld.name() if refWorld.name() else gui.UnnamedWorldString,
                hex=universe.formatSectorHex(hex=refWorld.hex()))
            listStrings.append(lineString)
            if worldTagging and taggingColours:
                tagLevel = worldTagging.calculateWorldTagLevel(world=refWorld)
                if tagLevel:
                    listColours[lineString] = taggingColours.colour(level=tagLevel)
        elif len(refWorlds) > 1:
            # There are multiple sectors with the code specified in the world ref
            # so which world it is referring to is ambiguous
            for refWorld in refWorlds:
                lineString = 'Ambiguous: {world} ({hex})'.format(
                    world=refWorld.name() if refWorld.name() else gui.UnnamedWorldString,
                    hex=universe.formatSectorHex(hex=refWorld.hex()))
                listStrings.append(lineString)
                if taggingColours:
                    listColours[lineString] = taggingColours.colour(level=logic.TagLevel.Danger)
        else:
            if worldRef.sectorAbbreviation():
                refWorld = 'Unknown world at {refString!r}'.format(
                    refString=worldRef.string())
            else:
                refWorld = 'Unknown world at {refString!r} in current sector'.format(
                    refString=worldRef.string())

            listStrings.append(lineString)
            if taggingColours:
                listColours[lineString] = taggingColours.colour(level=logic.TagLevel.Danger)

    return gui.createListToolTip(
        title=title,
        strings=listStrings,
        stringColours=listColours)
