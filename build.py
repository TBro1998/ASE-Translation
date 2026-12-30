"""Compile the ASE community translation into a legacy UE4 locres."""

from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import zlib

ROOT = Path(__file__).resolve().parent
# Ordered [namespace, key, hash, en] records. Translators edit zh.
BASE_INDEX = '40a04a442c415f723558bfdd0b38c4bae2b00c7402629cf0a03c74c4970acd1f'
# Only these exact legacy texts are exempt, to reproduce the original patch.
LEGACY = {
    ('Content', '1113492912'): '作物: %s',
    ('GraphLiteral', '2841260682'): 'BrainSlug_Character (BPTimerServer): Is attached, but has no buff--clearing attachment',
    ('GraphLiteral', '1028622398'): '  {0}分钟',
    ('GraphLiteral', '1488706643'): '{ItemDescription}{LineBreak}汽油: {当前}/{Max}',
}


def source_hash(text):
    # UE StrCrc32 pads each UTF-16 code unit to four bytes.
    raw = text.encode('utf-16-le')
    padded = bytearray(len(raw) * 2)
    padded[::4] = raw[::2]
    padded[1::4] = raw[1::2]
    return zlib.crc32(padded)


def placeholders(text):
    named = sorted(re.findall(r'\{[\w.]+\}', text))
    ordered = re.findall(r'%[-+0-9.]*[sdiflu]', text.replace('%%', ''))
    return named, ordered


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('同一行有重复字段')
    return fields


def check_text(value, field):
    if not isinstance(value, str) or not value or '\0' in value:
        raise ValueError(f'{field} 必须是非空字符串，不能含 NUL')
    if len(value.encode('utf-16-le')) >= 2**21:
        raise ValueError(f'{field} 超长')


def parse_row(row, base_ns):
    if not isinstance(row, dict):
        raise ValueError('每行应为一个 JSON 对象')
    if base_ns:
        if set(row) != {'key', 'hash', 'en', 'zh'}:
            raise ValueError('本体字段应为 key, hash, en, zh')
        ns, key, number = base_ns, row['key'], row['hash']
        if type(number) is not int or not 0 <= number <= 0xffffffff:
            raise ValueError('hash 必须为 uint32')
    else:
        if set(row) - {'key'} != {'namespace', 'en', 'zh'}:
            raise ValueError('模组字段应为 namespace, en, zh，可选 key')
        ns = row['namespace']
        check_text(ns, 'namespace')
        check_text(row['en'], 'en')
        if not ns.strip() or not row['en'].strip():
            raise ValueError('命名空间和原文不能全为空白')
        if 'key' not in row and ns not in ('Content', 'GraphLiteral'):
            raise ValueError('只有 Content 和 GraphLiteral 可以省略 key')
        number = source_hash(row['en'])
        key = row.get('key', str(number))
    check_text(key, 'key')
    en, zh = row['en'], row['zh']
    check_text(zh, 'zh')
    if not zh.strip() and (not base_ns or en is not None and en.strip()):
        raise ValueError('译文不能全为空白')
    if en is not None:
        check_text(en, 'en')
        if source_hash(en) != number:
            raise ValueError(f'英文原文与源哈希 {number} 不匹配')
        if placeholders(en) != placeholders(zh) and not (base_ns and LEGACY.get((ns, key)) == zh):
            raise ValueError(f'请保留原文占位符 {placeholders(en)}')
    return ns, key, number, zh


def read_file(path, groups, origins, index=None):
    base_ns = path.parent.name if index is not None else None
    count = 0
    with path.open(encoding='utf-8-sig') as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            location = f'{path}:{line_no}'
            try:
                row = json.loads(line, object_pairs_hook=unique_fields)
                ns, key, number, zh = parse_row(row, base_ns)
            except ValueError as error:
                raise ValueError(f'{location}: {error}') from error
            if (ns, key) in origins:
                raise ValueError(f'{location}: {ns}/{key} 与 {origins[ns, key]} 重复')
            origins[ns, key] = location
            if index is not None:
                record = json.dumps([ns, key, number, row['en']], ensure_ascii=False)
                index.update(record.encode())
            groups.setdefault(ns, []).append((key, number, zh))
            count += 1
    if not count:
        raise ValueError(f'{path}: 空文件')


def collect(base, mods):
    groups, origins = {}, {}
    index = sha256()
    for path in sorted(base.glob('*/*.jsonl')):
        read_file(path, groups, origins, index)
    if index.hexdigest() != BASE_INDEX:
        raise ValueError(f'本体索引发生变化，请检查缺行、顺序和原文等字段。当前索引 {index.hexdigest()}')
    base_count = len(origins)
    for path in sorted(mods.iterdir()):
        if path.name == 'README.md':
            continue
        if not re.fullmatch(r'[1-9][0-9]*\.jsonl', path.name) or not path.is_file():
            raise ValueError(f'{path}: 文件名应为创意工坊数字 ID 加 .jsonl')
        read_file(path, groups, origins)
    return groups, base_count, len(origins) - base_count


def encode(groups):
    data = bytearray(struct.pack('<I', len(groups)))

    def string(value):
        raw = value.encode('utf-16-le') + b'\0\0'
        data.extend(struct.pack('<i', -(len(raw) // 2)))
        data.extend(raw)

    for namespace, entries in groups.items():
        string(namespace)
        data.extend(struct.pack('<I', len(entries)))
        for key, number, translation in entries:
            string(key)
            data.extend(struct.pack('<I', number))
            string(translation)
    return bytes(data)


def main():
    groups, base, mods = collect(ROOT / 'Base', ROOT / 'Mods')
    data = encode(groups)
    target = ROOT / 'dist' / 'ShooterGame.locres'
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)
    digest = sha256(data).hexdigest()
    (target.parent / 'SHA256SUMS').write_text(f'{digest}  {target.name}\n', encoding='ascii', newline='\n')
    print(f'{target.name} | 本体 {base} | 模组 {mods} | SHA-256 {digest}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
