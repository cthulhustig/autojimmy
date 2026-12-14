import astronomer
import common
import survey
import typing

class Route(astronomer.Entity):
    def __init__(
            self,
            startHex: astronomer.HexPosition,
            endHex: astronomer.HexPosition,
            allegiance: typing.Optional[astronomer.Allegiance] = None,
            routeType: typing.Optional[str] = None,
            style: typing.Optional[astronomer.LineStyle] = None,
            colour: typing.Optional[str] = None,
            width: typing.Optional[float] = None,
            entityId: typing.Optional[str] = None
            ) -> None:
        super().__init__(entityId=entityId)

        common.validateObject(name='startHex', value=startHex, objectType=astronomer.HexPosition)
        common.validateObject(name='endHex', value=endHex, objectType=astronomer.HexPosition)
        common.validateObject(name='allegiance', value=allegiance, objectType=astronomer.Allegiance, allowNone=True)
        common.validateStr(name='routeType', value=routeType, allowNone=True, allowEmpty=False)
        common.validateObject(name='style', value=style, objectType=astronomer.LineStyle, allowNone=True)
        survey.validateHtmlColour(name='colour', value=colour, allowNone=True)
        survey.validateLineWidth(name='width', value=width, allowNone=True)

        self._startHex = startHex
        self._endHex = endHex
        self._allegiance = allegiance
        self._routeType = routeType
        self._style = style
        self._colour = colour
        self._width = width

    def startHex(self) -> astronomer.HexPosition:
        return self._startHex

    def endHex(self) -> astronomer.HexPosition:
        return self._endHex

    def allegiance(self) -> typing.Optional[astronomer.Allegiance]:
        return self._allegiance

    def routeType(self) -> typing.Optional[str]:
        return self._routeType

    def style(self) -> typing.Optional[astronomer.LineStyle]:
        return self._style

    def colour(self) -> typing.Optional[str]:
        return self._colour

    def width(self) -> typing.Optional[float]:
        return self._width

    def isEquivalentTo(self, other: Route) -> bool:
        # NOTE: When comparing allegiances the id is compared rather than using
        # the objects isEquivalentTo as the allegiances are independent objects
        # rather than being owned by this object and therefore it's parameters
        # are not considered to be part of this object. Even if the parameters
        # differ, as long as it's the same object at the database level then
        # t's considered equivalent.
        return self._entityId == other._entityId and \
            self._startHex == other._startHex and \
            self._endHex == other._endHex and \
            ((self._allegiance is None) == (other._allegiance is None) and \
                ((self._allegiance is None) or (self._allegiance.entityId() == other._allegiance.entityId()))) and \
            self._routeType == other._routeType and \
            self._style == other._style and \
            self._colour == other._colour and \
            self._width == other._width