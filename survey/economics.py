import common
import re
import typing

# This regex allows the following
# - Matches with and without ()
# - Matches with empty brackets or brackets that only contain white space
# - Ignores leading/trailing white space
# - Doesn't match strings that are only white space
# - Treats ? as a valid value for each attribute
# - Requires a +/- on the the 4th (Efficiency) attribute (except if it's a ?)
_EconomicsPattern = re.compile(r'^\s*(?=\s*(?:\([^()]*\)|[^()]*)\s*$)(?=\s*(?:\(|[0-9A-Za-z?]))\(?\s*(?:([0-9A-Za-z?])([0-9A-Za-z?])([0-9A-Za-z?])(?:[+-\?](?=\?)|)([+-][0-9]|\?))?\s*\)?\s*$')

# NOTE: Use ordered set to hold valid strings as they may get listed in
# error messages a validate* function fails
_ValidResourcesCodes = common.OrderedSet(['2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'J'])
_ValidLabourCodes = common.OrderedSet(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F'])
_ValidInfrastructureCodes = common.OrderedSet(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'])
_ValidEfficiencyCodes = common.OrderedSet(['-5', '-4', '-3',  '-2', '-1', '+0', '+1', '+2', '+3', '+4', '+5'])

def _processParsedCode(
        code: typing.Optional[str], # Can be None if parsed string is just a empty set of brackets
        allowed: typing.Set[str],
        name: str,
        reporter: typing.Optional[common.Reporter] = None
        ) -> typing.Optional[str]:
    if not code or code == '?':
        return None

    checkCode = code.upper()
    if checkCode not in allowed:
        if reporter:
            reporter.addMessage(f'Ignoring invalid Economics {name} code "{code}"')
        return None

    return checkCode

def parseEconomicsString(
        economics: str,
        reporter: typing.Optional[common.Reporter] = None
        ) -> typing.Tuple[
            typing.Optional[str], # Resources
            typing.Optional[str], # Labour
            typing.Optional[str], # Infrastructure
            typing.Optional[int]]: # Efficiency
    result = _EconomicsPattern.match(economics)
    if not result:
        if reporter:
            reporter.addMessage(f'Ignoring invalid Economics string "{economics}"')
        return (None, None, None, None)

    return (
        _processParsedCode(code=result[1], allowed=_ValidResourcesCodes, name='Resources', reporter=reporter),
        _processParsedCode(code=result[2], allowed=_ValidLabourCodes, name='Labour', reporter=reporter),
        _processParsedCode(code=result[3], allowed=_ValidInfrastructureCodes, name='Infrastructure', reporter=reporter),
        _processParsedCode(code=result[4], allowed=_ValidEfficiencyCodes, name='Efficiency', reporter=reporter))

def _processFormatCode(
        code: typing.Optional[str],
        allowed: typing.Set[str],
        name: str,
        reporter: typing.Optional[common.Reporter],
        placeholder: str = '?'
        ) -> str:
    if code is None:
        return placeholder

    checkCode = code.upper()
    if checkCode not in allowed:
        if reporter:
            reporter.addMessage(f'Ignoring invalid Economics {name} code "{code}"')
        return placeholder

    return checkCode

def formatEconomicsString(
        resources: typing.Optional[str],
        labour: typing.Optional[str],
        infrastructure: typing.Optional[str],
        efficiency: typing.Optional[str],
        includeBrackets: bool = True,
        reporter: typing.Optional[common.Reporter] = None
        ) -> str:
    string = '{resources}{labour}{infrastructure}{efficiency}'.format(
        resources=_processFormatCode(code=resources, allowed=_ValidResourcesCodes, name='Resources', reporter=reporter),
        labour=_processFormatCode(code=labour, allowed=_ValidLabourCodes, name='Labour', reporter=reporter),
        infrastructure=_processFormatCode(code=infrastructure, allowed=_ValidInfrastructureCodes, name='Infrastructure', reporter=reporter),
        efficiency=_processFormatCode(code=efficiency, allowed=_ValidEfficiencyCodes, placeholder='+?', name='Efficiency', reporter=reporter))
    if includeBrackets:
        string = '(' + string + ')'
    return string

def economicsResourcesCodes() -> typing.Sequence[str]:
    return common.ConstSequenceRef(_ValidResourcesCodes)

def economicsLabourCodes() -> typing.Sequence[str]:
    return common.ConstSequenceRef(_ValidLabourCodes)

def economicsInfrastructureCodes() -> typing.Sequence[str]:
    return common.ConstSequenceRef(_ValidInfrastructureCodes)

def economicsEfficiencyCodes() -> typing.Sequence[str]:
    return common.ConstSequenceRef(_ValidEfficiencyCodes)

def validateResources(
        name: str,
        value: typing.Optional[str],
        allowNone: bool = False
        ) -> typing.Optional[str]:
    return common.validateStr(
        name=name,
        value=value,
        allowNone=allowNone,
        allowedValues=_ValidResourcesCodes)

def validateLabour(
        name: str,
        value: typing.Optional[str],
        allowNone: bool = False
        ) -> typing.Optional[str]:
    return common.validateStr(
        name=name,
        value=value,
        allowNone=allowNone,
        allowedValues=_ValidLabourCodes)

def validateInfrastructure(
        name: str,
        value: typing.Optional[str],
        allowNone: bool = False
        ) -> typing.Optional[str]:
    return common.validateStr(
        name=name,
        value=value,
        allowNone=allowNone,
        allowedValues=_ValidInfrastructureCodes)

def validateEfficiency(
        name: str,
        value: typing.Optional[str],
        allowNone: bool = False
        ) -> typing.Optional[str]:
    return common.validateStr(
        name=name,
        value=value,
        allowNone=allowNone,
        allowedValues=_ValidEfficiencyCodes)
