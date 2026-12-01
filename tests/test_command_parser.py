import pytest
from voice_control.command_parser import parse_command

@pytest.mark.parametrize(('phrase', 'expected'), [
    ('move forward', 'FORWARD'), ('turn left', 'LEFT'),
    ('turn right', 'RIGHT'), ('stop', 'STOP'),
    ('  MOVE\t FORWARD!  ', 'FORWARD'), ('Turn left?!', 'LEFT'),
    ('turn RIGHT.', 'RIGHT'), ('Stop...', 'STOP'),
    ('', None), (' \t ', None), ('...', None),
    ("don't move forward", None), ('don’t move forward', None),
    ('turn left and turn right', None), ('please move forward', None),
    ('hello there', None), ('move forward now', None),
    ('turn. left', None), ('forward', None), ('stop moving', None),
])
def test_exact_phrase(phrase, expected):
    assert parse_command(phrase) == expected
