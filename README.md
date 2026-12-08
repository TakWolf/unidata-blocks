# Unidata Blocks

[![Python](https://img.shields.io/badge/python-3.11-brightgreen?style=flat-square)](https://www.python.org)
[![PyPI](https://img.shields.io/pypi/v/unidata-blocks?style=flat-square)](https://pypi.org/project/unidata-blocks/)

A library that helps query Unicode blocks.

## Installation

```shell
pip install unidata-blocks
```

## Usage

```python
import unidata_blocks

block = unidata_blocks.get_block_by_chr('A')
assert block == unidata_blocks.BLOCK_BASIC_LATIN
assert block.code_start == 0x0000
assert block.code_end == 0x007F
assert block.name == 'Basic Latin'
```

## License

[MIT License](LICENSE)
