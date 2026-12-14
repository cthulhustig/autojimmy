import astronomer
import common
import survey
import typing

# TODO: This probably shouldn't be an entity as it's part of the
# region rather than an independent thing that will be edited
# separately.
class SectorLabel(astronomer.Entity):
    def __init__(
            self,
            text: str,
            worldX: float,
            worldY: float,
            colour: typing.Optional[str] = None,
            size: typing.Optional[astronomer.LabelSize] = None,
            wrap: bool = False,
            entityId: typing.Optional[str] = None
            ) -> None:
        super().__init__(entityId=entityId)

        common.validateStr(name='text', value=text, allowEmpty=False)
        common.validateFloat(name='worldX', value=worldX)
        common.validateFloat(name='worldY', value=worldY)
        survey.validateHtmlColour(name='colour', value=colour, allowNone=True)
        common.validateObject(name='size', value=size, objectType=astronomer.LabelSize, allowNone=True)
        common.validateBool(name='wrap', value=wrap)

        self._text = text
        self._worldX = worldX
        self._worldY = worldY
        self._colour = colour
        self._size = size
        self._wrap = wrap

    def text(self) -> str:
        return self._text

    # Offset from top left of sector in world coordinates
    def worldX(self) -> float:
        return self._worldX

    def worldY(self) -> float:
        return self._worldY

    def colour(self) -> typing.Optional[str]:
        return self._colour

    def size(self) -> typing.Optional[astronomer.LabelSize]:
        return self._size

    def wrap(self) -> bool:
        return self._wrap

    def isEquivalentTo(self, other: typing.Any) -> bool:
        if not isinstance(other, SectorLabel):
            return False
        return self._entityId == other._entityId and \
            self._text == other._text and \
            self._worldX == other._worldX and \
            self._worldY == other._worldY and \
            self._colour == other._colour and \
            self._size == other._size and \
            self._wrap == other._wrap

class Sector(astronomer.Entity):
    def __init__(
            self,
            position: astronomer.SectorPosition,
            name: str,
            alternateNames: typing.Optional[typing.Collection[str]] = None,
            nameLanguages: typing.Optional[typing.Mapping[str, str]] = None, # Maps names to the language that name is in
            abbreviation: typing.Optional[str] = None,
            sectorLabel: typing.Optional[str] = None,
            subsectorNames: typing.Optional[typing.Mapping[str, str]] = None,
            labels: typing.Optional[typing.Collection[astronomer.SectorLabel]] = None,
            selected: bool = False,
            tagging: typing.Optional[astronomer.SectorTagging] = None,
            credits: typing.Optional[str] = None,
            source: typing.Optional[astronomer.SectorSource] = None,
            products: typing.Optional[typing.Collection[astronomer.SectorSource]] = None,
            entityId: typing.Optional[str] = None
            ) -> None:
        super().__init__(entityId=entityId)

        common.validateObject(name='position', value=position, objectType=astronomer.SectorPosition)
        common.validateStr(name='name', value=name, allowEmpty=False)
        common.validateStrCollection(name='alternateNames', value=alternateNames, allowNone=True, allowEmptyValues=False)
        common.validateStrMapping(name='nameLanguages', value=nameLanguages, allowNone=True, allowEmptyKeys=False, allowEmptyValues=False)
        common.validateStr(name='abbreviation', value=abbreviation, allowEmpty=False, allowNone=True)
        common.validateStr(name='sectorLabel', value=sectorLabel, allowEmpty=False, allowNone=True)
        common.validateStrMapping(name='subsectorNames', value=subsectorNames, allowNone=True, allowEmptyKeys=False, allowEmptyValues=False, validationFn=Sector._validateSubsectorCode)
        common.validateCollection(name='labels', value=labels, elementType=astronomer.SectorLabel, allowNone=True)
        common.validateBool(name='selected', value=selected)
        common.validateObject(name='tagging', value=tagging, objectType=astronomer.SectorTagging, allowNone=True)
        common.validateStr(name='credits', value=credits, allowEmpty=False, allowNone=True)
        common.validateObject(name='source', value=source, objectType=astronomer.SectorSource, allowNone=True)
        common.validateCollection(name='products', value=products, elementType=astronomer.SectorSource, allowNone=True)

        self._position = position
        self._name = name
        self._alternateNames = tuple(alternateNames) if alternateNames else ()
        self._nameLanguages = dict(nameLanguages) if nameLanguages else {}
        self._abbreviation = abbreviation
        self._sectorLabel = sectorLabel
        self._labels = tuple(labels) if labels else ()
        self._selected = selected
        self._tagging = tagging
        self._credits = credits
        self._source = source
        self._products = tuple(products) if products else ()

        self._subsectorCodeToNameMap = dict(subsectorNames) if subsectorNames else {}

        self._idToEntityMap: typing.Dict[str, astronomer.Entity] = {}
        for entity in self._labels:
            self._idToEntityMap[entity.entityId()] = entity

    def position(self) -> astronomer.SectorPosition:
        return self._position

    def name(self) -> str:
        return self._name

    def alternateNames(self) -> typing.Sequence[str]:
        return common.ConstSequenceRef(self._alternateNames)

    def nameLanguage(self, name: str) -> typing.Optional[str]:
        return self._nameLanguages.get(name)

    def abbreviation(self) -> typing.Optional[str]:
        return self._abbreviation

    def sectorLabel(self) -> typing.Optional[str]:
        return self._sectorLabel

    def subsectorName(self, code: str) -> typing.Optional[str]:
        return self._subsectorCodeToNameMap.get(code)

    def labels(self) -> typing.Collection[astronomer.SectorLabel]:
        return common.ConstCollectionRef(self._labels)

    def entities(self) -> typing.Collection[astronomer.Entity]:
        return common.ConstCollectionRef(self._idToEntityMap.values())

    # The concept of 'selected' comes from Traveller Map and what it is isn't
    # exactly clear. The only thing I've noticed it do is when rendering if
    # it's configured to only show some sector names, it only shows the names
    # for sectors that are selected.
    def selected(self) -> bool:
        return self._selected

    def tagging(self) -> typing.Optional[astronomer.SectorTagging]:
        return self._tagging

    def hasTag(self, tag: str) -> bool:
        if self._tagging is None:
            return False
        return self._tagging.contains(tag)

    def credits(self) -> typing.Optional[str]:
        return self._credits

    def source(self) -> typing.Optional[astronomer.SectorSource]:
        return self._source

    def products(self) -> typing.Collection[astronomer.SectorSource]:
        return common.ConstCollectionRef(self._products)

    def subsectorNames(self) -> typing.Collection[str]:
        return common.ConstCollectionRef(self._subsectorCodeToNameMap.values())

    def isEquivalentTo(self, other: typing.Any) -> bool:
        if not isinstance(other, Sector):
            return False
        return self._entityId == other._entityId and \
            self._position == other._position and \
            self._name == other._name and \
            self._alternateNames == other._alternateNames and \
            self._nameLanguages == other._nameLanguages and \
            self._abbreviation == other._abbreviation and \
            self._sectorLabel == other._sectorLabel and \
            (len(self._labels) == len(other._labels) and \
                all(self._labels[i].isEquivalentTo(other._labels[i]) for i in range(len(self._labels)))) and \
            self._selected == other._selected and \
            ((self._tagging is None) == (other._tagging is None) and \
                ((self._tagging is None) or self._tagging.isEquivalentTo(other._tagging))) and \
            self._credits == other._credits and \
            ((self._source is None) == (other._source is None) and \
                ((self._source is None) or self._source.isEquivalentTo(other._source))) and \
            (len(self._products) == len(other._products) and \
                all(self._products[i].isEquivalentTo(other._products[i]) for i in range(len(self._products))))

    @staticmethod
    def _validateSubsectorCode(
            name: str,
            subsectorCode: str,
            subsectorName: str
            ) -> None:
        if subsectorCode not in astronomer.SubsectorCodes:
            raise ValueError(f'{name} key must be a subsector code in the range A-P')