import astronomer
import common
import enum
import survey
import typing

class LabelLayer(enum.Enum):
    Mega = 0
    Minor = 1
    World = 2
    Border = 3
    Rift = 4
    Route = 5

class MapLabel(astronomer.Entity):
    def __init__(
            self,
            text: str,
            worldX: float,
            worldY: float,
            layer: LabelLayer,
            alignment: typing.Optional[astronomer.TextAlignment] = None,
            colour: typing.Optional[str] = None,
            size: typing.Optional[astronomer.LabelSize] = None,
            rotation: typing.Optional[float] = None,
            entityId: typing.Optional[str] = None
            ) -> None:
        super().__init__(entityId=entityId)

        common.validateStr(name='text', value=text)
        common.validateFloat(name='worldX', value=worldX)
        common.validateFloat(name='worldY', value=worldY)
        common.validateObject(name='layer', value=layer, objectType=LabelLayer)
        common.validateObject(name='alignment', value=alignment, objectType=astronomer.TextAlignment, allowNone=True)
        survey.validateHtmlColour(name='colour', value=colour, allowNone=True)
        common.validateObject(name='size', value=size, objectType=astronomer.LabelSize, allowNone=True)
        common.validateFloat(name='rotation', value=rotation, allowNone=True)

        self._text = text
        self._worldX = worldX
        self._worldY = worldY
        self._layer = layer
        self._alignment = alignment
        self._colour = colour
        self._size = size
        self._rotation = rotation

    def text(self) -> str:
        return self._text

    def worldX(self) -> float:
        return self._worldX

    def worldY(self) -> float:
        return self._worldY

    def layer(self) -> LabelLayer:
        return self._layer

    def alignment(self) -> typing.Optional[astronomer.TextAlignment]:
        return self._alignment

    def colour(self) -> typing.Optional[str]:
        return self._colour

    def size(self) -> typing.Optional[astronomer.LabelSize]:
        return self._size

    def rotation(self) -> typing.Optional[float]:
        return self._rotation

    def isEquivalentTo(self, other: MapLabel) -> bool:
        return self._entityId == other._entityId and \
            self._text == other._text and \
            self._worldX == other._worldX and \
            self._worldY == other._worldY and \
            self._layer == other._layer and \
            self._alignment == other._alignment and \
            self._colour == other._colour and \
            self._size == other._size and \
            self._rotation == other._rotation