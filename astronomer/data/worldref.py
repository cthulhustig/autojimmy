import astronomer
import survey
import typing

class WorldReference(object):
    def __init__(
            self,
            hexX: int,
            hexY: int,
            sectorAbbreviation: typing.Optional[str] = None # None means current system
            ) -> None:
        self._hexX = hexX
        self._hexY = hexY
        self._sectorAbbreviation = sectorAbbreviation
        self._string = None
        self._hash = None

    def __eq__(self, other: typing.Any):
        if isinstance(other, WorldReference):
            # Only need to compare absolute position
            return self._hexX == other._hexX and self._hexY == other._hexY and self._sectorAbbreviation == other._sectorAbbreviation
        return super().__eq__(other)

    def __hash__(self) -> int:
        if self._hash is None:
            self._hash = hash((self._hexX, self._hexY, self._sectorAbbreviation))
        return self._hash

    def hexX(self) -> int:
        return self._hexX

    def hexY(self) -> int:
        return self._hexY

    def sectorAbbreviation(self) -> typing.Optional[str]:
        return self._sectorAbbreviation

    def string(self) -> str:
        if self._string is None:
            if self._sectorAbbreviation is None:
                self._string = survey.formatHexString(x=self._hexX, y=self._hexY)
            else:
                self._string = astronomer.formatSectorHex(
                    sectorName=self._sectorAbbreviation,
                    offsetX=self._hexX,
                    offsetY=self._hexY)
        return self._string

    def isEquivalentTo(self, other: WorldReference) -> bool:
        return self._hexX == other._hexX and \
            self._hexY == other._hexY and \
            self._sectorAbbreviation == other._sectorAbbreviation
