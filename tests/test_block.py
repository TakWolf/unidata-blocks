from itertools import pairwise

import pytest

import unidata_blocks
from unidata_blocks import UnicodeBlock


def test_unicode_version() -> None:
    assert unidata_blocks.UNICODE_VERSION == '18.0.0'


def test_no_block() -> None:
    assert unidata_blocks.get_block_by_code_point(-1) is None
    assert unidata_blocks.get_block_by_code_point(0x999999) is None


def test_all_block_boundaries() -> None:
    for block in unidata_blocks.BLOCKS:
        for code_point in (block.code_start, block.code_end):
            assert unidata_blocks.get_block_by_code_point(code_point) is block
            assert unidata_blocks.get_block_by_chr(chr(code_point)) is block


def test_all_block_gaps() -> None:
    for previous, following in pairwise(unidata_blocks.BLOCKS):
        gap_start = previous.code_end + 1
        gap_end = following.code_start - 1
        if gap_start > gap_end:
            continue
        for code_point in (gap_start, (gap_start + gap_end) // 2, gap_end):
            assert unidata_blocks.get_block_by_code_point(code_point) is None
            assert unidata_blocks.get_block_by_chr(chr(code_point)) is None


def test_code_point_query() -> None:
    block = unidata_blocks.get_block_by_code_point(30)
    assert block is unidata_blocks.BLOCK_BASIC_LATIN
    assert block.code_start == 0x0000
    assert block.code_end == 0x007F
    assert block.name == 'Basic Latin'
    assert block.capacity == 128

    block = unidata_blocks.get_block_by_code_point(130)
    assert block is unidata_blocks.BLOCK_LATIN_1_SUPPLEMENT
    assert block.code_start == 0x0080
    assert block.code_end == 0xFF
    assert block.name == 'Latin-1 Supplement'
    assert block.capacity == 128


def test_chr_query() -> None:
    block = unidata_blocks.get_block_by_chr('A')
    assert block is unidata_blocks.BLOCK_BASIC_LATIN
    assert block.code_start == 0x0000
    assert block.code_end == 0x007F
    assert block.name == 'Basic Latin'
    assert block == unidata_blocks.get_block_by_chr('B')

    block = unidata_blocks.get_block_by_chr('汉')
    assert block is unidata_blocks.BLOCK_CJK_UNIFIED_IDEOGRAPHS
    assert block.code_start == 0x4E00
    assert block.code_end == 0x9FFF
    assert block.name == 'CJK Unified Ideographs'
    assert block == unidata_blocks.get_block_by_chr('字')


def test_name_query() -> None:
    block = unidata_blocks.get_block_by_name('CJK Unified Ideographs')
    assert block is unidata_blocks.BLOCK_CJK_UNIFIED_IDEOGRAPHS
    assert block.code_start == 0x4E00
    assert block.code_end == 0x9FFF
    assert block.name == 'CJK Unified Ideographs'


@pytest.mark.parametrize(
    ('name', 'expected'),
    [
        ('BasicLatin', unidata_blocks.BLOCK_BASIC_LATIN),
        ('Basic  Latin', unidata_blocks.BLOCK_BASIC_LATIN),
        ('Basic\tLatin', unidata_blocks.BLOCK_BASIC_LATIN),
        ('Basic\r\nLatin', unidata_blocks.BLOCK_BASIC_LATIN),
        ('Basic\u00a0Latin', unidata_blocks.BLOCK_BASIC_LATIN),
        (' \tBASIC_-  latin\n', unidata_blocks.BLOCK_BASIC_LATIN),
        ('Latin Extended-A', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
        ('LatinExtendedA', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
        ('Latin Extended A', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
        ('latin_extended_a', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
        ('LATIN--EXTENDED__A', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
        ('\tLatin_ -Extended\n-A ', unidata_blocks.BLOCK_LATIN_EXTENDED_A),
    ],
)
def test_name_query_normalization(name: str, expected: UnicodeBlock) -> None:
    assert unidata_blocks.get_block_by_name(name) is expected


@pytest.mark.parametrize(
    'name',
    [
        '',
        ' \t\r\n-_',
        'No Such Block',
        'Basic Latin Extra',
        'Basic.Latin',
    ],
)
def test_unknown_name_query(name: str) -> None:
    assert unidata_blocks.get_block_by_name(name) is None


def test_all_block_names() -> None:
    for block in unidata_blocks.BLOCKS:
        assert unidata_blocks.get_block_by_name(block.name) is block


def test_blocks() -> None:
    blocks = unidata_blocks.BLOCKS
    assert blocks
    assert blocks[0].name == 'Basic Latin'


def test_to_str() -> None:
    block = unidata_blocks.get_block_by_code_point(0x0000)
    assert block is unidata_blocks.BLOCK_BASIC_LATIN
    assert str(block) == '0000..007F; Basic Latin'

    block = unidata_blocks.get_block_by_code_point(0x4E00)
    assert block is unidata_blocks.BLOCK_CJK_UNIFIED_IDEOGRAPHS
    assert str(block) == '4E00..9FFF; CJK Unified Ideographs'

    block = unidata_blocks.get_block_by_code_point(0xF0000)
    assert block is unidata_blocks.BLOCK_SUPPLEMENTARY_PRIVATE_USE_AREA_A
    assert str(block) == 'F0000..FFFFF; Supplementary Private Use Area-A'

    block = unidata_blocks.get_block_by_code_point(0x100000)
    assert block is unidata_blocks.BLOCK_SUPPLEMENTARY_PRIVATE_USE_AREA_B
    assert str(block) == '100000..10FFFF; Supplementary Private Use Area-B'


def test_contains() -> None:
    block = unidata_blocks.get_block_by_code_point(0x4E00)
    assert block is unidata_blocks.BLOCK_CJK_UNIFIED_IDEOGRAPHS
    assert 0x4E00 in block
    assert 0x9FFF in block
    assert 0x5000 in block
    assert 0x1000 not in block
    assert 0xFFFF not in block
    assert '0x5000' not in block
