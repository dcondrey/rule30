"""Lossless bounded-memory view of large research JSON report arrays.

Requires ijson only for --stream verification. Every large-array item is
stored in a temporary SQLite database; no item is dropped or summarized.
"""
from collections import OrderedDict
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import time


class StoredArray:
    def __init__(self, report, key, start, stop):
        self.report, self.key, self.start, self.stop = report, key, start, stop
        self.cache = OrderedDict()

    def __len__(self):
        return self.stop-self.start

    def __iter__(self):
        rows = self.report.connection.execute(
            'SELECT item FROM items WHERE key=? AND n>=? AND n<? ORDER BY n',
            (self.key, self.start, self.stop))
        for row in rows:
            yield json.loads(row[0])

    def __getitem__(self, index):
        if isinstance(index, slice):
            start, stop, step = index.indices(len(self))
            assert step == 1
            return StoredArray(self.report, self.key, self.start+start, self.start+stop)
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError(index)
        absolute = self.start+index
        if absolute not in self.cache:
            row = self.report.connection.execute('SELECT item FROM items WHERE key=? AND n=?',
                                                 (self.key, absolute)).fetchone()
            assert row is not None
            self.cache[absolute] = json.loads(row[0])
            if len(self.cache) > 128:
                self.cache.popitem(last=False)
        else:
            self.cache.move_to_end(absolute)
        return self.cache[absolute]

    def __eq__(self, other):
        return len(self) == len(other) and all(a == b for a, b in zip(self, other))


class StoredReport(dict):
    def __init__(self):
        super().__init__()
        self.temporary = tempfile.TemporaryDirectory(prefix='rule30-independent-report-')
        self.connection = sqlite3.connect(Path(self.temporary.name)/'items.sqlite')
        self.connection.execute('PRAGMA journal_mode=OFF')
        self.connection.execute('PRAGMA synchronous=OFF')
        self.connection.execute('PRAGMA cache_size=-65536')
        self.connection.execute('CREATE TABLE items (key TEXT,n INTEGER,item TEXT,PRIMARY KEY(key,n)) WITHOUT ROWID')

    def close(self):
        self.connection.close()
        self.temporary.cleanup()


class HashReader:
    def __init__(self, stream):
        self.stream, self.digest, self.bytes = stream, hashlib.sha256(), 0

    def read(self, size=-1):
        chunk = self.stream.read(size)
        self.digest.update(chunk)
        self.bytes += len(chunk)
        return chunk


def load_streamed(path):
    import ijson
    from ijson.common import ObjectBuilder
    result = StoredReport()
    large = {'candidate_models', 'counterexamples', 'observation_cuts',
             'composed_observation_cuts', 'refinement_order'}
    opener = gzip.open if path.suffix == '.gz' else open
    last_progress = time.monotonic()
    with opener(path, 'rb') as stream:
        reader = HashReader(stream)
        # Keep arbitrary-size integers exact. Converting only decimal
        # events reproduces json.load's float convention without YAJL's
        # integer-overflow risk in use_float=True mode.
        events = iter(ijson.parse(reader, use_float=False))
        assert next(events) == ('', 'start_map', None)

        def build(first):
            _, event, value = first
            builder = ObjectBuilder()
            builder.event(event, float(value) if isinstance(value, Decimal) else value)
            depth = int(event in ('start_map', 'start_array'))
            while depth:
                _, event, value = next(events)
                builder.event(event, float(value) if isinstance(value, Decimal) else value)
                depth += int(event in ('start_map', 'start_array'))
                depth -= int(event in ('end_map', 'end_array'))
            return builder.value

        while True:
            prefix, event, key = next(events)
            if event == 'end_map':
                assert prefix == ''
                break
            assert prefix == '' and event == 'map_key'
            first = next(events)
            if key not in large:
                result[key] = build(first)
                continue
            assert first == (key, 'start_array', None)
            count, pending = 0, []
            while True:
                first = next(events)
                if first == (key, 'end_array', None):
                    break
                assert first[0] == key+'.item'
                item = build(first)
                pending.append((key, count, json.dumps(item, separators=(',', ':'))))
                count += 1
                if len(pending) >= 1000:
                    result.connection.executemany('INSERT INTO items VALUES (?,?,?)', pending)
                    pending.clear()
                    if time.monotonic()-last_progress >= 10:
                        print(json.dumps(dict(progress='streamed exact JSON load', array=key,
                                              items=count, raw_bytes=reader.bytes)), flush=True)
                        last_progress = time.monotonic()
            if pending:
                result.connection.executemany('INSERT INTO items VALUES (?,?,?)', pending)
            result.connection.commit()
            result[key] = StoredArray(result, key, 0, count)
        assert next(events, None) is None
        result.raw_sha256, result.raw_bytes = reader.digest.hexdigest(), reader.bytes
    return result
