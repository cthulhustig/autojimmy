import common
import enum
import typing

class ResearchStation(enum.Enum):
    Alpha = 0
    Beta = 1
    Gamma = 2
    Delta = 3
    Epsilon = 4
    Zeta = 5
    Eta = 6
    Theta = 7
    Omicron = 8

_ResearchStationToNameMap = {
    ResearchStation.Alpha: 'Alpha',
    ResearchStation.Beta: 'Beta',
    ResearchStation.Gamma: 'Gamma',
    ResearchStation.Delta: 'Delta',
    ResearchStation.Epsilon: 'Epsilon',
    ResearchStation.Zeta: 'Zeta',
    ResearchStation.Eta: 'Eta',
    ResearchStation.Theta: 'Theta',
    ResearchStation.Omicron: 'Omicron'}

_ResearchStationToCodeMap = {
    ResearchStation.Alpha: 'A',
    ResearchStation.Beta: 'B',
    ResearchStation.Gamma: 'G',
    ResearchStation.Delta: 'D',
    ResearchStation.Epsilon: 'E',
    ResearchStation.Zeta: 'Z',
    ResearchStation.Eta: 'H',
    ResearchStation.Theta: 'T',
    ResearchStation.Omicron: 'O'}
_CodeToResearchStationMap = {v: c for c, v in _ResearchStationToCodeMap.items()}

def researchStationToCode(station: ResearchStation) -> typing.Optional[str]:
    return _ResearchStationToCodeMap.get(station)

def codeToResearchStation(code: str) -> typing.Optional[ResearchStation]:
    return _CodeToResearchStationMap.get(code)

def researchStationNameMap() -> typing.Mapping:
    return common.ConstMappingRef(_ResearchStationToNameMap)